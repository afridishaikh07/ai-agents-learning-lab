"""Open-Meteo geocoding and current-conditions client shared by agents."""

import logging
from typing import Any

import requests

from ai_agents_lab_common.schemas.weather import (
    CurrentWeather,
    WeatherLocation,
    WeatherLookupResult,
)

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


def _get_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
    response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT_SECONDS)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise TypeError("The weather provider returned an invalid response.")
    return payload


def _to_location(result: dict[str, Any]) -> WeatherLocation:
    return WeatherLocation(
        name=str(result.get("name", "Unknown location")),
        region=result.get("admin1"),
        country=result.get("country"),
        country_code=result.get("country_code"),
    )


def _country_matches(result: dict[str, Any], query: str) -> bool:
    normalized_query = query.casefold()
    values = (
        result.get("country"),
        result.get("country_code"),
        result.get("admin1"),
    )
    return any(
        isinstance(value, str)
        and (normalized_query == value.casefold() or normalized_query in value.casefold())
        for value in values
    )


def lookup_current_weather(
    city: str,
    country: str | None = None,
) -> WeatherLookupResult:
    """Resolve a city and retrieve its latest current weather observation."""
    normalized_city = city.strip()
    normalized_country = country.strip() if country and country.strip() else None
    if not normalized_city:
        return WeatherLookupResult(
            status="not_found",
            message="Please provide a city name for the weather lookup.",
        )

    if normalized_country is None and "," in normalized_city:
        city_parts = [part.strip() for part in normalized_city.split(",", maxsplit=1)]
        normalized_city = city_parts[0]
        normalized_country = city_parts[1] or None

    try:
        geocoding = _get_json(
            GEOCODING_URL,
            {
                "name": normalized_city,
                "count": 10,
                "language": "en",
                "format": "json",
            },
        )
        results = geocoding.get("results", [])
        if not isinstance(results, list):
            raise TypeError("The weather provider returned invalid geocoding results.")

        candidates = [result for result in results if isinstance(result, dict)]
        if normalized_country:
            candidates = [
                result for result in candidates if _country_matches(result, normalized_country)
            ]
        if not candidates:
            return WeatherLookupResult(
                status="not_found",
                message=f"No matching location was found for {normalized_city}.",
            )
        if len(candidates) > 1:
            locations = [_to_location(result) for result in candidates[:5]]
            descriptions = [
                ", ".join(part for part in (item.name, item.region, item.country) if part)
                for item in locations
            ]
            return WeatherLookupResult(
                status="ambiguous",
                message=(
                    f"Several locations match {normalized_city}: "
                    f"{'; '.join(descriptions)}. Please specify a country or region."
                ),
                candidates=locations,
            )

        location_data = candidates[0]
        latitude = location_data.get("latitude")
        longitude = location_data.get("longitude")
        if not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
            raise TypeError("The weather provider returned invalid coordinates.")

        forecast = _get_json(
            FORECAST_URL,
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": (
                    "temperature_2m,relative_humidity_2m,apparent_temperature,"
                    "precipitation,weather_code,wind_speed_10m"
                ),
                "timezone": "auto",
            },
        )
    except (requests.RequestException, TypeError, ValueError):
        logger.exception("Open-Meteo lookup failed for city %r", normalized_city)
        return WeatherLookupResult(
            status="unavailable",
            message="Current weather data could not be retrieved right now.",
        )

    current = forecast.get("current")
    if not isinstance(current, dict):
        return WeatherLookupResult(
            status="unavailable",
            message="Current weather data was not included in the provider response.",
        )

    weather_code = current.get("weather_code")
    condition = (
        WEATHER_CODE_DESCRIPTIONS.get(weather_code)
        if isinstance(weather_code, int)
        else None
    )
    if condition is None and weather_code is not None:
        condition = f"Unmapped WMO weather code {weather_code}"

    return WeatherLookupResult(
        status="success",
        location=_to_location(location_data),
        current=CurrentWeather(
            observed_at=current.get("time"),
            temperature_c=current.get("temperature_2m"),
            apparent_temperature_c=current.get("apparent_temperature"),
            relative_humidity_percent=current.get("relative_humidity_2m"),
            precipitation_mm=current.get("precipitation"),
            wind_speed_kmh=current.get("wind_speed_10m"),
            condition=condition,
        ),
    )
