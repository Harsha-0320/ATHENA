"""Optional real inference check. Run from the project root with backend/.venv."""
import json
import socket
import threading
import time
from urllib.request import Request, urlopen

import uvicorn
from main import app


def check(url):
    with urlopen(url + "/api/health") as response:
        health = json.load(response)
        print(health)
        if not health["ai_connected"]:
            raise RuntimeError("Model unavailable")

    def ask(question, tone, history=None):
        body = dict(message=question, preferences={"tone": tone}, history=history or [])
        request = Request(url + "/api/chat", json.dumps(body).encode(),
                          {"Content-Type": "application/json"})
        start = time.monotonic()
        with urlopen(request, timeout=120) as response:
            result = json.load(response)
        assert result["mode"] == "ai" and result["reply"].strip()
        print(tone, round(time.monotonic()-start, 2), "seconds", result["reply"], flush=True)
        return dict(question=question, answer=result["reply"])

    history = []
    for question in ["Teach me how a stack works in data structures.", "I think the first item added comes out first."]:
        req = Request(url+"/api/chat", json.dumps(dict(message=question,history=history,stream=True)).encode(), {"Content-Type":"application/json"})
        start = time.monotonic()
        answer = ""
        with urlopen(req, timeout=120) as response:
            for line in response:
                event = json.loads(line)
                if not answer:
                    print("First chunk", round(time.monotonic()-start,2),flush=True)
                answer += event.get("text","")
            assert event.get("done"),event
        print("Total",round(time.monotonic()-start,2),answer,flush=True)
        history.append(dict(question=question,answer=answer))

    first = ask("What is the capital of Japan? One word only.", "Professional")
    second = ask("Which country is that city in? One word only.", "Friendly", [first])
    ask("Explain a stack in one short sentence.", "Strict")
    ask("Explain a stack in one short sentence.", "Sarcastic")
    assert "tokyo" in first["answer"].lower()
    assert "japan" in second["answer"].lower()


if __name__ == "__main__":
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        worker = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
        worker.start()
        try:
            for _ in range(600):
                if server.started:
                    break
                time.sleep(.1)
            else:
                raise RuntimeError("Server startup timed out")
            check(f"http://127.0.0.1:{sock.getsockname()[1]}")
        finally:
            server.should_exit = True
            worker.join(5)
