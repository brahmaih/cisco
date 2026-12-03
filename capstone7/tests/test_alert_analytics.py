import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import Alert, Device
from scripts.seed_alerts import cleanup_demo_alerts, seed_demo_alerts


@pytest.fixture
def db():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    with sessionmaker(bind=engine, expire_on_commit=False)() as session:
        yield session
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture
def client(db):
    app.dependency_overrides[get_db] = lambda: db
    test_client = TestClient(app)
    yield test_client
    test_client.close()
    app.dependency_overrides.clear()


def test_empty_analytics(client):
    response = client.get("/analytics/devices")
    assert response.status_code == 200
    assert response.json() == {
        "device_totals": {"total": 0, "online": 0, "offline": 0},
        "devices_by_type": [],
        "devices_by_status": [],
        "total_alerts": 0,
        "alert_counts_per_device": [],
        "repeated_alert_devices": [],
        "latest_alerts": [],
    }


def test_grouped_totals_join_having_and_latest_alert(client, db):
    router = Device(name="RTR-103", device_type="router", ip_address="192.0.2.103", status="offline")
    switch = Device(name="SW-200", device_type="switch", ip_address="192.0.2.200", status="online")
    db.add_all([router, switch])
    db.flush()
    db.add_all([
        Alert(device_id=router.device_id, title="High CPU", severity="warning", demo=False),
        Alert(device_id=router.device_id, title="Packet loss", severity="critical", demo=False),
        Alert(device_id=switch.device_id, title="Link down", severity="critical", demo=False),
    ])
    db.commit()

    data = client.get("/analytics/devices").json()
    assert data["device_totals"] == {"total": 2, "online": 1, "offline": 1}
    assert data["devices_by_type"] == [
        {"device_type": "router", "total": 1, "online": 0, "offline": 1},
        {"device_type": "switch", "total": 1, "online": 1, "offline": 0},
    ]
    assert data["total_alerts"] == 3
    assert data["repeated_alert_devices"][0]["name"] == "RTR-103"
    assert data["repeated_alert_devices"][0]["alert_count"] == 2
    assert {row["name"]: row["alert_count"] for row in data["alert_counts_per_device"]} == {
        "RTR-103": 2,
        "SW-200": 1,
    }
    assert len(data["latest_alerts"]) == 2
    assert any(row["device_name"] == "RTR-103" for row in data["latest_alerts"])


def test_demo_alert_seed_is_repeatable_and_cleanup_limited(client, db):
    device = Device(name="Existing", device_type="server", ip_address="192.0.2.250", status="offline")
    other = Device(name="Other", device_type="switch", ip_address="192.0.2.251", status="online")
    original = Alert(device_id=None, title="Original", severity="critical", demo=False)
    db.add_all([device, other])
    db.flush()
    original.device_id = device.device_id
    db.add(original)
    db.commit()

    assert seed_demo_alerts(db) == (4, 0)
    assert seed_demo_alerts(db) == (0, 4)
    assert db.scalar(select(func.count()).select_from(Alert)) == 5
    assert cleanup_demo_alerts(db) == 4
    assert db.scalar(select(func.count()).select_from(Alert)) == 1
