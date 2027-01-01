"""Checks that an unknown page answers 404 with JSON that says Not found.

Run from the repository root, like tests/test_health.py."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

import app


class NotFoundEndpointTest(unittest.TestCase):
    def setUp(self):
        # Port 0 lets the operating system pick a free port, so the test
        # never clashes with a running app.
        self.server = HTTPServer(('127.0.0.1', 0), app.SimpleHTTPRequestHandler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)

    def test_unknown_page_returns_404_json_not_found(self):
        try:
            urllib.request.urlopen(f'http://127.0.0.1:{self.port}/nope')
            self.fail("expected HTTP 404 for an unknown page")
        except urllib.error.HTTPError as error:
            self.assertEqual(error.code, 404)
            self.assertTrue(
                error.headers['Content-Type'].startswith('application/json'),
                f"expected JSON, got {error.headers['Content-Type']}",
            )
            self.assertEqual(
                json.loads(error.read().decode('utf-8')), {"error": "Not found"}
            )


if __name__ == '__main__':
    unittest.main()
