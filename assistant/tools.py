import os
from datetime import date
from time import monotonic

import requests

# When both APIs run in one FastAPI process, the assistant calls the forecast
# endpoint on that same server. PORT is supplied by Render in production and
# defaults to 8000 for local development.
API_URL = os.getenv("FORECAST_API_URL") or (
    f"http://127.0.0.1:{os.getenv('PORT', '8000')}"
)
CACHE_SECONDS = 120


class ForecastError(Exception):
    pass


_cache = {"created": 0.0, "data": None}


def fetch_week() -> dict:
    """Fetch all seven forecasts once and cache them briefly."""
    now = monotonic()
    if _cache["data"] is not None and now - _cache["created"] < CACHE_SECONDS:
        return _cache["data"]

    try:
        response = requests.get(
            f"{API_URL}/forecasts",
            params={"days": 7},
            timeout=30,
        )
        response.raise_for_status()
        data = {
            item["date"]: float(item["predicted_energy_kwh"])
            for item in response.json()["forecasts"]
        }
    except (requests.RequestException, KeyError, TypeError, ValueError) as error:
        raise ForecastError(
            "the forecast service is not available right now."
        ) from error

    _cache.update(created=now, data=data)
    return data


def fetch_kwh(day: date) -> float:
    """Return the predicted energy in kWh for one day."""
    week = fetch_week()
    if day.isoformat() not in week:
        raise ForecastError(
            f"the forecast service has no forecast for {day.isoformat()}."
        )
    return week[day.isoformat()]
