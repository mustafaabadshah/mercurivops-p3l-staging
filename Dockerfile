FROM python:3.12-slim

WORKDIR /app

RUN useradd --create-home --shell /bin/bash appuser

COPY app.py .

USER appuser

EXPOSE 8080

CMD ["python", "app.py"]
