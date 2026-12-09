"""Insert the Hands-on 5 demo devices without changing existing devices."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import Base, SessionLocal, engine
from app.models import Device


DEMO_DEVICES = (
    ("Cisco-Core-Router-01", "router", "192.168.60.11", "online"),
    ("Branch-Router-02", "router", "192.168.60.12", "offline"),
    ("Office-Router-03", "router", "192.168.60.13", "online"),
    ("Edge-Router-04", "router", "192.168.60.14", "online"),
    ("Lab-Router-05", "router", "192.168.60.15", "offline"),
    ("Cisco-Edge-Switch-01", "switch", "10.20.60.21", "online"),
    ("Floor-Switch-02", "switch", "10.20.60.22", "online"),
    ("Branch-Switch-03", "switch", "10.20.60.23", "offline"),
    ("Lab-Switch-04", "switch", "10.20.60.24", "online"),
    ("Access-Switch-05", "switch", "10.20.60.25", "online"),
    ("App-Server-01", "server", "172.16.60.31", "online"),
    ("Database-Server-02", "server", "172.16.60.32", "online"),
    ("Backup-Server-03", "server", "172.16.60.33", "offline"),
    ("File-Server-04", "server", "172.16.60.34", "online"),
    ("Monitoring-Server-05", "server", "172.16.60.35", "online"),
)


def seed_devices(session: Session) -> tuple[int, int]:
    inserted = skipped = 0
    for name, device_type, ip_address, status in DEMO_DEVICES:
        existing = session.scalar(
            select(Device).where(or_(Device.name == name, Device.ip_address == ip_address))
        )
        if existing:
            skipped += 1
            print(f"Skipped {name}: name or IP already exists")
            continue
        session.add(Device(name=name, device_type=device_type, ip_address=ip_address, status=status))
        inserted += 1
    session.commit()
    return inserted, skipped


def main():
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        inserted, skipped = seed_devices(session)
    print(f"Inserted: {inserted}; skipped: {skipped}")


if __name__ == "__main__":
    main()
