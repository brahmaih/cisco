# NetPulse

NetPulse is a FastAPI, SQLite, React, and TypeScript device inventory dashboard. It supports device registration, persistent storage, backend search and filtering, and full-inventory status summaries.

## Run locally

Create and install the Python environment:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Start the API in one terminal:

```bash
NETPULSE_DB_PATH="$PWD/netpulse.db" .venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8765
```

Install and start the dashboard in another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the terminal. The dashboard proxies `/api` requests to the FastAPI service on port 8765. Swagger is available at `http://127.0.0.1:8765/docs`.

## Verify

```bash
.venv/bin/python -m pytest tests/ -q
cd frontend && npm run build
```

The device registration payload requires `device_id`, `name`, `device_type`, and `ip_address`. Device types are `router`, `switch`, and `server`; status defaults to `online`. SQLite initializes with 16 example devices on first run.

Browser screenshots are in [`result/`](result/).