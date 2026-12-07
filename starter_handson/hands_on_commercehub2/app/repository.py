from typing import Protocol

from app.models import OrderRecord, OrderResponse


class OrderRepository(Protocol):
    def save(self, order: OrderRecord) -> OrderResponse: ...

    def list_all(self) -> list[OrderResponse]: ...


class InMemoryOrderRepository:
    def __init__(self) -> None:
        self._orders: list[OrderResponse] = []
        self._next_order_id = 1

    def save(self, order: OrderRecord) -> OrderResponse:
        saved_order = OrderResponse(
            order_id=self._next_order_id,
            customer_name=order.customer_name,
            items=order.items,
            total=order.total,
        )
        self._orders.append(saved_order)
        self._next_order_id += 1
        return saved_order

    def list_all(self) -> list[OrderResponse]:
        return list(self._orders)