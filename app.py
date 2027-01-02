
import json
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

import joblib

# The model and its score come from the DVC pipeline (dvc.yaml), made while the image is built.
model = joblib.load("model/model.joblib")
accuracy = json.loads(Path("metrics.json").read_text())["accuracy"]
TARGET_NAMES = ["setosa", "versicolor", "virginica"]

class SimpleHTTPRequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        query = parse_qs(parsed_path.query)

        if path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'Hello from MercurivOps\n')
        elif path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            self.wfile.write(json.dumps({"status": "ok"}).encode('utf-8'))
        elif path == '/version':
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'2.0\n')
        elif path == '/ready':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            response_data = {"ready": True}
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        elif path == '/model':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json; charset=utf-8')
            self.end_headers()
            response_data = {"name": "iris", "accuracy": accuracy}
            self.wfile.write(json.dumps(response_data).encode('utf-8'))
        elif path == '/predict':
            features_param = query.get('features')
            if not features_param:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Missing features parameter"}).encode('utf-8'))
                return
            try:
                raw_features = features_param[0].split(',')
                if len(raw_features) != 4:
                    raise ValueError("Expected 4 features")
                features = []
                for position, raw_value in enumerate(raw_features, start=1):
                    try:
                        features.append(float(raw_value))
                    except (ValueError, TypeError):
                        self.send_response(400)
                        self.send_header('Content-Type', 'application/json; charset=utf-8')
                        self.end_headers()
                        message = f"Invalid features input: position {position} is not a number"
                        self.wfile.write(json.dumps({"error": message}).encode('utf-8'))
                        return
                pred_idx = model.predict([features])[0]
                pred_name = TARGET_NAMES[int(pred_idx)]
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                response_data = {"prediction": pred_name}
                self.wfile.write(json.dumps(response_data).encode('utf-8'))
            except (ValueError, TypeError):
                self.send_response(400)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Invalid features input"}).encode('utf-8'))
        elif path == '/todo':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(Path('todo.html').read_bytes())
        else:
            self.send_response(404)
            self.end_headers()

def run(server_class=HTTPServer, handler_class=SimpleHTTPRequestHandler, port=8080):
    server_address = ('', port)
    httpd = server_class(server_address, handler_class)
    print(f'Starting server on port {port}...')
    httpd.serve_forever()

if __name__ == '__main__':
    run()
