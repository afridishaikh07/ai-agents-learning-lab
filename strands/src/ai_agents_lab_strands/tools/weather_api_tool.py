"""Open-Meteo-backed current weather tool."""

from ai_agents_lab_common.services.weather_client import lookup_current_weather

from strands import tool


@tool(
    name="get_current_weather",
    description=(
        "Look up current observed weather for a named city using Open-Meteo. "
        "Use this for current weather conditions, not forecasts or general "
        "climate questions. The city name is required."
    ),
)
def get_current_weather(city: str) -> str:
    """Fetch current weather for a city and return a JSON result.

    Args:
        city: City name to resolve with Open-Meteo geocoding.

    Returns:
        A JSON string containing status and current weather fields, or an
        unavailable status and a user-safe explanation.
    """
    result = lookup_current_weather(city)
    return result.model_dump_json(exclude_none=True)
