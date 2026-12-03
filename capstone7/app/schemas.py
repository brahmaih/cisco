from ipaddress import ip_address
from typing import Literal
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


DeviceStatus = Literal["online", "offline"]
DeviceType = Literal["router", "switch", "server"]


class DeviceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    device_type: DeviceType
    ip_address: str
    status: DeviceStatus = "offline"

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Name must not be blank")
        return value

    @field_validator("ip_address")
    @classmethod
    def validate_ip_address(cls, value: str) -> str:
        return str(ip_address(value))


class StatusUpdate(BaseModel):
    status: DeviceStatus


class DeviceRead(DeviceCreate):
    model_config = ConfigDict(from_attributes=True)

    device_id: str


class DeviceTotals(BaseModel):
    total: int
    online: int
    offline: int


class DeviceTypeCount(BaseModel):
    device_type: str
    total: int
    online: int
    offline: int


class DeviceStatusCount(BaseModel):
    status: str
    count: int


class AlertCountPerDevice(BaseModel):
    device_id: str
    name: str
    alert_count: int


class LatestAlert(BaseModel):
    alert_id: str
    device_id: str
    device_name: str
    title: str
    severity: str
    created_at: datetime


class DeviceAnalytics(BaseModel):
    device_totals: DeviceTotals
    devices_by_type: list[DeviceTypeCount]
    devices_by_status: list[DeviceStatusCount]
    total_alerts: int
    alert_counts_per_device: list[AlertCountPerDevice]
    repeated_alert_devices: list[AlertCountPerDevice]
    latest_alerts: list[LatestAlert]
