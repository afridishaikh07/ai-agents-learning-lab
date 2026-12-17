"""Model-facing tool schema used to route order requests in the graph."""

from langchain_core.tools import tool


@tool(
    "delegate_order",
    description=(
        "Delegate a customer-order request to the Order specialist. Use for "
        "retrieving orders, customer orders, order details, cancellations, "
        "or order status updates."
    ),
)
def delegate_order(request: str) -> str:
    """Request order assistance from the specialist.

    Args:
        request: The customer's order-related request.

    Returns:
        A marker consumed by the graph's Order Agent node.
    """
    return f"Order specialist requested for: {request}"
