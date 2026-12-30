"""Checks on the trained model. Run `dvc repro` first."""
import json
import unittest
from pathlib import Path

import joblib


class ModelTest(unittest.TestCase):
    def test_accuracy_meets_the_minimum(self):
        self.assertGreaterEqual(json.loads(Path("metrics.json").read_text())["accuracy"], 0.9)

    def test_a_known_flower_is_recognised(self):
        model = joblib.load("model/model.joblib")
        self.assertEqual(int(model.predict([[5.1, 3.5, 1.4, 0.2]])[0]), 0)  # setosa


class PredictValidationTest(unittest.TestCase):
    """HTTP-level checks on /predict input validation."""

    @classmethod
    def setUpClass(cls):
        import threading

        import app
        cls.server = app.HTTPServer(("127.0.0.1", 0), app.SimpleHTTPRequestHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, path):
        import urllib.error
        import urllib.request
        try:
            with urllib.request.urlopen(self.base_url + path) as response:
                return response.status
        except urllib.error.HTTPError as error:
            return error.code

    def test_nan_features_are_rejected(self):
        self.assertEqual(self._get("/predict?features=nan,1,2,3"), 400)

    def test_inf_features_are_rejected(self):
        self.assertEqual(self._get("/predict?features=5.1,inf,1.4,0.2"), 400)

    def test_valid_features_still_work(self):
        self.assertEqual(self._get("/predict?features=5.1,3.5,1.4,0.2"), 200)


if __name__ == "__main__":
    unittest.main()
