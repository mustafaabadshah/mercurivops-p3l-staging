# Iris model service

Data → train → check → container, each step repeatable.

```bash
pip install -r requirements.txt -r requirements-train.txt
dvc repro            # prepare, train, evaluate
dvc metrics show     # accuracy
docker build -t iris-service .
docker run -p 8080:8080 iris-service
```

## Run with Docker

Build the image (the build runs the DVC pipeline — train and evaluate — inside the image):

```bash
docker build -t iris-service .
```

Run it:

```bash
docker run -p 8080:8080 iris-service
```

Check it is up:

```bash
curl http://localhost:8080/health
```

Pages: `/health`, `/version`, `/model`, `/predict?features=5.1,3.5,1.4,0.2`.
The build fails if accuracy is below `evaluate.min_accuracy` in `params.yaml` (currently 0.92).
