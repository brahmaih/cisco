import re
import time
from uuid import uuid4

import structlog
from fastapi import Depends, FastAPI, Header, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.database import Base, engine, get_session
from app.logging_config import configure_logging
from app.models import AlertRecord, DeviceRecord
from app.repository import SQLiteDeviceRepository
from app.schemas import AlertView, DeviceCreate, DeviceSummary, DeviceView, ProbeResult, StatusUpdate
from app.service import DeviceAlreadyExists, DeviceNotFound, DeviceService

configure_logging()
Base.metadata.create_all(bind=engine)

def document_request_id(x_request_id: str | None = Header(default=None, alias="X-Request-ID")):
    return x_request_id


app = FastAPI(
    title="NetPulse API",
    version="1.0.0",
    dependencies=[Depends(document_request_id)],
)
logger = structlog.get_logger("netpulse.api")
_safe_request_id = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")


def get_service(session: Session = Depends(get_session)) -> DeviceService:
    return DeviceService(SQLiteDeviceRepository(session))


@app.middleware("http")
async def request_tracing(request: Request, call_next):
    supplied_id = request.headers.get("X-Request-ID", "")
    request_id = supplied_id if _safe_request_id.fullmatch(supplied_id) else str(uuid4())
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(request_id=request_id)
    started = time.perf_counter()
    status_code = 500
    try:
        response = await call_next(request)
        status_code = response.status_code
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as exc:
        logger.error("request_failed", method=request.method, path=request.url.path, error_type=type(exc).__name__)
        raise
    finally:
        logger.info(
            "request_completed",
            method=request.method,
            path=request.url.path,
            status_code=status_code,
            duration_ms=round((time.perf_counter() - started) * 1000, 2),
        )
        structlog.contextvars.clear_contextvars()


@app.exception_handler(DeviceAlreadyExists)
async def device_exists_handler(request: Request, exc: DeviceAlreadyExists):
    logger.warning("device_conflict", device_id=str(exc))
    return JSONResponse(status_code=409, content={"detail": "Device already exists"})


@app.exception_handler(DeviceNotFound)
async def device_not_found_handler(request: Request, exc: DeviceNotFound):
    logger.warning("device_not_found", device_id=str(exc))
    return JSONResponse(status_code=404, content={"detail": "Device not found"})


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/devices", response_model=DeviceView, status_code=201)
def create_device(device: DeviceCreate, service: DeviceService = Depends(get_service)):
    return service.create_device(device)


@app.get("/devices", response_model=list[DeviceView])
def list_devices(service: DeviceService = Depends(get_service)):
    return service.list_devices()


@app.get("/devices/summary", response_model=DeviceSummary)
def device_summary(service: DeviceService = Depends(get_service)):
    return service.summary()


@app.get("/devices/{device_id}", response_model=DeviceView)
def get_device(device_id: str, service: DeviceService = Depends(get_service)):
    return service.get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=DeviceView)
def update_device_status(device_id: str, update: StatusUpdate, service: DeviceService = Depends(get_service)):
    return service.update_status(device_id, update.status.value)


@app.get("/devices/{device_id}/probe", response_model=ProbeResult)
async def probe_device(device_id: str, service: DeviceService = Depends(get_service)):
    return await service.probe(device_id)


@app.get("/alerts", response_model=list[AlertView])
def list_alerts(service: DeviceService = Depends(get_service)):
    return service.list_alerts()