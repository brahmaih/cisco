from fastapi import APIRouter, HTTPException, status

from app.models import AlertResponse, DeviceCreate, DeviceResponse, StatusUpdate
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()
repository = InMemoryDeviceRepository()
service = DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED,
            responses={409: {"description": "Device ID already exists"}})
def register_device(device: DeviceCreate) -> dict:
    try:
        return service.register(device.model_dump())
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=f"Device {exc} already exists") from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices() -> list[dict]:
    return service.list()


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device not found"}})
def get_device(device_id: str) -> dict:
    try:
        return service.get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device {exc} not found") from exc


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
             responses={404: {"description": "Device not found"}})
def update_status(device_id: str, update: StatusUpdate) -> dict:
    try:
        return service.update_status(device_id, update.status)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device {exc} not found") from exc


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts() -> list[dict]:
    return service.list_alerts()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}
