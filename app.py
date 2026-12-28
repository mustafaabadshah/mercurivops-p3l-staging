
import json
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression

# Train model at start-up
iris = load_iris()
X_train, X_test, y_train, y_test = train_test_split(
    iris.data, iris.target, random_state=0
)
model = LogisticRegression(max_iter=200)
model.fit(X_train, y_train)
accuracy = float(model.score(X_test, y_test))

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
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(b'OK\n')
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
                features = [float(x) for x in features_param[0].split(',')]
                if len(features) != 4:
                    raise ValueError("Expected 4 features")
                pred_idx = model.predict([features])[0]
                pred_name = iris.target_names[pred_idx]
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
