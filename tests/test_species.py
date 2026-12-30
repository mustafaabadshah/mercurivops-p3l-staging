"""Checks on the /species page. Run `dvc repro` first (app.py loads the model at import)."""
import json
import threading
import unittest
import urllib.request
from http.server import HTTPServer

from app import SimpleHTTPRequestHandler


class SpeciesTest(unittest.TestCase):
    def test_species_returns_the_three_flower_names(self):
        server = HTTPServer(('127.0.0.1', 0), SimpleHTTPRequestHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_address[1]
            with urllib.request.urlopen(f'http://127.0.0.1:{port}/species') as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(
                    response.headers.get('Content-Type'),
                    'application/json; charset=utf-8',
                )
                body = json.loads(response.read().decode('utf-8'))
            self.assertEqual(body, {"species": ["setosa", "versicolor", "virginica"]})
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
