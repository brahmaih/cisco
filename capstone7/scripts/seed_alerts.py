"""Idempotently add clearly marked demo alerts to existing NetPulse devices."""

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import Alert, Device


DEMO_TITLES = (
    "[DEMO] Link latency threshold exceeded",
    "[DEMO] Interface packet loss detected",
    "[DEMO] Backup polling timeout",
)


def seed_demo_alerts(session: Session) -> tuple[int, int]:
    repeated_device = session.scalar(
        select(Device).where(Device.name == "RTR-103")
    )
    if repeated_device is None:
        repeated_device = session.scalar(
            select(Device).where(Device.status == "offline").order_by(Device.name)
        )
    if repeated_device is None:
        repeated_device = session.scalar(select(Device).order_by(Device.name))
    if repeated_device is None:
        return 0, 0

    second_device = session.scalar(
        select(Device).where(
            Device.device_id != repeated_device.device_id
        ).order_by(Device.name)
    )

    specs = [
        (repeated_device, DEMO_TITLES[0], "warning", 0),
        (repeated_device, DEMO_TITLES[1], "critical", 1),
        (repeated_device, "[DEMO] CPU utilization spike", "warning", 2),
    ]
    if second_device is not None:
        specs.append((second_device, DEMO_TITLES[2], "warning", 3))

    now = datetime.now(timezone.utc)
    inserted = 0
    skipped = 0
    for device, title, severity, age in specs:
        existing = session.scalar(
            select(Alert).where(Alert.demo.is_(True), Alert.device_id == device.device_id, Alert.title == title)
        )
        if existing is not None:
            skipped += 1
            continue
        session.add(Alert(
            device_id=device.device_id,
            title=title,
            severity=severity,
            demo=True,
            created_at=now - timedelta(minutes=age),
        ))
        inserted += 1
    session.commit()
    return inserted, skipped


def cleanup_demo_alerts(session: Session) -> int:
    alerts = session.scalars(select(Alert).where(Alert.demo.is_(True))).all()
    removed = len(alerts)
    for alert in alerts:
        session.delete(alert)
    session.commit()
    return removed


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--cleanup", action="store_true", help="Remove only marked demo alerts")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        if args.cleanup:
            print(f"Removed demo alerts: {cleanup_demo_alerts(session)}")
        else:
            inserted, skipped = seed_demo_alerts(session)
            print(f"Inserted demo alerts: {inserted}; skipped existing: {skipped}")


if __name__ == "__main__":
    main()
