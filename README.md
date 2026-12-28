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

- `/`: Returns a greeting message (`Hello from MercurivOps`)
- `/health`: Returns health check status (`OK`)
- `/version`: Returns the application version (`2.0`)
- `/model`: Returns iris model metadata and accuracy as JSON
- `/predict`: Returns iris prediction for provided comma-separated features query parameter (`?features=5.1,3.5,1.4,0.2`)