from fastapi import FastAPI

from app.routes.devices import router

app = FastAPI(
    title="NetPulse",
    description="A modular in-memory network device monitoring API",
    version="1.0.0",
)
app.include_router(router)
