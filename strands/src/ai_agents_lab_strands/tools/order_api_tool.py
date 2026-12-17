
"""JSON-backed order management tools."""

import json
import logging

from strands import tool

from ai_agents_lab_common.services.order_service import (
    get_order,
    get_all_orders,
    get_customer_orders,
    cancel_order,
    update_order_status,
)

logger = logging.getLogger(__name__)


def serialize_result(result) -> str:
    """Serialize Pydantic models or dictionaries as JSON."""

    if hasattr(result, "model_dump"):
        result = result.model_dump(mode="json")

    elif isinstance(result, list):
        result = [
            item.model_dump(mode="json")
            if hasattr(item, "model_dump")
            else item
            for item in result
        ]

    return json.dumps(result, ensure_ascii=False, default=str)


@tool(
    name="get_order",
    description=(
        "Retrieve a customer order using its order ID. "
        "Returns products, amount, payment status, order status, "
        "and estimated delivery."
    ),
)
def get_order_tool(order_id: str) -> str:
    """Retrieve an order by its ID."""

    order = get_order(order_id.strip())

    if not order:
        return json.dumps({
            "success": False,
            "message": f"Order {order_id} was not found.",
        })

    return serialize_result(order)


@tool(
    name="get_all_orders",
    description="Retrieve all available customer orders.",
)
def get_all_orders_tool() -> str:
    """Retrieve all orders."""

    return serialize_result(get_all_orders())


@tool(
    name="get_customer_orders",
    description="Retrieve all orders belonging to a customer ID.",
)
def get_customer_orders_tool(customer_id: str) -> str:
    """Retrieve customer orders."""

    return serialize_result(get_customer_orders(customer_id.strip()))


@tool(
    name="cancel_order",
    description=(
        "Cancel an eligible order using its order ID. "
        "Only call after explicit user confirmation."
    ),
)
def cancel_order_tool(order_id: str) -> str:
    """Cancel an order."""

    result = cancel_order(order_id.strip())

    return serialize_result(result)


@tool(
    name="update_order_status",
    description=(
        "Update an order status when explicitly requested. "
        "The order service validates the requested status."
    ),
)
def update_order_status_tool(order_id: str, new_status: str) -> str:
    """Update an order's status."""

    result = update_order_status(
        order_id.strip(),
        new_status.strip().lower(),
    )

    return serialize_result(result)
