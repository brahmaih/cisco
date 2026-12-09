from app.models import OrderItem, OrderResponse


class OrderRepository:
    def __init__(self) -> None:
        self._orders: list[OrderResponse] = []

    def save(
        self,
        customer_name: str,
        items: list[OrderItem],
        total: float,
    ) -> OrderResponse:
        order = OrderResponse(
            order_id=len(self._orders) + 1,
            customer_name=customer_name,
            items=items,
            total=total,
        )
        self._orders.append(order)
        return order

    def list_all(self) -> list[OrderResponse]:
        return list(self._orders)