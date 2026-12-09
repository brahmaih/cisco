# NetPulse

NetPulse is a FastAPI network-device monitoring exercise with SQLite persistence, request correlation, and structured application logs.

## Run

```bash
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open the generated Swagger UI at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs). The local `netpulse.db` file persists records across restarts. Set `NETPULSE_DATABASE_URL` to use a different SQLAlchemy database URL.

Every response includes `X-Request-ID`. Safe client-supplied IDs are reused; invalid IDs are replaced with a generated UUID. Application events are JSON on stdout and carry the bound request ID. Request bodies and exception messages are not logged, and configured sensitive keys are redacted.

## Verify

```bash
python -m pytest -q
```

Tests use an isolated in-memory SQLite database and do not touch the persistent runtime database.