from app.models import OrderCreateRequest, OrderResponse
from app.repository import OrderRepository


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, request: OrderCreateRequest) -> OrderResponse:
        total = round(
            sum(item.quantity * item.unit_price for item in request.items),
            2,
        )
        return self._repository.save(
            customer_name=request.customer_name,
            items=request.items,
            total=total,
        )

    def list_orders(self) -> list[OrderResponse]:
        return self._repository.list_all()