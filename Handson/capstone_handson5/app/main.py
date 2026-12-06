from fastapi import Depends, FastAPI, HTTPException, Query, Response
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Device
from app.schemas import DeviceCreate, DeviceResponse, DeviceUpdate

Base.metadata.create_all(bind=engine)

app = FastAPI(title="NetPulse API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    response: Response,
    status: str | None = None,
    device_type: str | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    stmt = select(Device)
    if status:
        stmt = stmt.where(Device.status == status)
    if device_type:
        stmt = stmt.where(Device.device_type == device_type)
    if search:
        pattern = f"%{search}%"
        stmt = stmt.where(or_(Device.name.ilike(pattern), Device.ip_address.ilike(pattern)))

    stmt = stmt.order_by(Device.id)
    if offset:
        stmt = stmt.offset(offset)
        stmt = stmt.limit(limit if limit is not None else 100)
    elif limit is not None:
        stmt = stmt.limit(limit)

    devices = db.scalars(stmt).all()
    response.headers["X-Request-ID"] = "netpulse-dashboard"
    return devices


@app.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    existing = db.scalar(select(Device).where(or_(Device.name == payload.name, Device.ip_address == payload.ip_address)))
    if existing:
        raise HTTPException(status_code=409, detail="Device name or IP address already exists")
    device = Device(**payload.model_dump())
    db.add(device)
    db.commit()
    db.refresh(device)
    return device


@app.patch("/devices/{device_id}", response_model=DeviceResponse)
def update_device_status(device_id: int, payload: DeviceUpdate, db: Session = Depends(get_db)):
    device = db.get(Device, device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    device.status = payload.status
    db.commit()
    db.refresh(device)
    return device
