# NetPulse

A persistent SQLite FastAPI device-monitoring API.

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`. Device and alert records are stored in `netpulse.db`.

## Test

```bash
python -m pytest -q
```

Tests use isolated temporary SQLite files and do not modify `netpulse.db`.

## SQLite CRUD demo

```bash
python -m examples.sqlite_crud_demo
```

## ASGI runtime

Uvicorn is the ASGI server, and FastAPI is the ASGI application. ASGI supports asynchronous endpoints such as the simulated probe. Synchronous SQLAlchemy route lookups run in `def` routes, avoiding blocking work inside async event-loop handlers. WSGI is the older synchronous Python web interface and is not used here.

## Async probe demo

```bash
python -m examples.async_probe_demo
```

The probe is deterministic and simulated; it does not call a real device or change saved device state.
