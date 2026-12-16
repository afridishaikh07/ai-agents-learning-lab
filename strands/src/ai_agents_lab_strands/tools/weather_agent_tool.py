"""Expose the specialized weather agent as a Strands tool."""

import logging

from strands.types.tools import ToolContext

from ai_agents_lab_strands.agents.weather_agent import create_weather_agent
from strands import tool

logger = logging.getLogger(__name__)


@tool(
    name="weather_agent_tool",
    description=(
        "Delegate a request for current weather conditions in a specific city "
        "to the specialized Weather Agent. Use this for weather-related "
        "questions when the user has provided a city. The tool returns the "
        "Weather Agent's grounded summary or an explicit unavailable message."
    ),
    context=True,
)
def weather_agent_tool(city: str, tool_context: ToolContext) -> str:
    """Ask the Weather Agent for current conditions in a city.

    Args:
        city: City name for which current weather is requested.

    Returns:
        The Weather Agent's response, or a clear unavailable message if the
        city is missing or the Weather Agent fails.
    """
    normalized_city = city.strip()
    if not normalized_city:
        return "Weather information is unavailable because a city name is required."

    try:
        weather_agent = create_weather_agent()
        tool_context.invocation_state["weather_agent_used"] = True
        result = weather_agent(f"Report the current weather in {normalized_city}.")
    except Exception:
        logger.exception("Weather Agent invocation failed for city %r", normalized_city)
        return "Current weather information is unavailable right now."

    response = str(result).strip()
    if not response:
        logger.error("Weather Agent returned an empty response for city %r", normalized_city)
        return "Current weather information is unavailable right now."

    return response
