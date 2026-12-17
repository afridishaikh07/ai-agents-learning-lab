"""Supervisor Strands agent that can delegate weather requests."""

from strands.models.model import Model

from ai_agents_lab_strands.prompts.supervisor_prompt import SUPERVISOR_SYSTEM_PROMPT
from ai_agents_lab_strands.services.model_factory import create_groq_model
from ai_agents_lab_strands.tools.weather_agent_tool import weather_agent_tool
from ai_agents_lab_strands.tools.order_agent_tool import order_agent_tool
from strands import Agent


def create_supervisor_agent(model: Model | None = None) -> Agent:
    """Build the supervisor with the Weather Agent registered as a tool."""
    return Agent(
        name="supervisor_agent",
        description=(
            "Answers general questions, delegates current city weather and orders"
            "requests to a specialist Weather Agent."
        ),
        model=model if model is not None else create_groq_model(),
        system_prompt=SUPERVISOR_SYSTEM_PROMPT,
        tools=[weather_agent_tool,order_agent_tool ],
    )
