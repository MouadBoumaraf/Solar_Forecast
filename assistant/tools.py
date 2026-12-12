import os
from datetime import date as _date, timedelta

import requests

API_URL = os.getenv("FORECAST_API_URL", "http://localhost:8000")


def get_forecast(date: str) -> str:
    """Get the predicted solar energy production for a date.
    Only dates from tomorrow onwards are supported.

    Args:
        date: The date in YYYY-MM-DD format, for example 2026-12-14.

    Returns:
        The forecast as text, or an error message.
    """
    try:
        parsed = _date.fromisoformat(date)
    except ValueError:
        return f"Error: '{date}' is not a valid date. Use the format YYYY-MM-DD."

    today = _date.today()
    if parsed <= today:
        return (
            f"Error: forecasts are only available from tomorrow onwards "
            f"(today is {today.isoformat()}). Tell the user this and offer "
            f"the forecast for {(today + timedelta(days=1)).isoformat()}."
        )

    try:
        r = requests.get(
            f"{API_URL}/forecast",
            params={"date": parsed.isoformat()},
            timeout=15,
        )
    except requests.RequestException:
        return "Error: the forecast service is not reachable."

    if r.status_code != 200:
        return f"Error from forecast service ({r.status_code}): {r.text[:200]}"

    data = r.json()
    kwh = data.get("predicted_energy_kwh")  # check this field name against your API's JSON
    if kwh is None:
        return f"Error: unexpected response from the forecast service: {r.text[:200]}"
    return f"Forecast for {parsed.isoformat()}: {kwh:.2f} kWh/day (predicted solar energy)."


def get_week_forecast() -> list:
    """Load the next 7 days for the assistant's context (not a model tool)."""
    days = []
    for i in range(1, 8):
        d = (_date.today() + timedelta(days=i)).isoformat()
        try:
            r = requests.get(f"{API_URL}/forecast", params={"date": d}, timeout=15)
        except requests.RequestException:
            break
        if r.status_code == 200:
            kwh = r.json().get("predicted_energy_kwh")
            if kwh is not None:
                days.append({"date": d, "kwh": kwh})
    return days