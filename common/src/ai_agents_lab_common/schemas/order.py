
"""Structured order types used by the order management service."""

from typing import Literal

from pydantic import BaseModel, Field


OrderStatus = Literal[
    "pending",
    "processing",
    "shipped",
    "delivered",
    "cancelled",
]

PaymentStatus = Literal[
    "pending",
    "paid",
    "refunded",
]


class OrderProduct(BaseModel):
    """Product included in an order."""

    product_id: str
    name: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class Order(BaseModel):
    """Customer order information."""

    order_id: str
    customer_id: str
    customer_name: str
    email: str
    products: list[OrderProduct]
    total_amount: float = Field(ge=0)
    currency: str = "INR"
    status: OrderStatus
    payment_status: PaymentStatus
    shipping_address: str
    created_at: str
    estimated_delivery: str | None = None


class OrderOperationResult(BaseModel):
    """Structured result returned by order operations."""

    success: bool
    message: str
    order: Order | None = None
    orders: list[Order] = Field(default_factory=list)
