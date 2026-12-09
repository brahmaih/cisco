# Workspace instructions

- This is an independent Django 6 NetPulse application.
- Project: `netpulse_django`; app: `devices`; database: `db.sqlite3`.
- Preserve the Django Model-Template-View architecture.
- Do not introduce FastAPI, React, DRF, Docker, external APIs, or earlier NetPulse databases.
- Use Django ORM and server-rendered templates for inventory behavior.
- Use `get_or_create(device_id=...)` for repeatable seed data.
- Run migrations and Django tests after implementation changes.
