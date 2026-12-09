from __future__ import annotations

import argparse
import sqlite3
from pathlib import Path

from app import main


REPO_ROOT = Path(__file__).resolve().parents[1]
BACKUP_PATH = REPO_ROOT / "result" / "netpulse.db.before-demo-alerts.bak"
DEMO_ALERTS = [
    ("RTR-103", "DEMO-H7-RTR103-001", "connectivity", "critical", "DEMO: branch router lost upstream connectivity", "2026-12-05T09:18:00Z"),
    ("RTR-103", "DEMO-H7-RTR103-002", "latency", "warning", "DEMO: branch router latency exceeded threshold", "2026-12-05T10:42:00Z"),
    ("SWH-102", "DEMO-H7-SWH102-001", "connectivity", "warning", "DEMO: access switch uplink is unavailable", "2026-12-05T08:55:00Z"),
    ("SRV-104", "DEMO-H7-SRV104-001", "availability", "critical", "DEMO: backup server heartbeat missed", "2026-12-05T10:05:00Z"),
]


def backup_database() -> None:
    database_path = main.DATABASE_PATH
    if not database_path.exists() or BACKUP_PATH.exists():
        return
    BACKUP_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database_path) as source, sqlite3.connect(BACKUP_PATH) as backup:
        source.backup(backup)


def run(clean: bool = False) -> int:
    backup_database()
    main.initialize_database()
    with main.connect() as connection:
        if clean:
            cursor = connection.execute("DELETE FROM alerts WHERE alert_key LIKE 'DEMO-H7-%'")
            return cursor.rowcount
        existing = {
            row[0]
            for row in connection.execute(
                "SELECT device_id FROM devices WHERE device_id IN ('RTR-103', 'SWH-102', 'SRV-104')"
            )
        }
        required = {alert[0] for alert in DEMO_ALERTS}
        missing = sorted(required - existing)
        if missing:
            raise RuntimeError(f"Demo alerts require existing devices: {', '.join(missing)}")
        connection.executemany(
            """INSERT OR IGNORE INTO alerts
               (device_id, alert_key, category, severity, message, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            DEMO_ALERTS,
        )
        return connection.execute("SELECT COUNT(*) FROM alerts WHERE alert_key LIKE 'DEMO-H7-%'").fetchone()[0]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Seed or remove only NetPulse Hands-on 7 demo alerts.")
    parser.add_argument("--clean", action="store_true", help="remove only alerts marked DEMO-H7")
    args = parser.parse_args()
    count = run(clean=args.clean)
    action = "remaining demo alerts" if args.clean else "demo alerts present"
    print(f"{count} {action}; backup: {BACKUP_PATH}")