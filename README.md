# Iris model service

Data → train → check → container, each step repeatable.

```bash
pip install -r requirements.txt -r requirements-train.txt
dvc repro            # prepare, train, evaluate
dvc metrics show     # accuracy
docker build -t iris-service .
docker run -p 8080:8080 iris-service
```


| Page | Returns |
|------|---------|
| `/health` | `200` — plain text `OK` |
| `/version` | `200` — plain text `2.0` |
| `/model` | `200` — JSON `{"name": "iris", "accuracy": <accuracy from metrics.json>}` |
| `/predict?features=5.1,3.5,1.4,0.2` | `200` — JSON `{"prediction": "setosa" \| "versicolor" \| "virginica"}`; `400` — JSON `{"error": ...}` if features are missing or invalid |

The build fails if accuracy is below `evaluate.min_accuracy` in `params.yaml`.
