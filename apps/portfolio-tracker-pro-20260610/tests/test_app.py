from __future__ import annotations

import json
import unittest
from urllib.request import urlopen
from threading import Thread
import socket
import time

from app.core import FEATURES, build_recommendation, health
from app.server import run


def free_port() -> int:
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


class AppTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(health()["status"], "healthy")

    def test_features_present(self):
        self.assertGreaterEqual(len(FEATURES), 3)

    def test_recommendation_is_deterministic(self):
        result = build_recommendation("  sample   workload  ")
        self.assertEqual(result["risk"], "low")
        self.assertEqual(result["summary"], "sample workload")

    def test_http_health(self):
        port = free_port()
        thread = Thread(target=run, kwargs={"port": port}, daemon=True)
        thread.start()
        for _ in range(30):
            try:
                with urlopen(f"http://127.0.0.1:{port}/health", timeout=1) as response:
                    payload = json.loads(response.read().decode("utf-8"))
                    self.assertEqual(payload["status"], "healthy")
                    return
            except Exception:
                time.sleep(0.1)
        self.fail("HTTP server did not become ready")


if __name__ == "__main__":
    unittest.main()
