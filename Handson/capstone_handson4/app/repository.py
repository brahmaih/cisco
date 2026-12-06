from typing import Protocol

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import AlertRecord, DeviceRecord
from app.schemas import DeviceCreate, DeviceSummary, DeviceView


class DeviceRepository(Protocol):
    def create(self, device: DeviceCreate) -> DeviceRecord: ...
    def list_devices(self) -> list[DeviceRecord]: ...
    def get(self, device_id: str) -> DeviceRecord | None: ...
    def update_status(self, device_id: str, status: str) -> tuple[DeviceRecord | None, bool, bool]: ...
    def list_alerts(self) -> list[AlertRecord]: ...
    def summary(self) -> DeviceSummary: ...


class SQLiteDeviceRepository:
    def __init__(self, session: Session):
        self.session = session

    def create(self, device: DeviceCreate) -> DeviceRecord:
        record = DeviceRecord(**device.model_dump(mode="json"))
        self.session.add(record)
        self.session.flush()
        return record

    def list_devices(self) -> list[DeviceRecord]:
        return list(self.session.scalars(select(DeviceRecord).order_by(DeviceRecord.device_id)))

    def get(self, device_id: str) -> DeviceRecord | None:
        return self.session.get(DeviceRecord, device_id)

    def update_status(self, device_id: str, status: str) -> tuple[DeviceRecord | None, bool, bool]:
        record = self.get(device_id)
        if record is None:
            return None, False, False
        previous_status = record.status
        changed = previous_status != status
        creates_alert = previous_status == "online" and status == "offline"
        if changed:
            record.status = status
            if creates_alert:
                self.session.add(AlertRecord(device_id=device_id, message=f"Device {device_id} went offline"))
            self.session.flush()
        return record, changed, creates_alert

    def list_alerts(self) -> list[AlertRecord]:
        return list(self.session.scalars(select(AlertRecord).order_by(AlertRecord.id)))

    def summary(self) -> DeviceSummary:
        rows = self.session.execute(
            select(DeviceRecord.status, func.count()).group_by(DeviceRecord.status)
        ).all()
        counts = dict(rows)
        types = self.session.scalars(select(DeviceRecord.device_type).distinct().order_by(DeviceRecord.device_type))
        return DeviceSummary(
            total_devices=sum(counts.values()),
            online_count=counts.get("online", 0),
            offline_count=counts.get("offline", 0),
            device_types=list(types),
        )