# Recruitment backend

Python FastAPI microservices and shared backend libraries.

## Services

Auth, users, jobs, candidates, applications, interviews, and notifications are
under `services/`. The Nginx API gateway configuration is under `gateway/`.

The shared, non-root microservice image is built from `Dockerfile`; the gateway
image is built from `gateway/Dockerfile`. The Compose stack builds the shared
backend image once and uses it for the seven service containers. Each
container's command selects which microservice starts.

## Tests

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

For local service runs, configure `DATABASE_URL`, `JWT_SECRET`, and any required
Redis or Kafka URLs before starting Uvicorn.
