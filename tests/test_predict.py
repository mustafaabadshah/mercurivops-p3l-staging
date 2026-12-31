"""Checks that /predict names the position of a value that is not a number."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

import app


class PredictErrorPositionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Bind to port 0 so the test picks a free port, then serve in a background thread.
        cls.server = HTTPServer(('127.0.0.1', 0), app.SimpleHTTPRequestHandler)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def get(self, path):
        url = f"http://127.0.0.1:{self.port}{path}"
        try:
            with urllib.request.urlopen(url) as response:
                return response.status, json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as error:
            return error.code, json.loads(error.read().decode('utf-8'))

    def test_second_value_not_a_number_names_position_2(self):
        status, body = self.get('/predict?features=5.1,abc,1.4,0.2')
        self.assertEqual(status, 400)
        self.assertIn('position 2', body['error'])

    def test_first_value_not_a_number_names_position_1(self):
        status, body = self.get('/predict?features=bad,2.0,3.0,4.0')
        self.assertEqual(status, 400)
        self.assertIn('position 1', body['error'])

    def test_valid_features_still_predict(self):
        status, body = self.get('/predict?features=5.1,3.5,1.4,0.2')
        self.assertEqual(status, 200)
        self.assertEqual(body['prediction'], 'setosa')


if __name__ == '__main__':
    unittest.main()
