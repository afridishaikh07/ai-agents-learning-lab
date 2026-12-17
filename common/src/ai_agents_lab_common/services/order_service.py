
import json
import logging
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Locate orders.json relative to this file.
DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "orders.json"
)


def load_orders() -> list[dict[str, Any]]:
    """Load orders from the JSON file."""

    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)

        orders = data.get("orders")

        if not isinstance(orders, list):
            raise ValueError("Invalid orders.json structure")

        return orders

    except FileNotFoundError:
        logger.exception("Orders file not found: %s", DATA_FILE)
        raise
    except json.JSONDecodeError:
        logger.exception("Invalid JSON in orders file")
        raise


def save_orders(orders: list[dict[str, Any]]) -> None:
    """Save updated orders to the JSON file."""

    data = {"orders": orders}

    # Write to a temporary file before replacing the original.
    temp_file = DATA_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)

    temp_file.replace(DATA_FILE)


def get_all_orders() -> list[dict[str, Any]]:
    """Return all available orders."""

    return load_orders()


def get_order(order_id: str) -> dict[str, Any] | None:
    """Find an order using its order ID."""

    orders = load_orders()

    for order in orders:
        if order.get("order_id") == order_id:
            return order

    return None


def get_customer_orders(
    customer_id: str,
) -> list[dict[str, Any]]:
    """Find all orders belonging to a customer."""

    orders = load_orders()

    return [
        order
        for order in orders
        if order.get("customer_id") == customer_id
    ]


def cancel_order(order_id: str) -> dict[str, Any]:
    """Cancel an order if it is eligible for cancellation."""

    orders = load_orders()

    for order in orders:
        if order.get("order_id") == order_id:

            if order.get("status") in ("shipped", "delivered"):
                return {
                    "success": False,
                    "message": (
                        f"Cannot cancel order {order_id}. "
                        "It has already been shipped or delivered."
                    ),
                }

            if order.get("status") == "cancelled":
                return {
                    "success": False,
                    "message": "Order is already cancelled.",
                }

            order["status"] = "cancelled"

            save_orders(orders)

            return {
                "success": True,
                "message": f"Order {order_id} cancelled successfully.",
                "order": order,
            }

    return {
        "success": False,
        "message": f"Order {order_id} not found.",
    }


def update_order_status(
    order_id: str,
    new_status: str,
) -> dict[str, Any]:
    """Update an order's status."""

    allowed_statuses = {
        "pending",
        "processing",
        "shipped",
        "delivered",
        "cancelled",
    }

    if new_status not in allowed_statuses:
        return {
            "success": False,
            "message": f"Invalid status: {new_status}",
        }

    orders = load_orders()

    for order in orders:
        if order.get("order_id") == order_id:

            if order.get("status") in ("cancelled", "delivered"):
                return {
                    "success": False,
                    "message": (
                        f"Cannot update an order with "
                        f"status '{order['status']}'."
                    ),
                }

            order["status"] = new_status

            save_orders(orders)

            return {
                "success": True,
                "message": f"Order {order_id} updated to {new_status}.",
                "order": order,
            }

    return {
        "success": False,
        "message": f"Order {order_id} not found.",
    }
