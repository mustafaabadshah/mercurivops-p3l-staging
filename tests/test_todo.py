"""Checks that /todo serves the to-do list page. Run from the repository root, like tests/test_health.py."""
import threading
import unittest
import urllib.request
from http.server import HTTPServer

import app


class TodoPageTest(unittest.TestCase):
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

    def test_todo_page_is_served_as_html(self):
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/todo') as response:
            self.assertEqual(response.status, 200)
            self.assertTrue(
                response.headers['Content-Type'].startswith('text/html'),
                f"expected HTML, got {response.headers['Content-Type']}",
            )
            body = response.read().decode('utf-8')
            self.assertIn('todo', body.lower())
            self.assertIn('localStorage', body)


if __name__ == '__main__':
    unittest.main()
