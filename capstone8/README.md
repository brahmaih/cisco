# NetPulse Django

Independent Django implementation of the NetPulse network-monitoring dashboard.

## Setup

Linux/macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_devices
python manage.py runserver 127.0.0.1:8085
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_devices
python manage.py runserver 127.0.0.1:8085
```

Open:

- Dashboard: http://127.0.0.1:8085/
- Inventory: http://127.0.0.1:8085/devices/
- Admin: http://127.0.0.1:8085/admin/

Create an Admin account interactively with `python manage.py createsuperuser`. Do not commit credentials or passwords.

## Django MTV flow

Browser request -> URL route -> Django view -> `Device` model/ORM -> SQLite -> template -> rendered browser response.

## Django ORM

```python
python manage.py shell
```

```python
from devices.models import Device
Device.objects.all()
Device.objects.count()
Device.objects.filter(status="Online")
Device.objects.filter(device_type="Router")
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="router")
```

ORM queries map to SQL but keep application code database-portable. `device_name__icontains` performs a case-insensitive containment lookup.

## Seed data

`python manage.py seed_devices` inserts exactly 15 predefined records: 5 Router, 5 Switch, 5 Server, 11 Online and 4 Offline across 5 locations. It uses `get_or_create(device_id=...)`, so repeated runs do not overwrite or duplicate records.

On a fresh database:

- Second seed run: 0 created
- Dashboard: 15 total, 11 online, 4 offline, 5 locations

Existing learner records are preserved and increase the derived totals.

## Validation

```sh
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py check
python manage.py test devices
```

The tests cover model defaults and uniqueness, Admin registration, dashboard counts, search and filters, empty inventory state, the Add Device link, seed idempotency, and preservation of existing records.

This project does not use FastAPI, React, DRF, Docker, microservices, or external APIs.
