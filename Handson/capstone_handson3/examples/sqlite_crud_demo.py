from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.db.database import Base
from app.db.models import DeviceRow


def run_demo() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(bind=engine)

    with Session(engine) as session:
        device = DeviceRow(
            device_id="DEMO-1",
            name="Demo Router",
            device_type="router",
            ip_address="10.0.0.1",
            status="online",
        )
        session.add(device)
        session.commit()
        print("Create: added DEMO-1")

        row = session.scalar(select(DeviceRow).where(DeviceRow.device_id == "DEMO-1"))
        print("Read:", row.device_id, row.status)

        row.status = "offline"
        session.commit()
        print("Update: DEMO-1 changed to offline")

        session.delete(row)
        session.commit()
        print("Delete: removed DEMO-1")

        print("Remaining devices:", session.scalars(select(DeviceRow)).all())


if __name__ == "__main__":
    run_demo()
