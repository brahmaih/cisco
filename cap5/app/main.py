import logging
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Device
from app.schemas import DeviceCreate, DeviceRead, DeviceStatus, DeviceType, StatusUpdate


logger = logging.getLogger("uvicorn.error")
DEFAULT_PAGE_SIZE = 20


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", lifespan=lifespan)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid4())
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("request_id=%s %s %s failed", request_id, request.method, request.url.path)
        raise
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_id=%s %s %s status=%s",
        request_id, request.method, request.url.path, response.status_code,
    )
    return response


@app.get("/devices", response_model=list[DeviceRead])
def list_devices(
    status: DeviceStatus | None = None,
    device_type: DeviceType | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    query = select(Device)
    if status is not None:
        query = query.where(Device.status == status)
    if device_type is not None:
        query = query.where(Device.device_type == device_type)
    if search:
        query = query.where(Device.name.icontains(search, autoescape=True))
    query = query.order_by(Device.device_id)
    if offset is not None:
        query = query.offset(offset)
    if limit is not None or offset is not None:
        query = query.limit(limit if limit is not None else DEFAULT_PAGE_SIZE)
    return db.scalars(query).all()


@app.post("/devices", response_model=DeviceRead, status_code=201)
def create_device(device: DeviceCreate, db: Session = Depends(get_db)):
    record = Device(**device.model_dump())
    db.add(record)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Device name or IP address already exists") from exc
    db.refresh(record)
    return record


@app.get("/devices/{device_id}", response_model=DeviceRead)
def get_device(device_id: str, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@app.patch("/devices/{device_id}/status", response_model=DeviceRead)
def update_device_status(device_id: str, update: StatusUpdate, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    device.status = update.status
    db.commit()
    db.refresh(device)
    return device


@app.delete("/devices/{device_id}", status_code=204)
def delete_device(device_id: str, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if device is None:
        raise HTTPException(status_code=404, detail="Device not found")
    db.delete(device)
    db.commit()
    return Response(status_code=204)
