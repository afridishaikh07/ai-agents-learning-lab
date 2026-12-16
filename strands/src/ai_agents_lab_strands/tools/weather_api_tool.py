"""Open-Meteo-backed current weather tool."""

import json
import logging
from typing import Any

import requests

from strands import tool

logger = logging.getLogger(__name__)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT_SECONDS = 10

WEATHER_CODE_DESCRIPTIONS = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    56: "Light freezing drizzle",
    57: "Dense freezing drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    66: "Light freezing rain",
    67: "Heavy freezing rain",
    71: "Slight snow fall",
    73: "Moderate snow fall",
    75: "Heavy snow fall",
    77: "Snow grains",
    80: "Slight rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    85: "Slight snow showers",
    86: "Heavy snow showers",
    95: "Thunderstorm",
    96: "Thunderstorm with slight hail",
    99: "Thunderstorm with heavy hail",
}


def _unavailable(message: str) -> str:
    return json.dumps({"status": "unavailable", "message": message})


def _get_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise TypeError("The weather provider returned an invalid response.")
    return payload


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
    normalized_city = city.strip()
    if not normalized_city:
        return _unavailable("Please provide a city name to look up the weather.")

    try:
        geocoding = _get_json(
            GEOCODING_URL,
            {
                "name": normalized_city,
                "count": 1,
                "language": "en",
                "format": "json",
            },
        )
        results = geocoding.get("results")
        if not isinstance(results, list) or not results:
            return _unavailable(f"No matching city was found for {normalized_city}.")

        location = results[0]
        if not isinstance(location, dict):
            return _unavailable("The weather provider returned an invalid location.")

        forecast = _get_json(
            FORECAST_URL,
            {
                "latitude": location.get("latitude"),
                "longitude": location.get("longitude"),
                "current": (
                    "temperature_2m,relative_humidity_2m,apparent_temperature,"
                    "precipitation,weather_code,wind_speed_10m"
                ),
                "timezone": "auto",
            },
        )
    except (requests.RequestException, TypeError, ValueError):
        logger.exception("Open-Meteo weather lookup failed for city %r", normalized_city)
        return _unavailable("Current weather data could not be retrieved right now.")

    current = forecast.get("current")
    if not isinstance(current, dict):
        return _unavailable("Current weather data was not included in the provider response.")

    weather_code = current.get("weather_code")
    condition = WEATHER_CODE_DESCRIPTIONS.get(
        weather_code,
        f"Unmapped WMO weather code {weather_code}",
    )
    return json.dumps(
        {
            "status": "success",
            "location": {
                "name": location.get("name", normalized_city),
                "region": location.get("admin1"),
                "country": location.get("country"),
            },
            "current": {
                "observed_at": current.get("time"),
                "temperature_c": current.get("temperature_2m"),
                "apparent_temperature_c": current.get("apparent_temperature"),
                "relative_humidity_percent": current.get("relative_humidity_2m"),
                "precipitation_mm": current.get("precipitation"),
                "wind_speed_kmh": current.get("wind_speed_10m"),
                "condition": condition,
            },
        }
    )
