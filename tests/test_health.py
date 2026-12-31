"""Checks that /health answers JSON. Run from the repository root, like tests/test_model.py."""
import json
import threading
import unittest
import urllib.request
from http.server import HTTPServer

import app


class HealthEndpointTest(unittest.TestCase):
    def setUp(self):
        # Port 0 lets the operating system pick a free port, so the test never clashes with a running app.
        self.server = HTTPServer(('127.0.0.1', 0), app.SimpleHTTPRequestHandler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def test_health_returns_json_status_ok(self):
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/health') as response:
            self.assertEqual(response.status, 200)
            self.assertTrue(
                response.headers['Content-Type'].startswith('application/json'),
                f"expected JSON, got {response.headers['Content-Type']}",
            )
            self.assertEqual(
                json.loads(response.read().decode('utf-8')), {"status": "ok"}
            )


if __name__ == '__main__':
    unittest.main()
