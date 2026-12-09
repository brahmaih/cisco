import io
import json
import logging


def device_payload(device_id="RTR-TEST"):
    return {
        "device_id": device_id,
        "name": "Test Router",
        "device_type": "router",
        "ip_address": "192.168.10.41",
        "status": "online",
    }


def test_request_id_is_returned_and_unsafe_value_is_replaced(client):
    response = client.get("/health", headers={"X-Request-ID": "lab-trace-101"})
    assert response.headers["X-Request-ID"] == "lab-trace-101"

    unsafe = client.get("/health", headers={"X-Request-ID": "not safe\nvalue"})
    assert unsafe.headers["X-Request-ID"] != "not safe\nvalue"
    assert len(unsafe.headers["X-Request-ID"]) == 36


def test_status_transition_creates_one_alert_and_logs_shared_request_id(client):
    handler = logging.getLogger("netpulse").handlers[0]
    previous_stream = handler.stream
    output = io.StringIO()
    handler.setStream(output)
    try:
        assert client.post("/devices", json=device_payload()).status_code == 201

        response = client.patch(
            "/devices/RTR-TEST/status",
            json={"status": "offline"},
            headers={"X-Request-ID": "lab-trace-test"},
        )
        assert response.status_code == 200
        assert response.headers["X-Request-ID"] == "lab-trace-test"
        assert response.json()["status"] == "offline"
        assert len(client.get("/alerts").json()) == 1

        client.patch("/devices/RTR-TEST/status", json={"status": "offline"})
        assert len(client.get("/alerts").json()) == 1
    finally:
        handler.setStream(previous_stream)

    events = [json.loads(line) for line in output.getvalue().splitlines() if line.startswith("{")]
    trace_events = [event for event in events if event.get("request_id") == "lab-trace-test"]
    assert any(event["event"] == "device_status_changed" for event in trace_events)
    assert any(event["event"] == "offline_alert_created" for event in trace_events)
    assert any(
        event["event"] == "request_completed" and event["status_code"] == 200
        for event in trace_events
    )


def test_existing_error_and_probe_contract(client):
    assert client.get("/devices/unknown-404").status_code == 404
    assert client.post("/devices", json=device_payload()).status_code == 201
    assert client.post("/devices", json=device_payload()).status_code == 409
    assert client.patch("/devices/RTR-TEST/status", json={"status": "sleeping"}).status_code == 422

    probe = client.get("/devices/RTR-TEST/probe")
    assert probe.json() == {"device_id": "RTR-TEST", "simulated": True, "reachable": True}
    assert client.get("/devices/RTR-TEST").json()["status"] == "online"
    assert client.get("/alerts").json() == []


def test_summary_counts_devices_and_types(client):
    client.post("/devices", json=device_payload("RTR-A"))
    client.post("/devices", json={**device_payload("SW-A"), "device_type": "switch"})
    client.patch("/devices/RTR-A/status", json={"status": "offline"})

    assert client.get("/devices/summary").json() == {
        "total_devices": 2,
        "online_count": 1,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }