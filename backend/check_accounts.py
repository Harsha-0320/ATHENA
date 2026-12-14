"""Run with Windows MySQL 8 binaries on PATH. Uses disposable loopback MySQL."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import secrets
import socket
from math import isclose
import subprocess
import time

import accounts
from mastery import record
from learner import learner, save, LearningSettings
from setup_accounts import setup
from main import Preferences
from fastapi import HTTPException, Response
from types import SimpleNamespace


def check_semester(post, token):
    post("learner/settings",dict(goal="Learn GroupBy",remember=True),token)
    from demo_notes import sample_pdf
    uid=post("../study/upload?kind=pdf",sample_pdf(),token)["id"]
    path="../study/"+uid+"/"
    linked=post(path+"ask",dict(message="Which key does GroupBy use in our exercise?"),token)
    assert [(s["topic"],s["page"]) for s in linked["sources"]] == [
        ("GroupBy",3), ("Column selection",2), ("DataFrame",1)]
    print("Graph retrieval pages 3, 2, 1. Real local answer:",linked["reply"][:180],flush=True)
    assert "campuscode" in linked["reply"].lower()
    assert not post(path+"ask",dict(message="Volcanoes?"),token)["sources"]
    post(path+"remove",{},token)
    before=post("learner",{},token)
    assert before["roadmap"]["steps"][0]["state"]=="untested"
    for number, sentence in enumerate((
        b"A DataFrame organizes records into rows and columns.",
        b"A DataFrame stores a table with named columns and indexed rows."
    )):
        uid=post("../study/upload?kind=txt",sentence,token)["id"]
        path="../study/"+uid+"/"
        if not number:
            answer=post(path+"ask",dict(message="What is a DataFrame? Answer in one sentence."),token)
            assert answer["sources"][0]["page"]==1 and answer["reply"]
            print("Local lesson",answer["reply"][:160],flush=True)
        questions=post(path+"practice",{},token)["questions"]
        print("Practice",questions[0]["prompt"],flush=True)
        attempt=post(path+"check",dict(index=0,answer="DataFrame"),token)
        assert attempt["correct"] and attempt["progress"]["counted"]
        assert not post(path+"check",dict(index=0,answer="DataFrame"),token)["progress"]["counted"]
        post(path+"remove",{},token)
    after=post("learner",{},token)
    assert after["total"]==2 and after["roadmap"]["steps"][0]["state"]=="strong"
    print("Local uploads, cited answer, quiz, deduplication and roadmap passed",flush=True)
    for idx, notes in enumerate((
        b"Stack stores values in last-in first-out order.",
        b"Queue stores tasks in arrival order. Stack stores elements for reverse-order retrieval."
    )):
        uid=post("../study/upload?kind=txt",notes,token)["id"]
        path="../study/"+uid+"/"
        cards=post(path+"practice",{},token)["questions"]
        if not idx:
            result=post(path+"check",dict(index=0, answer="Queue"),token)
            assert not result["correct"] and result["answer"].lower()=="stack"
            assert post("learner",{},token)["gaps"][0]["name"].lower()=="stack"
        else:
            assert len(cards)==2, cards
            assert post(path+"check",dict(index=0,answer="Stack"),token)["correct"]
        post(path+"remove",{},token)
    print("Weak Stack selected first from new material, gap and answer verified",flush=True)


def check_browser_session():
    """Exercise the actual cookie and CORS routes against disposable MySQL."""
    import json
    import threading
    import uvicorn
    from http.cookiejar import CookieJar
    from urllib.request import build_opener, HTTPCookieProcessor, Request
    from main import app
    from contextlib import closing, nullcontext
    import sys
    demo = "--semester" in sys.argv
    with closing(socket.socket()) as sock, (nullcontext() if demo else patch("main.load_provider", return_value=None)), patch("cloud_tutor.generate",side_effect=AssertionError("Unexpected cloud call")):
        sock.bind(("127.0.0.1", 0))
        root = f"http://127.0.0.1:{sock.getsockname()[1]}/api/account/"
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
        thread.start()
        try:
            for _ in range(600):
                if server.started:
                    break
                time.sleep(.05)
            assert server.started
            jar = CookieJar()
            def post(route, body, token=None):
                headers = {"Origin":"http://127.0.0.1:5173","Content-Type":"application/json"}
                if token:
                    headers["Authorization"] = "Bearer " + token
                from urllib.parse import urljoin
                payload=body if isinstance(body,bytes) else json.dumps(body).encode()
                if isinstance(body,bytes):
                    headers["Content-Type"]="application/octet-stream"
                req = Request(urljoin(root,route),payload,headers)
                client = build_opener(HTTPCookieProcessor(jar))
                with client.open(req, timeout=90 if demo else 8) as resp:
                    assert resp.headers["Access-Control-Allow-Credentials"] == "true"
                    return json.load(resp)
            assert post("session", {}) is None
            credentials = dict(username="sample_user", password=secrets.token_urlsafe())
            user = post("register",credentials)
            assert any(not c.discard and c.expires for c in jar)
            prefs = dict(voice="athena:af_heart",identity="Female",tone="Professional",pace="Fast")
            post("profile",dict(preferences=prefs),user["token"])
            assert post("session", {})["preferences"] == prefs
            if demo:
                check_semester(post,user["token"])
            post("logout",{},user["token"])
            assert not list(jar) and post("session",{}) is None
            restored=post("login",credentials)
            assert restored["preferences"] == prefs
            if demo:
                assert post("learner",{},restored["token"])["total"] == 4
                assert "practised" in restored["progress"]
                print("Progress retained after sign-in")
                question = dict(message="Teach me GroupBy in two sentences.")
                strong = post("../chat", question, restored["token"])
                assert strong["lesson"]["state"] == "strong"
                post("logout",{},restored["token"])
                second = post("register",dict(username="review_user", password=secrets.token_urlsafe()))
                key = second["token"]
                assert not second["progress"]
                post("learner/settings",dict(goal="Learn GroupBy",remember=True),key)
                uid = post("../study/upload?kind=txt", b"A DataFrame organizes records into rows and columns.",key)["id"]
                post("../study/"+uid+"/practice",{},key)
                post("../study/"+uid+"/check",dict(index=0,answer="Queue"),key)
                review = post("../chat",question,key)
                assert review["lesson"]["state"] == "review"
                assert "DataFrame" in post("session",{})["progress"]
                assert strong["lesson"]["task"] != review["lesson"]["task"]
                for result in [strong,review]:
                    print(result["lesson"],result["reply"][:400],flush=True)
                post("learner/settings",dict(goal="",remember=False),key)
                assert "DataFrame" not in post("session",{})["progress"]
                post("logout",{},key)
            print("HTTP cookie restore, saved personality, CORS and sign-out passed")
        finally:
            server.should_exit = True
            thread.join(5)


def check():
    creds = lambda name: accounts.Credentials(username=name, password=secrets.token_urlsafe())
    a,b = creds("learner_a"),creds("learner_b")
    response = Response()
    token = "Bearer "+accounts.register(a,response)["token"]
    assert "HttpOnly" in response.headers["set-cookie"] and "Max-Age=2592000" in response.headers["set-cookie"]
    browser = SimpleNamespace(cookies={accounts.COOKIE:token[7:]})
    first = record(token,"Series","Series store labeled values.",False)
    assert first["count"] == 1 and first["counted"]
    assert learner(token)["concepts"][0]["name"] == "Concept 1"
    save(LearningSettings(goal="Learn Pandas",remember=True),token)
    accounts.save_profile(token, Preferences(tone="Strict",identity="Male",pace="Fast",voice="athena:am_michael"), "I study Java")
    assert not accounts.register(b)["memory"]
    restored_session = accounts.resume(browser,Response())
    assert restored_session["username"] == "learner_a"
    assert restored_session["preferences"]["voice"] == "athena:am_michael"
    assert "_bkt" not in restored_session["preferences"]
    accounts.logout(token)
    assert accounts.resume(browser,Response()) is None
    try:
        accounts.save_profile(token, Preferences(), "forbidden")
    except HTTPException as e:
        assert e.status_code==401
    else:
        raise AssertionError("Revoked token accepted")
    restored = accounts.signin(a)
    assert not any(k.startswith("_") for k in restored["preferences"])
    again = "Bearer "+restored["token"]
    retry = record(again,"series","Series store labeled values.",True)
    print("Retry counted",retry["counted"],"round-trip error",abs(retry["probability"]-first["probability"]))
    assert not retry["counted"] and retry["count"] == 1
    assert isclose(retry["probability"], first["probability"], abs_tol=1e-14, rel_tol=0)
    fresh = record(again,"series","A Series is one-dimensional.",True)
    assert fresh["count"] == 2 and fresh["probability"] > first["probability"]
    other = record("Bearer "+accounts.signin(b)["token"],"Series","Series store labeled values.",True)
    assert other["counted"] and other["count"] == 1
    twin = learner(again)
    assert twin["roadmap"]["target"] == "Series"
    assert isclose(twin["roadmap"]["steps"][0]["probability"],fresh["probability"])
    assert twin["goal"] == "Learn Pandas" and twin["total"] == 2
    assert [e["correct"] for e in twin["history"]] == [True,False]
    assert twin["concepts"][0]["name"] == "series"
    separate = learner("Bearer "+accounts.signin(b)["token"])
    assert not separate["roadmap"]["mapped"] and separate["roadmap"]["target"] == "Concept 1"
    assert separate["goal"] == "" and separate["total"] == 1 and not separate["remember"]
    cleared = save(LearningSettings(goal="",remember=False),again)
    assert cleared["history"][0]["name"] == "Concept 1" and cleared["total"] == 2
    assert "series" not in str(learner(again)).lower()
    assert restored["memory"]=="I study Java" and restored["preferences"]["tone"]=="Strict"
    accounts.save_profile("Bearer "+restored["token"],Preferences(),"")
    assert not accounts.signin(a)["memory"]
    assert accounts.signin(b)["preferences"] is None
    print("Account isolation, persistence, logout and memory clearing passed")


if __name__=="__main__":
    with TemporaryDirectory() as directory:
        base=Path(directory)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            port=sock.getsockname()[1]
        args=["mysqld","--no-defaults","--datadir="+str(base/"data"),"--mysqlx=OFF","--bind-address=127.0.0.1","--port="+str(port)]
        subprocess.run(args+["--initialize-insecure"],check=True)
        password=secrets.token_hex(20)
        init=base/"init.sql"
        init.write_text("ALTER USER 'root'@'localhost' IDENTIFIED BY '"+password+"';")
        proc=subprocess.Popen(args+["--init-file="+str(init),"--console"],stderr=subprocess.DEVNULL)
        try:
            for _ in range(600):
                if proc.poll() is not None:
                    raise RuntimeError("Test server failed")
                try:
                    db=accounts.mysql.connect(host="127.0.0.1",user="root",port=port,password=password)
                    break
                except accounts.mysql.Error:
                    time.sleep(.2)
            else:
                raise RuntimeError("Startup timeout")
            with patch.object(accounts,"CONFIG",base/"config"):
                setup("root",password,port,accounts.CONFIG)
                try:
                    check()
                    check_browser_session()
                finally:
                    db.cursor().execute("SHUTDOWN")
                    proc.wait(timeout=15)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
