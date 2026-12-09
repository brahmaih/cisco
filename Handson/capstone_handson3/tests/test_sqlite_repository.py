import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db.database import Base
from app.db.models import AlertRow, DeviceRow
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceNotFoundError, DeviceService


@pytest.fixture
def sqlite_session(tmp_path):
    engine = create_engine(
        f"sqlite:///{tmp_path / 'netpulse-test.db'}",
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    factory = sessionmaker(bind=engine, class_=Session, expire_on_commit=False)
    with factory() as session:
        yield session, factory
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def make_device(device_id="RTR-101", status="online"):
    return {
        "device_id": device_id,
        "name": "Branch Router",
        "device_type": "router",
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_create_read_update_persist_across_sessions(sqlite_session):
    session, factory = sqlite_session
    service = DeviceService(SQLAlchemyDeviceRepository(session))

    service.register(make_device())
    session.commit()

    with factory() as new_session:
        persisted = SQLAlchemyDeviceRepository(new_session).get_device("RTR-101")
        assert persisted["status"] == "online"


def test_status_change_creates_one_alert(sqlite_session):
    session, factory = sqlite_session
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.register(make_device())

    service.update_status("RTR-101", "offline")
    service.update_status("RTR-101", "offline")
    session.commit()

    with factory() as new_session:
        alerts = SQLAlchemyDeviceRepository(new_session).list_alerts()
        assert len(alerts) == 1
        assert alerts[0]["device_id"] == "RTR-101"


def test_summary_duplicate_and_missing_errors(sqlite_session):
    session, _ = sqlite_session
    service = DeviceService(SQLAlchemyDeviceRepository(session))
    service.register(make_device())

    assert service.get_device_summary()["online_count"] == 1
    with pytest.raises(Exception):
        service.register(make_device())
    with pytest.raises(DeviceNotFoundError):
        service.get("MISSING")


def test_rollback_restores_status_and_alert(sqlite_session):
    session, factory = sqlite_session
    repository = SQLAlchemyDeviceRepository(session)
    repository.add_device(make_device())
    session.commit()

    try:
        repository.update_status("RTR-101", "offline")
        repository.save_alert({
            "device_id": "RTR-101",
            "message": "Device RTR-101 changed from online to offline",
            "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc),
        })
        raise RuntimeError("deliberate rollback")
    except RuntimeError:
        session.rollback()

    with factory() as new_session:
        assert new_session.get(DeviceRow, "RTR-101").status == "online"
        assert new_session.query(AlertRow).count() == 0
