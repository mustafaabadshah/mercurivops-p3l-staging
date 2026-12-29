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


if __name__ == "__main__":
    unittest.main()
