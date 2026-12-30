# Iris model service

Data → train → check → container, each step repeatable.

```bash
pip install -r requirements.txt -r requirements-train.txt
dvc repro            # prepare, train, evaluate
dvc metrics show     # accuracy
docker build -t iris-service .
docker run -p 8080:8080 iris-service
```

## Endpoints

All routes are served by `app.py` (GET only).

| Route | Returns |
| --- | --- |
| `/` | Plain text `Hello from MercurivOps` (200) |
| `/health` | Plain text `OK` (200) |
| `/version` | Plain text `2.0` (200) |
| `/model` | JSON `{"name": "iris", "accuracy": <accuracy from metrics.json>}` (200) |
| `/predict?features=5.1,3.5,1.4,0.2` | JSON `{"prediction": "setosa" \| "versicolor" \| "virginica"}` (200); 400 with `{"error": ...}` if the `features` parameter is missing or not exactly 4 numbers |
| any other path | 404 with an empty body (no Content-Type header) |

The build fails if accuracy is below `evaluate.min_accuracy` in `params.yaml`.
