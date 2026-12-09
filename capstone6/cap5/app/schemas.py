from ipaddress import ip_address
from typing import Literal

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
