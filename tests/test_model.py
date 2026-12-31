"""Checks on the trained model. Run `dvc repro` first."""
import io
import json
import unittest
from pathlib import Path

import joblib

import app


class _CapturingHandler(app.SimpleHTTPRequestHandler):
    """Handler that records the response instead of writing to a socket."""

    def __init__(self):
        self.wfile = io.BytesIO()
        self.status = None

    def send_response(self, code):
        self.status = code

    def send_header(self, key, value):
        pass

    def end_headers(self):
        pass


class ModelTest(unittest.TestCase):
    def test_accuracy_meets_the_minimum(self):
        self.assertGreaterEqual(json.loads(Path("metrics.json").read_text())["accuracy"], 0.9)

    def test_a_known_flower_is_recognised(self):
        model = joblib.load("model/model.joblib")
        self.assertEqual(int(model.predict([[5.1, 3.5, 1.4, 0.2]])[0]), 0)  # setosa

    def test_predict_endpoint_returns_confidence_rounded_to_three_places(self):
        handler = _CapturingHandler()
        handler.path = "/predict?features=5.1,3.5,1.4,0.2"
        handler.do_GET()
        self.assertEqual(handler.status, 200)
        body = json.loads(handler.wfile.getvalue().decode("utf-8"))
        self.assertIn("confidence", body)
        model = joblib.load("model/model.joblib")
        proba = model.predict_proba([[5.1, 3.5, 1.4, 0.2]])[0]
        pred_idx = int(max(range(len(proba)), key=lambda i: proba[i]))
        self.assertEqual(body["confidence"], round(float(proba[pred_idx]), 3))
        self.assertEqual(body["prediction"], app.TARGET_NAMES[pred_idx])


if __name__ == "__main__":
    unittest.main()
