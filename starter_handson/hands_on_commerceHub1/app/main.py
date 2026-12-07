from fastapi import FastAPI, status

from app.models import HealthResponse, OrderCreateRequest, OrderResponse
from app.repository import OrderRepository
from app.service import OrderService

app = FastAPI(title="CommerceHub API", version="1.0.0")

repository = OrderRepository()
order_service = OrderService(repository)


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")


@app.post(
    "/orders",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_order(request: OrderCreateRequest) -> OrderResponse:
    return order_service.create_order(request)


@app.get("/orders", response_model=list[OrderResponse])
def list_orders() -> list[OrderResponse]:
    return order_service.list_orders()