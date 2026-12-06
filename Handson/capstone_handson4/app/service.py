import asyncio

import structlog

from app.repository import DeviceRepository
from app.schemas import DeviceCreate, DeviceSummary, ProbeResult

logger = structlog.get_logger("netpulse.service")


class DeviceAlreadyExists(Exception):
    pass


class DeviceNotFound(Exception):
    pass


class DeviceService:
    def __init__(self, repository: DeviceRepository):
        self.repository = repository

    def create_device(self, device: DeviceCreate):
        if self.repository.get(device.device_id) is not None:
            raise DeviceAlreadyExists(device.device_id)
        record = self.repository.create(device)
        logger.info("device_registered", device_id=record.device_id, device_type=record.device_type)
        return record

    def list_devices(self):
        return self.repository.list_devices()

    def get_device(self, device_id: str):
        record = self.repository.get(device_id)
        if record is None:
            raise DeviceNotFound(device_id)
        return record

    def update_status(self, device_id: str, status: str):
        record, changed, creates_alert = self.repository.update_status(device_id, status)
        if record is None:
            raise DeviceNotFound(device_id)
        if changed:
            logger.info("device_status_changed", device_id=device_id, status=status)
        if creates_alert:
            logger.warning("offline_alert_created", device_id=device_id)
        return record

    def list_alerts(self):
        return self.repository.list_alerts()

    def summary(self) -> DeviceSummary:
        return self.repository.summary()

    async def probe(self, device_id: str) -> ProbeResult:
        self.get_device(device_id)
        await asyncio.sleep(0.05)
        return ProbeResult(device_id=device_id, simulated=True, reachable=True)