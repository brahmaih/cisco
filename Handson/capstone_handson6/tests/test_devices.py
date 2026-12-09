from fastapi.testclient import TestClient

from app import main


def client_for(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "test.db")
    return TestClient(main.app)


def test_seed_inventory_and_request_id(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        response = client.get("/devices", headers={"X-Request-ID": "test-request-1"})
    assert response.status_code == 200
    assert len(response.json()) == 16
    assert response.headers["X-Request-ID"] == "test-request-1"


def test_create_persists_device_and_rejects_duplicate_values(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        payload = {"device_id": "RTR-106", "name": "Chennai Edge Router", "device_type": "router", "ip_address": "192.168.80.10"}
        created = client.post("/devices", json=payload)
        duplicate_ip = client.post("/devices", json={**payload, "device_id": "RTR-107"})
        duplicate_id = client.post("/devices", json={**payload, "ip_address": "192.168.80.11"})
        inventory = client.get("/devices", params={"search": "192.168.80.10"})
    assert created.status_code == 201
    assert created.json()["device_id"] == "RTR-106"
    assert created.json()["status"] == "online"
    assert duplicate_ip.status_code == 409
    assert duplicate_ip.json()["detail"] == "A device with this IP address is already registered"
    assert duplicate_id.status_code == 409
    assert duplicate_id.json()["detail"] == "This device ID is already registered"
    assert inventory.json()[0]["name"] == payload["name"]


def test_search_and_combined_filters(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        results = client.get("/devices", params={"search": "Chennai", "status": "online", "device_type": "router"})
        missing = client.get("/devices", params={"search": "NoSuchDevice"})
    assert [row["name"] for row in results.json()] == ["Chennai Edge Router"]
    assert missing.json() == []


def test_invalid_ip_and_type_are_rejected(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        invalid_ip = client.post("/devices", json={"device_id": "BAD-01", "name": "Bad Device", "device_type": "router", "ip_address": "not-an-ip"})
        invalid_type = client.post("/devices", json={"device_id": "BAD-02", "name": "Bad Device", "device_type": "firewall", "ip_address": "10.0.0.1"})
        invalid_trimmed_name = client.post("/devices", json={"device_id": "BAD-03", "name": " A ", "device_type": "router", "ip_address": "10.0.0.2"})
    assert invalid_ip.status_code == 422
    assert invalid_type.status_code == 422
    assert invalid_trimmed_name.status_code == 422