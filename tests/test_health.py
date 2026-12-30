"""Health-check test: starts the server on a free port and checks /health.

The model artifact (model/model.joblib) and metrics.json are DVC build
artifacts, so they are stubbed here to keep this test self-contained.
"""
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.request
from http.server import HTTPServer
from pathlib import Path
from unittest import mock

# Allow running this file directly (python tests/test_health.py) as well as
# via `python -m unittest tests.test_health` from the repository root.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


class HealthTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls._cwd = os.getcwd()
        os.chdir(cls._tmp.name)
        Path("metrics.json").write_text(json.dumps({"accuracy": 0.95}))
        with mock.patch("joblib.load", return_value=mock.MagicMock()):
            import app
        cls.app = app

    @classmethod
    def tearDownClass(cls):
        os.chdir(cls._cwd)
        cls._tmp.cleanup()

    def test_health_returns_200_with_ok(self):
        httpd = HTTPServer(("127.0.0.1", 0), self.app.SimpleHTTPRequestHandler)
        port = httpd.server_address[1]  # OS-assigned free port
        thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.read().decode().strip(), "OK")
        finally:
            httpd.shutdown()
            httpd.server_close()
            thread.join(timeout=5)


if __name__ == "__main__":
    unittest.main()
