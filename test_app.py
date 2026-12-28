"""Unit tests for the HTTP server defined in app.py.

The request handler under test is the one defined in app.py
(a subclass of http.server.BaseHTTPRequestHandler that routes /health and
/predict), not the standard-library module http.server itself.
"""

import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from app import SimpleHTTPRequestHandler, run


def _http_get(url):
    """GET a URL and return (status, body) for both success and error responses."""
    try:
        with urlopen(url) as response:
            return response.status, response.read().decode('utf-8')
    except HTTPError as error:
        try:
            return error.code, error.read().decode('utf-8')
        finally:
            error.close()


class AppServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Guard: the handler must be the app's own, which implements the routes.
        assert SimpleHTTPRequestHandler is not BaseHTTPRequestHandler
        assert callable(run)
        # Port 0 lets the operating system pick a free port.
        cls.httpd = HTTPServer(('127.0.0.1', 0), SimpleHTTPRequestHandler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.thread.join(timeout=5)
        cls.httpd.server_close()

    def _get(self, path):
        return _http_get(f'http://127.0.0.1:{self.port}{path}')

    def test_health_returns_ok(self):
        status, body = self._get('/health')
        self.assertEqual(status, 200)
        self.assertEqual(body.strip(), 'OK')

    def test_predict_with_invalid_features_returns_400(self):
        status, _body = self._get('/predict?features=bad')
        self.assertEqual(status, 400)


if __name__ == '__main__':
    unittest.main()
