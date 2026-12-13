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
from fastapi import HTTPException


def check():
    creds = lambda name: accounts.Credentials(username=name, password=secrets.token_urlsafe())
    a,b = creds("learner_a"),creds("learner_b")
    token = "Bearer "+accounts.register(a)["token"]
    first = record(token,"Series","Series store labeled values.",False)
    assert first["count"] == 1 and first["counted"]
    assert learner(token)["concepts"][0]["name"] == "Concept 1"
    save(LearningSettings(goal="Learn Pandas",remember=True),token)
    accounts.save_profile(token, Preferences(tone="Strict"), "I study Java")
    assert not accounts.register(b)["memory"]
    accounts.logout(token)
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
            for _ in range(100):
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
                finally:
                    db.cursor().execute("SHUTDOWN")
                    proc.wait(timeout=15)
        finally:
            if proc.poll() is None:
                proc.terminate()
                proc.wait()
