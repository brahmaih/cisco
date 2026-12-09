from pydantic import BaseModel, Field


class OrderItem(BaseModel):
    name: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class OrderRequest(BaseModel):
    customer_name: str
    items: list[OrderItem] = Field(min_length=1)


class OrderRecord(BaseModel):
    customer_name: str
    items: list[OrderItem]
    total: float


class OrderResponse(OrderRecord):
    order_id: int