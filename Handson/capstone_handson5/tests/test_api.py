import os

os.environ["NETPULSE_DATABASE_URL"] = "sqlite:///./test_netpulse.db"

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_create_and_filter_devices():
    created = client.post("/devices", json={
        "name": "Cisco-Core-Router-01",
        "device_type": "router",
        "ip_address": "192.168.60.11",
        "status": "online",
    })
    assert created.status_code == 201

    response = client.get("/devices", params={"device_type": "router", "search": "Cisco"})
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.headers["x-request-id"] == "netpulse-dashboard"


def test_invalid_pagination():
    assert client.get("/devices", params={"limit": 0}).status_code == 422
    assert client.get("/devices", params={"limit": 101}).status_code == 422
    assert client.get("/devices", params={"offset": -1}).status_code == 422
