from fastapi import APIRouter, status

from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummaryResponse,
    StatusUpdate,
)
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

router = APIRouter()
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED,
            responses={409: {"description": "Device ID already exists"}})
def register_device(device: DeviceCreate) -> dict:
    return service.register(device.model_dump())


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices() -> list[dict]:
    return service.list()


@router.get("/devices/summary", response_model=DeviceSummaryResponse)
def get_device_summary() -> dict:
    return service.get_device_summary()


@router.get("/devices/{device_id}/probe")
async def probe_device(device_id: str) -> dict:
    service.get(device_id)
    return await simulate_device_probe(device_id)


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device not found"}})
def get_device(device_id: str) -> dict:
    return service.get(device_id)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
             responses={404: {"description": "Device not found"}})
def update_status(device_id: str, update: StatusUpdate) -> dict:
    return service.update_status(device_id, update.status)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts() -> list[dict]:
    return service.list_alerts()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}
