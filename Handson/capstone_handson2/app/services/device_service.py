from __future__ import annotations

from app.events import create_offline_alert
from app.repositories.contracts import DeviceRepository


class DeviceAlreadyExistsError(Exception):
    pass


class DeviceNotFoundError(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository) -> None:
        self.repository = repository

    def register(self, device: dict) -> dict:
        if self.repository.get_device(device["device_id"]):
            raise DeviceAlreadyExistsError(device["device_id"])
        return self.repository.add_device(device)

    def list(self) -> list[dict]:
        return self.repository.list_devices()

    def get(self, device_id: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)
        return device

    def update_status(self, device_id: str, status: str) -> dict:
        device = self.repository.get_device(device_id)
        if device is None:
            raise DeviceNotFoundError(device_id)

        previous_status = device["status"]
        if previous_status == "online" and status == "offline":
            updated = self.repository.update_status(device_id, status)
            create_offline_alert(self.repository, device_id)
            return updated

        return self.repository.update_status(device_id, status)

    def list_alerts(self) -> list[dict]:
        return self.repository.list_alerts()

    def get_device_summary(self) -> dict:
        devices = self.repository.list_devices()
        device_types = sorted({device["device_type"] for device in devices})
        online_count = sum(device["status"] == "online" for device in devices)
        offline_count = sum(device["status"] == "offline" for device in devices)
        return {
            "total_devices": len(devices),
            "online_count": online_count,
            "offline_count": offline_count,
            "device_types": device_types,
        }
