
"""Expose the specialized order agent as a Strands tool."""

import logging

from strands.types.tools import ToolContext
from strands import tool

from ai_agents_lab_strands.agents.order_agent import create_order_agent

logger = logging.getLogger(__name__)


@tool(
    name="order_agent_tool",
    description=(
        "Delegate customer order-related requests to the specialized "
        "Order Agent. Use for checking order details, retrieving "
        "customer orders, cancellations, and order status updates."
    ),
    context=True,
)
def order_agent_tool(
    request: str,
    tool_context: ToolContext,
) -> str:
    """Ask the Order Agent to handle a customer order request."""

    normalized_request = request.strip()

    if not normalized_request:
        return "An order-related request is required."

    order_agent = None

    try:
        order_agent = create_order_agent()

        tool_context.invocation_state["order_agent_used"] = True

        result = order_agent(normalized_request)

        response = str(result).strip()

        if not response:
            return "The Order Agent returned an empty response."

        return response

    except Exception:
        logger.exception("Order Agent invocation failed")
        return "Order information is unavailable right now."

    finally:
        if order_agent is not None:
            order_agent.cleanup()
