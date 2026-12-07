from app.models import OrderItem, OrderRecord, OrderRequest, OrderResponse
from app.repository import OrderRepository


class OrderService:
    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def calculate_total(self, items: list[OrderItem]) -> float:
        return round(sum(item.quantity * item.unit_price for item in items), 2)

    def create_order(self, request: OrderRequest) -> OrderResponse:
        order = OrderRecord(
            customer_name=request.customer_name,
            items=request.items,
            total=self.calculate_total(request.items),
        )
        return self._repository.save(order)

    def list_orders(self) -> list[OrderResponse]:
        return self._repository.list_all()