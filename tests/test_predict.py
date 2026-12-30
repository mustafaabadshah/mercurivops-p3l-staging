"""Checks on the /predict endpoint. Run `dvc repro` first (app.py loads the model at import)."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

import app


class PredictEndpointTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(('127.0.0.1', 0), app.SimpleHTTPRequestHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def _get(self, path):
        url = f'http://127.0.0.1:{self.port}{path}'
        try:
            with urllib.request.urlopen(url) as response:
                return response.status, json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode('utf-8'))

    def test_missing_features_returns_400_with_error(self):
        status, body = self._get('/predict')
        self.assertEqual(status, 400)
        self.assertEqual(body, {"error": "Missing features parameter"})

    def test_wrong_number_of_features_returns_400_with_error(self):
        for features in ("1.0,2.0", "1.0,2.0,3.0,4.0,5.0"):
            status, body = self._get(f'/predict?features={features}')
            self.assertEqual(status, 400)
            self.assertEqual(body, {"error": "Invalid features input"})

    def test_non_numeric_features_return_400_with_error(self):
        status, body = self._get('/predict?features=not,numbers,here,x')
        self.assertEqual(status, 400)
        self.assertEqual(body, {"error": "Invalid features input"})


if __name__ == "__main__":
    unittest.main()
