# NetPulse

NetPulse is a FastAPI, SQLite, React, and TypeScript network operations dashboard. It supports device registration, persistent storage, backend search and filtering, and read-only device and alert analytics.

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

## Analytics and demo alerts

`GET /analytics/devices` returns fleet totals, grouped device-type/status counts, alert totals per device (including devices with no alerts), repeated-alert devices, and the latest alert per device. The existing app uses Python's `sqlite3` module, so analytics follows that architecture and uses SQLite aggregation, joins, grouping, `HAVING`, and timestamp-ordered subqueries.

The alert table is added without replacing the existing `devices` table. To seed four marked demo alerts, the script backs up an existing database to `result/netpulse.db.before-demo-alerts.bak` before its first write, then safely ignores duplicate demo keys:

```bash
python -m scripts.seed_demo_alerts
```

Run the same command again to verify it remains at four demo alerts. To remove only these marked rows:

```bash
python -m scripts.seed_demo_alerts --clean
```

Browser evidence and the pre-alert database backup are in [`result/`](result/).