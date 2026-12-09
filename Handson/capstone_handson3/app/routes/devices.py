from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.models import (
    AlertResponse,
    DeviceCreate,
    DeviceResponse,
    DeviceSummaryResponse,
    StatusUpdate,
)
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe

router = APIRouter()


def get_device_service(
    session: Session = Depends(get_session, scope="function"),
) -> DeviceService:
    repository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


@router.post("/devices", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED,
            responses={409: {"description": "Device ID already exists"}})
def register_device(
    device: DeviceCreate,
    service: DeviceService = Depends(get_device_service),
) -> dict:
    return service.register(device.model_dump())


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices(service: DeviceService = Depends(get_device_service)) -> list[dict]:
    return service.list()


@router.get("/devices/summary", response_model=DeviceSummaryResponse)
def get_device_summary(service: DeviceService = Depends(get_device_service)) -> dict:
    return service.get_device_summary()


@router.get("/devices/{device_id}/probe")
async def probe_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service),
) -> dict:
    service.get(device_id)
    return await simulate_device_probe(device_id)


@router.get("/devices/{device_id}", response_model=DeviceResponse,
            responses={404: {"description": "Device not found"}})
def get_device(
    device_id: str,
    service: DeviceService = Depends(get_device_service),
) -> dict:
    return service.get(device_id)


@router.patch("/devices/{device_id}/status", response_model=DeviceResponse,
             responses={404: {"description": "Device not found"}})
def update_status(
    device_id: str,
    update: StatusUpdate,
    service: DeviceService = Depends(get_device_service),
) -> dict:
    return service.update_status(device_id, update.status)


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts(service: DeviceService = Depends(get_device_service)) -> list[dict]:
    return service.list_alerts()


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}
