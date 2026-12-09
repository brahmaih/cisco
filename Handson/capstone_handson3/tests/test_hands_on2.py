import asyncio

import pytest

from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)
from app.services.probe import simulate_device_probe


@pytest.fixture
def service():
    return DeviceService(InMemoryDeviceRepository())


def make_device(device_id: str, device_type: str, status: str = "online") -> dict:
    return {
        "device_id": device_id,
        "name": f"Device {device_id}",
        "device_type": device_type,
        "ip_address": "192.168.10.1",
        "status": status,
    }


def test_empty_device_summary(service):
    assert service.get_device_summary() == {
        "total_devices": 0,
        "online_count": 0,
        "offline_count": 0,
        "device_types": [],
    }


def test_populated_summary_has_sorted_unique_types(service):
    service.register(make_device("RTR-101", "router", "offline"))
    service.register(make_device("SW-102", "switch", "online"))
    service.register(make_device("RTR-103", "router", "online"))

    assert service.get_device_summary() == {
        "total_devices": 3,
        "online_count": 2,
        "offline_count": 1,
        "device_types": ["router", "switch"],
    }


def test_duplicate_device_remains_domain_exception(service):
    service.register(make_device("RTR-101", "router"))
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device("RTR-101", "router"))


def test_missing_device_remains_domain_exception(service):
    with pytest.raises(DeviceNotFoundError):
        service.get("RTR-404")


def test_simulate_device_probe():
    result = asyncio.run(simulate_device_probe("RTR-101"))
    assert result == {
        "device_id": "RTR-101",
        "reachable": True,
        "simulated": True,
    }
