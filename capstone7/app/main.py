import logging
from contextlib import asynccontextmanager
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response
from sqlalchemy import func, select, text
from sqlalchemy import and_, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import Base, engine, get_db
from app.models import Alert, Device
from app.schemas import (
    DeviceAnalytics,
    DeviceCreate,
    DeviceRead,
    DeviceStatus,
    DeviceType,
    StatusUpdate,
)


logger = logging.getLogger("uvicorn.error")
DEFAULT_PAGE_SIZE = 20


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="NetPulse", lifespan=lifespan)


def explain_query_plan(db: Session, statement) -> list[str]:
    result = db.execute(text("EXPLAIN QUERY PLAN " + str(statement.compile(
        dialect=db.get_bind().dialect,
        compile_kwargs={"literal_binds": True},
    ))))
    return [row[-1] for row in result]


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


@app.get("/analytics/devices", response_model=DeviceAnalytics)
def device_analytics(db: Session = Depends(get_db)):
    total = db.scalar(select(func.count()).select_from(Device)) or 0
    online = db.scalar(
        select(func.count()).select_from(Device).where(
            or_(Device.status == "online", and_(Device.status != "offline", Device.status == "online"))
        )
    ) or 0
    offline = db.scalar(
        select(func.count()).select_from(Device).where(Device.status == "offline")
    ) or 0

    type_rows = db.execute(
        select(
            Device.device_type,
            func.count(Device.device_id).label("total"),
            func.sum(text("CASE WHEN devices.status = 'online' THEN 1 ELSE 0 END")).label("online"),
            func.sum(text("CASE WHEN devices.status = 'offline' THEN 1 ELSE 0 END")).label("offline"),
        )
        .group_by(Device.device_type)
        .order_by(Device.device_type)
    ).all()
    devices_by_type = [
        {"device_type": row.device_type, "total": row.total,
         "online": row.online or 0, "offline": row.offline or 0}
        for row in type_rows
    ]

    status_rows = db.execute(
        select(Device.status, func.count(Device.device_id).label("count"))
        .where(or_(Device.status == "online", Device.status == "offline"))
        .group_by(Device.status)
        .order_by(Device.status)
    ).all()
    devices_by_status = [{"status": row.status, "count": row.count} for row in status_rows]

    total_alerts = db.scalar(select(func.count()).select_from(Alert)) or 0

    alert_counts_statement = (
        select(
            Device.device_id,
            Device.name,
            func.count(Alert.alert_id).label("alert_count"),
        )
        .select_from(Device)
        .outerjoin(Alert, Device.device_id == Alert.device_id)
        .group_by(Device.device_id, Device.name)
        .order_by(Device.name)
    )
    alert_counts_rows = db.execute(alert_counts_statement).all()
    alert_counts_per_device = [
        {"device_id": row.device_id, "name": row.name, "alert_count": row.alert_count}
        for row in alert_counts_rows
    ]

    repeated_statement = (
        select(
            Device.device_id,
            Device.name,
            func.count(Alert.alert_id).label("alert_count"),
        )
        .join(Alert, Device.device_id == Alert.device_id)
        .group_by(Device.device_id, Device.name)
        .having(func.count(Alert.alert_id) > 1)
        .order_by(func.count(Alert.alert_id).desc(), Device.name)
    )
    repeated_rows = db.execute(repeated_statement).all()
    repeated_alert_devices = [
        {"device_id": row.device_id, "name": row.name, "alert_count": row.alert_count}
        for row in repeated_rows
    ]

    latest_times = (
        select(
            Alert.device_id.label("device_id"),
            func.max(Alert.created_at).label("latest_created_at"),
        )
        .group_by(Alert.device_id)
        .subquery()
    )
    latest_statement = (
        select(
            Alert.alert_id,
            Alert.device_id,
            Device.name.label("device_name"),
            Alert.title,
            Alert.severity,
            Alert.created_at,
        )
        .join(Device, Device.device_id == Alert.device_id)
        .join(
            latest_times,
            and_(
                Alert.device_id == latest_times.c.device_id,
                Alert.created_at == latest_times.c.latest_created_at,
            ),
        )
        .order_by(Alert.created_at.desc(), Device.name)
    )
    latest_rows = db.execute(latest_statement).all()
    latest_alerts = [
        {
            "alert_id": row.alert_id,
            "device_id": row.device_id,
            "device_name": row.device_name,
            "title": row.title,
            "severity": row.severity,
            "created_at": row.created_at,
        }
        for row in latest_rows
    ]

    explain_query_plan(db, alert_counts_statement)
    explain_query_plan(db, repeated_statement)
    explain_query_plan(db, latest_statement)

    return {
        "device_totals": {"total": total, "online": online, "offline": offline},
        "devices_by_type": devices_by_type,
        "devices_by_status": devices_by_status,
        "total_alerts": total_alerts,
        "alert_counts_per_device": alert_counts_per_device,
        "repeated_alert_devices": repeated_alert_devices,
        "latest_alerts": latest_alerts,
    }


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
