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


def test_analytics_includes_grouped_devices_and_empty_alert_counts(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        response = client.get("/analytics/devices")
    data = response.json()
    assert response.status_code == 200
    assert data["devices"]["total"] == 16
    assert data["devices"]["online"] == 12
    assert data["devices"]["offline"] == 4
    assert {row["device_type"] for row in data["devices"]["by_type"]} == {"router", "switch", "server"}
    assert data["alerts"]["total"] == 0
    assert len(data["alerts"]["by_device"]) == 16
    assert all(row["alert_count"] == 0 for row in data["alerts"]["by_device"])
    assert data["alerts"]["repeated_devices"] == []
    assert data["alerts"]["latest"] == []


def test_analytics_joins_repeated_alerts_and_latest_per_device(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        with main.connect() as connection:
            connection.executemany(
                """INSERT INTO alerts
                   (device_id, alert_key, category, severity, message, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                [
                    ("RTR-103", "TEST-H7-1", "connectivity", "critical", "Link down", "2026-12-05T10:00:00Z"),
                    ("RTR-103", "TEST-H7-2", "latency", "warning", "Latency elevated", "2026-12-05T11:00:00Z"),
                    ("SWH-102", "TEST-H7-3", "connectivity", "warning", "Port unavailable", "2026-12-05T09:00:00Z"),
                    ("RTR-103", "TEST-H7-4", "connectivity", "info", "Older event arrived late", "2026-12-05T10:30:00Z"),
                ],
            )
        data = client.get("/analytics/devices").json()
    assert data["alerts"]["total"] == 4
    assert next(row for row in data["alerts"]["by_device"] if row["device_id"] == "SWH-103")["alert_count"] == 0
    assert data["alerts"]["repeated_devices"] == [
        {"device_id": "RTR-103", "name": "Singapore Branch Router", "alert_count": 3}
    ]
    assert {row["device_id"] for row in data["alerts"]["latest"]} == {"RTR-103", "SWH-102"}
    assert next(row for row in data["alerts"]["latest"] if row["device_id"] == "RTR-103")["message"] == "Latency elevated"


def test_analytics_handles_empty_database(tmp_path, monkeypatch):
    with client_for(tmp_path, monkeypatch) as client:
        with main.connect() as connection:
            connection.execute("DELETE FROM alerts")
            connection.execute("DELETE FROM devices")
        data = client.get("/analytics/devices").json()
    assert data["devices"] == {"total": 0, "online": 0, "offline": 0, "by_type": []}
    assert data["alerts"] == {"total": 0, "by_device": [], "repeated_devices": [], "latest": []}


def test_demo_alert_seed_is_repeatable_and_cleanup_preserves_other_alerts(tmp_path, monkeypatch):
    from scripts import seed_demo_alerts

    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "demo.db")
    monkeypatch.setattr(seed_demo_alerts, "BACKUP_PATH", tmp_path / "demo-backup.db")
    assert seed_demo_alerts.run() == 4
    assert seed_demo_alerts.run() == 4
    with main.connect() as connection:
        connection.execute(
            """INSERT INTO alerts
               (device_id, alert_key, category, severity, message, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ("RTR-101", "MANUAL-ALERT", "availability", "info", "Learner alert", "2026-12-05T12:00:00Z"),
        )
    assert seed_demo_alerts.run(clean=True) == 4
    with main.connect() as connection:
        assert connection.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 1
        assert connection.execute("SELECT alert_key FROM alerts").fetchone()[0] == "MANUAL-ALERT"