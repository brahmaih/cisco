from pydantic import BaseModel


class DeviceBase(BaseModel):
    name: str
    device_type: str
    ip_address: str


class DeviceCreate(DeviceBase):
    status: str = "offline"


class DeviceUpdate(BaseModel):
    status: str


class DeviceResponse(DeviceBase):
    id: int
    status: str

    class Config:
        from_attributes = True
