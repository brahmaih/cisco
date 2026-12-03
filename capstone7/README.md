# NetPulse

This is a new, standalone implementation of Hands-on 5. It does not contain
the application or database from earlier hands-on exercises.

## Setup and run

From the project directory on Linux/macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_devices.py
python scripts/seed_devices.py
python -m pytest -q
python -m uvicorn app.main:app --reload
```

On Windows, activate the environment with `.venv\Scripts\Activate.ps1` instead.
The SQLite database is `netpulse.db` in the project directory. Seeding skips
existing names or IP addresses without modifying them; conflicting records are
reported individually. A fresh database contains 15 devices: 11 online and
4 offline. Device IDs are generated UUID strings.

In another terminal:

```sh
cd frontend
npm install
npm run build
npm run dev
```

Open the Vite URL printed in the terminal (typically <http://localhost:5173/>).
Keep the API running at <http://127.0.0.1:8000/>. The Vite development server
proxies `/devices` to the API. Swagger is at <http://127.0.0.1:8000/docs>.
The proxy is for Vite's development server; a production deployment must
provide its own same-origin reverse proxy for `/devices`.

## Hands-on 7 analytics

The read-only `GET /analytics/devices` endpoint reports device totals, grouped
device counts, alert totals, per-device alert counts, repeated-alert devices
and the latest alert for each affected device. Demo alerts can be inserted
idempotently with:

```sh
python scripts/seed_alerts.py
python scripts/seed_alerts.py  # safely inserts nothing
python scripts/seed_alerts.py --cleanup
```

The list endpoint returns all devices by default. It supports `status`,
`device_type`, case-insensitive name `search`, `limit` (1–100), and `offset`
(0 or greater). An offset without a limit uses a page size of 20; results are
sorted by device ID before pagination. Request IDs are returned in the
`X-Request-ID` header. The API also supports creation, lookup, status updates
and deletion via the Swagger interface.
