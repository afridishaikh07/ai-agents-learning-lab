
"""Specialized Strands agent for order management requests."""

from strands import Agent
from strands.models.model import Model

from ai_agents_lab_strands.prompts.order_prompt import ORDER_SYSTEM_PROMPT
from ai_agents_lab_strands.services.model_factory import create_groq_model

from ai_agents_lab_strands.tools.order_api_tool import (
    get_order_tool,
    get_all_orders_tool,
    get_customer_orders_tool,
    cancel_order_tool,
    update_order_status_tool,
)


def create_order_agent(model: Model | None = None) -> Agent:
    """Build the order agent, optionally with an injected model."""

    return Agent(
        name="order_agent",
        description="A specialist that manages customer orders.",
        model=model or create_groq_model(),
        system_prompt=ORDER_SYSTEM_PROMPT,
        tools=[
            get_order_tool,
            get_all_orders_tool,
            get_customer_orders_tool,
            cancel_order_tool,
            update_order_status_tool,
        ]
    )
