from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.db.database import Base, engine
from app.db import models as _models  # noqa: F401
from app.dashboard import dashboard_page
from app.routes.devices import router
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
)

app = FastAPI(
    title="NetPulse",
    description="A persistent SQLite network device monitoring API",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)
app.include_router(router)


@app.get("/", include_in_schema=False)
def dashboard():
    return dashboard_page()


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request, exc: DeviceAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": f"Device {exc} already exists"})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request, exc: DeviceNotFoundError):
    return JSONResponse(status_code=404, content={"detail": f"Device {exc} not found"})
