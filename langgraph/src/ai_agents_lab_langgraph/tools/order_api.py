"""LangChain tools for JSON-backed order management."""

import json

from langchain_core.tools import tool

from ai_agents_lab_common.services.order_service import (
    cancel_order,
    get_all_orders,
    get_customer_orders,
    get_order,
    update_order_status,
)


def _serialize(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, default=str)


@tool
def get_order_tool(order_id: str) -> str:
    """Retrieve a customer order using its order ID."""
    order = get_order(order_id.strip())
    if not order:
        return _serialize({"success": False, "message": f"Order {order_id} was not found."})
    return _serialize(order)


@tool
def get_all_orders_tool() -> str:
    """Retrieve all available customer orders."""
    return _serialize(get_all_orders())


@tool
def get_customer_orders_tool(customer_id: str) -> str:
    """Retrieve all orders belonging to a customer ID."""
    return _serialize(get_customer_orders(customer_id.strip()))


@tool
def cancel_order_tool(order_id: str) -> str:
    """Cancel an eligible order using its order ID. Only use after explicit confirmation."""
    return _serialize(cancel_order(order_id.strip()))


@tool
def update_order_status_tool(order_id: str, new_status: str) -> str:
    """Update an order status using a status accepted by the order service."""
    return _serialize(update_order_status(order_id.strip(), new_status.strip().lower()))


ORDER_TOOLS = [
    get_order_tool,
    get_all_orders_tool,
    get_customer_orders_tool,
    cancel_order_tool,
    update_order_status_tool,
]
