# NetPulse Result Evidence

## Screenshot files

- `screenshots/dashboard.png` - Dashboard with 15 total, 11 online, 4 offline, and 5 locations.
- `screenshots/inventory_filtered.png` - Inventory filtered to Router and Online devices.
- `screenshots/admin_login.png` - Django Admin login page. Device CRUD evidence requires an interactively created superuser.

## Verification

- Django check: passed.
- Migration check: no changes detected.
- Django tests: 9 passed.
- First seed run: 15 created, 0 existing.
- Second seed run: 0 created, 15 existing.
- Current database: 15 total, 11 online, 4 offline, 5 locations.
