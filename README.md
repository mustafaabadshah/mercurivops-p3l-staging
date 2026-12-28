# mercurivops-p3l-staging

## Build and Run with Docker

1. Build the image:
   ```bash
   docker build -t my-python-app .
   ```
2. Run the container:
   ```bash
   docker run -p 8080:8080 my-python-app
   ```

## Endpoints

- `/`: Returns `OK`
- `/health`: Returns `OK`
- `/version`: Returns `1.1`
- `/name`: Returns `iris`