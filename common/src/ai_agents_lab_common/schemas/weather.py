"""Structured result types returned by the shared weather client."""

from typing import Literal

from pydantic import BaseModel, Field


class WeatherLocation(BaseModel):
    """Resolved location returned by Open-Meteo geocoding."""

    name: str
    region: str | None = None
    country: str | None = None
    country_code: str | None = None


class CurrentWeather(BaseModel):
    """Current observation and units returned by Open-Meteo."""

    observed_at: str | None = None
    temperature_c: float | None = None
    apparent_temperature_c: float | None = None
    relative_humidity_percent: int | None = None
    precipitation_mm: float | None = None
    wind_speed_kmh: float | None = None
    condition: str | None = None


class WeatherLookupResult(BaseModel):
    """Successful weather observation or a user-actionable lookup outcome."""

    status: Literal["success", "not_found", "ambiguous", "unavailable"]
    message: str | None = None
    location: WeatherLocation | None = None
    candidates: list[WeatherLocation] = Field(default_factory=list)
    current: CurrentWeather | None = None
