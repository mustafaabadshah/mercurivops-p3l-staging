"""Checks that the /model endpoint reports the accuracy from metrics.json.

Run `dvc repro` first, because importing app loads model/model.joblib."""
import json
import threading
import unittest
import urllib.request
from http.server import HTTPServer
from pathlib import Path

import app


class ModelEndpointTest(unittest.TestCase):
    def test_model_endpoint_accuracy_matches_metrics_json(self):
        expected_accuracy = json.loads(Path("metrics.json").read_text())["accuracy"]

        # Bind to port 0 so the OS picks a free port, then serve one request in a thread.
        server = HTTPServer(("", 0), app.SimpleHTTPRequestHandler)
        port = server.server_address[1]
        thread = threading.Thread(target=server.handle_request, daemon=True)
        thread.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/model", timeout=10) as response:
                self.assertEqual(response.status, 200)
                payload = json.loads(response.read().decode("utf-8"))
        finally:
            thread.join(timeout=10)
            server.server_close()

        self.assertEqual(payload["accuracy"], expected_accuracy)


if __name__ == "__main__":
    unittest.main()
