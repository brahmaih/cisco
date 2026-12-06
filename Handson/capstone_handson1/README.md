# NetPulse

A modular in-memory FastAPI device-monitoring API.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

## Test

```bash
python -m pytest -q
```

Data is held in memory and resets whenever the server restarts.
