from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.routes.devices import router
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
)

app = FastAPI(
    title="NetPulse",
    description="A modular in-memory network device monitoring API",
    version="1.0.0",
)
app.include_router(router)


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(request, exc: DeviceAlreadyExistsError):
    return JSONResponse(status_code=409, content={"detail": f"Device {exc} already exists"})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(request, exc: DeviceNotFoundError):
    return JSONResponse(status_code=404, content={"detail": f"Device {exc} not found"})
