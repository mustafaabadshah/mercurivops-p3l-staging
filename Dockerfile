# Stage 1: run the DVC pipeline to make and check the model.
FROM python:3.12-slim AS train
WORKDIR /app
COPY requirements.txt requirements-train.txt ./
RUN pip install --no-cache-dir -r requirements.txt -r requirements-train.txt
COPY params.yaml dvc.yaml ./
COPY src ./src
RUN dvc init --no-scm && dvc repro

# Stage 2: only the app and the finished model.
FROM python:3.12-slim
WORKDIR /app
RUN useradd --create-home --shell /bin/bash appuser
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY todo.html .
COPY --from=train /app/model ./model
COPY --from=train /app/metrics.json .
USER appuser
EXPOSE 8080
CMD ["python", "app.py"]
