import os
from datetime import date
from time import monotonic

import requests

API_URL = os.getenv("FORECAST_API_URL", "http://localhost:8000")
CACHE_SECONDS = 120


class ForecastError(Exception):
    pass


_cache = {"created": 0.0, "data": None}


def fetch_week() -> dict:
    """Ask the forecast API once for all days: {"2026-12-18": 12.3, ...}.

    The answer is kept for a short time, so a question about several days
    makes only one request.
    """
    now = monotonic()
    if _cache["data"] is not None and now - _cache["created"] < CACHE_SECONDS:
        return _cache["data"]
    try:
        r = requests.get(f"{API_URL}/forecasts", params={"days": 7}, timeout=30)
        r.raise_for_status()
        data = {f["date"]: float(f["predicted_energy_kwh"]) for f in r.json()["forecasts"]}
    except (requests.RequestException, KeyError, TypeError, ValueError) as error:
        raise ForecastError("the forecast service is not available right now.") from error
    _cache.update(created=now, data=data)
    return data


def fetch_kwh(day: date) -> float:
    """Return the predicted energy in kWh for one day."""
    week = fetch_week()
    if day.isoformat() not in week:
        raise ForecastError(f"the forecast service has no forecast for {day.isoformat()}.")
    return week[day.isoformat()]
