import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import DEFAULT_PAGE_SIZE, app
from app.models import Device
from scripts.seed_devices import DEMO_DEVICES, seed_devices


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


def test_seed_exact_dataset_and_idempotency(db):
    original = Device(
        name="Original", device_type="server", ip_address="192.0.2.1", status="online"
    )
    db.add(original)
    db.commit()
    original_id = original.device_id
    assert seed_devices(db) == (15, 0)
    assert seed_devices(db) == (0, 15)
    records = db.scalars(select(Device)).all()
    assert len(records) == 16
    assert db.get(Device, original_id).name == "Original"
    assert {(d.name, d.device_type, d.ip_address, d.status) for d in records if d.name != "Original"} == set(DEMO_DEVICES)


def test_seed_skips_conflicts_without_overwriting(db):
    db.add(Device(name="Cisco-Core-Router-01", device_type="server", ip_address="192.0.2.5", status="offline"))
    db.commit()
    assert seed_devices(db) == (14, 1)
    original = db.scalar(select(Device).where(Device.name == "Cisco-Core-Router-01"))
    assert (original.device_type, original.ip_address, original.status) == ("server", "192.0.2.5", "offline")


def test_list_filter_search_pagination_and_request_id(client, db):
    seed_devices(db)
    response = client.get("/devices", headers={"X-Request-ID": "test-request"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "test-request"
    devices = response.json()
    assert len(devices) == 15
    assert [d["device_id"] for d in devices] == sorted(d["device_id"] for d in devices)
    assert len(client.get("/devices", params={"status": "offline"}).json()) == 4
    assert len(client.get("/devices", params={"device_type": "router"}).json()) == 5
    assert len(client.get("/devices", params={"search": "cisco"}).json()) == 2
    assert client.get("/devices", params={"limit": 5, "offset": 5}).json() == devices[5:10]
    assert client.get("/devices", params={"search": "%"}).json() == []
    assert client.get("/devices", params={"status": "online", "device_type": "router"}).json() == [
        d for d in devices if d["status"] == "online" and d["device_type"] == "router"
    ]


def test_offset_without_limit_and_no_pagination(client, db):
    for i in range(DEFAULT_PAGE_SIZE + 5):
        db.add(Device(device_id=f"{i:03}", name=f"Device {i}", device_type="server", ip_address=f"192.0.2.{i + 1}", status="online"))
    db.commit()
    devices = client.get("/devices").json()
    assert len(devices) == DEFAULT_PAGE_SIZE + 5
    assert client.get("/devices", params={"offset": 1}).json() == devices[1:1 + DEFAULT_PAGE_SIZE]
    assert client.get("/devices", params={"limit": 3}).json() == devices[:3]


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}])
def test_invalid_pagination(client, params):
    assert client.get("/devices", params=params).status_code == 422


def test_create_update_read_delete(client):
    payload = {"name": "New", "device_type": "router", "ip_address": "192.0.2.1"}
    created = client.post("/devices", json=payload)
    assert created.status_code == 201
    device = created.json()
    assert device["status"] == "offline"
    assert client.post("/devices", json=payload).status_code == 409
    assert client.post("/devices", json={**payload, "name": "Other", "ip_address": "invalid"}).status_code == 422
    path = f"/devices/{device['device_id']}"
    assert client.get(path).json() == device
    assert client.patch(f"{path}/status", json={"status": "online"}).json()["status"] == "online"
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404


def test_generated_request_id(client):
    response = client.get("/devices")
    assert response.headers["X-Request-ID"]
