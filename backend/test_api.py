"""Run from backend with python -m unittest -v."""
import json
import socket
import threading
import time
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import uvicorn
from main import app


class DiagnosticAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sock = socket.socket()
        cls.addClassCleanup(sock.close)
        sock.bind(("127.0.0.1", 0))
        cls.url = f"http://127.0.0.1:{sock.getsockname()[1]}"
        server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()
        cls.addClassCleanup(thread.join, 5)
        cls.addClassCleanup(setattr, server, "should_exit", True)
        for _ in range(100):
            if server.started:
                return
            time.sleep(0.05)
        raise RuntimeError("Test API did not start")

    def post(self, **body):
        req = Request(self.url + "/api/chat", json.dumps(body).encode(),
                      {"Content-Type": "application/json"})
        with urlopen(req, timeout=3) as response:
            return json.load(response)

    def test_health(self):
        with urlopen(self.url + "/api/health", timeout=3) as response:
            self.assertEqual(json.load(response), {"status": "online", "ai_connected": False})

    def test_diagnostic(self):
        self.assertEqual(self.post(message="Hello")["mode"], "diagnostic")
        result = self.post(message="Hello", preferences=dict(identity="Neutral", tone="Strict", pace="Fast"))
        self.assertIn("Neutral, Strict, Fast", result["reply"])

    def test_validation(self):
        for body in [dict(message=""), dict(message="x"*12001),
                     dict(message="Hi", preferences={"tone": "Unknown"})]:
            with self.assertRaises(HTTPError) as error:
                self.post(**body)
            self.assertEqual(error.exception.code, 422)

    def test_browser_preflight(self):
        for origin in ["http://localhost:5173", "http://127.0.0.1:5173"]:
            req = Request(self.url + "/api/chat", method="OPTIONS", headers={
                "Origin": origin, "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type"})
            with urlopen(req, timeout=3) as response:
                self.assertEqual(response.headers["Access-Control-Allow-Origin"], origin)

