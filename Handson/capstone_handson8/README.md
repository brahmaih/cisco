# NetPulse Django

An independent Django implementation of the NetPulse network-monitoring scenario. It uses Django's built-in SQLite database, ORM, administration site, and server-rendered templates; it does not depend on the earlier NetPulse applications or databases.

## Setup

Requires Python 3.10 or later. From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py check
python manage.py test
python manage.py runserver 127.0.0.1:8085
```

On Windows PowerShell, create and activate the environment with `python -m venv .venv` and `.\.venv\Scripts\Activate.ps1`. Create an administrator interactively with `python manage.py createsuperuser`; do not commit credentials.

Open the dashboard at <http://127.0.0.1:8085/>. Device inventory is at <http://127.0.0.1:8085/devices/> and the Django Admin is at <http://127.0.0.1:8085/admin/>.

## Data and migrations

`devices.Device` records an ID, name, device type, IP address, online status, location, and creation time. `device_id` is unique. The default status is Online. Apply model changes with:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py makemigrations --check --dry-run
python manage.py showmigrations devices
```

The SQLite database is local to this project at `db.sqlite3` and is excluded from version control.

## Seed data

```bash
python manage.py seed_devices
python manage.py seed_devices
```

The command uses `get_or_create` by device ID and never overwrites or deletes records. On a fresh database the first run creates 15 devices (5 routers, 5 switches, 5 servers), with 11 Online, 4 Offline, and 5 locations. The second run creates 0 additional devices. Dashboard totals always come from the current database, so existing manually added records remain included.

## Django ORM examples

```bash
python manage.py shell
```

```python
from devices.models import Device
Device.objects.all()
Device.objects.count()
Device.objects.filter(status="Online")
Device.objects.filter(device_type="Router")
Device.objects.filter(location="Chennai")
Device.objects.filter(device_name__icontains="server")
```

QuerySets express database operations in Python; for example, `filter(status="Online")` becomes a SQL `WHERE` condition and `count()` becomes a database count query.

## Request flow

Browser request -> Django URL route -> view -> model/ORM -> SQLite -> template -> browser. The dashboard calculates totals with ORM queries; the inventory view applies search and type/status filters from safe GET parameters.

## Screenshot checklist

- Admin device list with Add and Change actions.
- Seeded dashboard showing 15 total, 11 online, 4 offline, and 5 locations on a fresh database.
- Inventory search and status/type filters, plus the Add Device link.
- First and second `seed_devices` output and passing `python manage.py test` results.