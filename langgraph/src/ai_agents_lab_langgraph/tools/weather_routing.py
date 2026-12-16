"""Model-facing tool schema used to route weather requests in the graph."""

from langchain_core.tools import tool


@tool(
    "delegate_weather",
    description=(
        "Delegate a current-weather request to the Weather specialist. Use "
        "when the user asks for weather and a city is available. Include the "
        "country or region when known."
    ),
)
def delegate_weather(city: str, country: str | None = None) -> str:
    """Request current weather for a city.

    Args:
        city: City name identified from the latest request or conversation.
        country: Optional country or region to disambiguate the city.

    Returns:
        A marker consumed by the graph's Weather Agent node.
    """
    return f"Weather specialist requested for {city}, {country or 'unspecified location'}."
