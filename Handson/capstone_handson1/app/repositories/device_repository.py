from copy import deepcopy


class InMemoryDeviceRepository:
    def __init__(self) -> None:
        self.devices = {}
        self.alerts = []

    def add_device(self, device: dict) -> dict:
        stored = deepcopy(device)
        self.devices[stored["device_id"]] = stored
        return deepcopy(stored)

    def list_devices(self) -> list[dict]:
        return deepcopy(list(self.devices.values()))

    def get_device(self, device_id: str) -> dict | None:
        device = self.devices.get(device_id)
        return deepcopy(device) if device is not None else None

    def update_status(self, device_id: str, status: str) -> dict:
        self.devices[device_id]["status"] = status
        return deepcopy(self.devices[device_id])

    def save_alert(self, alert: dict) -> dict:
        stored = deepcopy(alert)
        self.alerts.append(stored)
        return deepcopy(stored)

    def list_alerts(self) -> list[dict]:
        return deepcopy(self.alerts)
