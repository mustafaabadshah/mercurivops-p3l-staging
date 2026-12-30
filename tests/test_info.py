"""Checks on the /info page. Run from the repository root."""
import json
import platform
import threading
import unittest
import urllib.request
from http.server import HTTPServer

from app import SimpleHTTPRequestHandler


class InfoTest(unittest.TestCase):
    def setUp(self):
        # Port 0 lets the operating system pick a free port.
        self.server = HTTPServer(('', 0), SimpleHTTPRequestHandler)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        # Cleanups run last-added first, so add them in reverse of the
        # order they must run: shutdown, then join the thread, then close
        # the socket. Closing before shutdown would hang the join.
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.thread.join)
        self.addCleanup(self.server.shutdown)

    def test_info_returns_name_and_python_version(self):
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/info') as response:
            self.assertEqual(response.status, 200)
            self.assertTrue(response.headers['Content-Type'].startswith('application/json'))
            data = json.loads(response.read().decode('utf-8'))
        self.assertEqual(data['name'], 'iris')
        self.assertEqual(data['python_version'], platform.python_version())


if __name__ == '__main__':
    unittest.main()
