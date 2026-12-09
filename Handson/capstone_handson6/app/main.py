from __future__ import annotations

import json
import logging
import os
import sqlite3
import uuid
from contextlib import asynccontextmanager
from enum import Enum
from ipaddress import ip_address
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, IPvAnyAddress, field_validator


DATABASE_PATH = Path(os.environ.get("NETPULSE_DB_PATH", "netpulse.db"))
logger = logging.getLogger("netpulse")


class DeviceType(str, Enum):
    router = "router"
    switch = "switch"
    server = "server"

    @classmethod
    def _missing_(cls, value: object):
        if isinstance(value, str):
            return next((item for item in cls if item.value.casefold() == value.casefold()), None)
        return None


class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"


class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=2, max_length=24)
    name: str = Field(min_length=2, max_length=80)
    device_type: DeviceType
    ip_address: IPvAnyAddress
    status: DeviceStatus = DeviceStatus.online

    @field_validator("device_id")
    @classmethod
    def clean_device_id(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Device ID must contain at least 2 characters")
        return value

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Device name must contain at least 2 characters")
        return value


class Device(DeviceCreate):
    model_config = ConfigDict(from_attributes=True)


SEED_DEVICES = [
    ("RTR-101", "Northstar Core Router", "router", "10.20.0.1", "online"),
    ("RTR-102", "Chennai Edge Router", "router", "192.168.80.1", "online"),
    ("SWH-101", "Austin Distribution Switch", "switch", "10.20.4.12", "online"),
    ("SRV-101", "Frankfurt Web Server", "server", "10.20.8.21", "online"),
    ("SWH-102", "Osaka Access Switch", "switch", "10.20.4.28", "offline"),
    ("SRV-102", "London Database Server", "server", "10.20.8.34", "online"),
    ("RTR-103", "Singapore Branch Router", "router", "10.30.0.1", "online"),
    ("SWH-103", "Toronto Access Switch", "switch", "10.30.4.16", "offline"),
    ("SRV-103", "Sydney App Server", "server", "10.30.8.19", "online"),
    ("RTR-104", "Mumbai Edge Router", "router", "10.40.0.1", "online"),
    ("SWH-104", "Denver Core Switch", "switch", "10.40.4.2", "online"),
    ("SRV-104", "Tokyo Backup Server", "server", "10.40.8.30", "offline"),
    ("RTR-105", "Paris Branch Router", "router", "10.50.0.1", "online"),
    ("SWH-105", "Seattle Access Switch", "switch", "10.50.4.11", "offline"),
    ("SRV-105", "Berlin File Server", "server", "10.50.8.20", "online"),
    ("SWH-106", "Chennai Floor Switch", "switch", "192.168.80.2", "online"),
]


def connect() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with connect() as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                device_id TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                device_type TEXT NOT NULL,
                ip_address TEXT NOT NULL UNIQUE,
                status TEXT NOT NULL
            )"""
        )
        count = connection.execute("SELECT COUNT(*) FROM devices").fetchone()[0]
        if count == 0:
            connection.executemany(
                "INSERT INTO devices (device_id, name, device_type, ip_address, status) VALUES (?, ?, ?, ?, ?)",
                SEED_DEVICES,
            )


def serialize(row: sqlite3.Row) -> Device:
    return Device(
        device_id=row["device_id"],
        name=row["name"],
        device_type=row["device_type"],
        ip_address=row["ip_address"],
        status=row["status"],
    )


@asynccontextmanager
async def lifespan(_: FastAPI):
    initialize_database()
    yield


app = FastAPI(title="NetPulse Device API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_tracking(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or uuid.uuid4().hex
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info(json.dumps({"request_id": request_id, "method": request.method, "path": request.url.path, "status": response.status_code}))
    return response


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/devices", response_model=list[Device])
def list_devices(
    search: str | None = None,
    status: DeviceStatus | None = None,
    device_type: DeviceType | None = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Device]:
    clauses: list[str] = []
    values: list[str | int] = []
    if search and search.strip():
        needle = f"%{search.strip()}%"
        clauses.append("(name LIKE ? COLLATE NOCASE OR ip_address LIKE ? OR device_id LIKE ? COLLATE NOCASE)")
        values.extend((needle, needle, needle))
    if status:
        clauses.append("status = ?")
        values.append(status.value)
    if device_type:
        clauses.append("device_type = ? COLLATE NOCASE")
        values.append(device_type.value)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with connect() as connection:
        rows = connection.execute(
            f"SELECT * FROM devices {where} ORDER BY id ASC LIMIT ? OFFSET ?",
            (*values, limit, offset),
        ).fetchall()
    return [serialize(row) for row in rows]


@app.post("/devices", response_model=Device, status_code=201)
def create_device(payload: DeviceCreate) -> Device:
    normalized_ip = str(ip_address(str(payload.ip_address)))
    try:
        with connect() as connection:
            cursor = connection.execute(
                "INSERT INTO devices (device_id, name, device_type, ip_address, status) VALUES (?, ?, ?, ?, ?)",
                (payload.device_id, payload.name, payload.device_type.value, normalized_ip, payload.status.value),
            )
            row = connection.execute("SELECT * FROM devices WHERE id = ?", (cursor.lastrowid,)).fetchone()
    except sqlite3.IntegrityError as error:
        message = str(error)
        detail = "This device ID is already registered" if "device_id" in message else "A device with this IP address is already registered"
        raise HTTPException(status_code=409, detail=detail) from error
    return serialize(row)