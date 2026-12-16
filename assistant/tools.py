import os
from datetime import date

import requests

API_URL = os.getenv("FORECAST_API_URL", "http://localhost:8000")


class ForecastError(Exception):
    pass


def fetch_kwh(day: date) -> float:
    """Return the predicted energy in kWh for one day."""
    try:
        r = requests.get(f"{API_URL}/forecast", params={"date": day.isoformat()}, timeout=15)
        r.raise_for_status()
        return float(r.json()["predicted_energy_kwh"])
    except (requests.RequestException, KeyError, TypeError, ValueError) as error:
        raise ForecastError("the forecast service is not available right now.") from error
