"""Specialized Strands agent for current weather requests."""

from strands.models.model import Model

from ai_agents_lab_strands.prompts.weather_prompt import WEATHER_SYSTEM_PROMPT
from ai_agents_lab_strands.services.model_factory import create_groq_model
from ai_agents_lab_strands.tools.weather_api_tool import get_current_weather
from strands import Agent


def create_weather_agent(model: Model | None = None) -> Agent:
    """Build the weather agent, optionally with an injected model."""
    return Agent(
        name="weather_agent",
        description="A specialist that retrieves and summarizes current city weather.",
        model=model if model is not None else create_groq_model(),
        system_prompt=WEATHER_SYSTEM_PROMPT,
        tools=[get_current_weather],
    )
