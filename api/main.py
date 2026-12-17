import logging
from datetime import date as Date, datetime
from threading import Lock
from time import monotonic
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from Forecasting.open_meteo_client import WeatherAPIError
from Forecasting.solar_energy_predictor import SolarEnergyPredictor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

TIMEZONE = ZoneInfo("Europe/Vienna")
CACHE_TTL = 600  # seconds (10 minutes)

app = FastAPI(
    title="Solar Energy Forecast API",
    description="Predict daily solar energy production in Hagenberg.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["GET"],
    allow_headers=["*"],
)


predictor = SolarEnergyPredictor()

forecast_cache = {
    "date": None,
    "created_at": 0.0,
    "result": None,
}
forecast_cache_lock = Lock()


def today_local():
    return datetime.now(TIMEZONE).date()


def get_forecast_data() -> dict:
    today = today_local()

    with forecast_cache_lock:
        cached_result = forecast_cache["result"]

        # Return the cached predictions while they are still valid
        if (
            cached_result is not None
            and forecast_cache["date"] == today
            and monotonic() - forecast_cache["created_at"] < CACHE_TTL
        ):
            return cached_result

        try:
            result = predictor.predict_next_days(days=7)
        except WeatherAPIError as exc:
            logger.exception("Weather request failed")
            raise HTTPException(
                status_code=502,
                detail="Could not retrieve weather forecast data.",
            ) from exc

        forecast_cache["date"] = today
        forecast_cache["created_at"] = monotonic()
        forecast_cache["result"] = result
        return result


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": predictor.model_name,
    }


@app.get("/forecasts")
def get_forecasts(days: int = Query(7, ge=1, le=7)):
    result = get_forecast_data()

    return {
        "model": result["model"],
        "unit": result["unit"],
        "comparison_source": result.get("comparison_source"),
        "comparison_status": result.get("comparison_status"),
        "forecasts": result["forecasts"][:days],
    }


def parse_date(date_text: str) -> Date:
    try:
        requested_date = datetime.strptime(date_text, "%Y-%m-%d").date()
        if requested_date.isoformat() != date_text:  # rejects 2026-1-5
            raise ValueError()
        return requested_date
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")


# Old address, kept so that code written for it still works. New code should use /forecasts.
@app.get("/forecast", deprecated=True)
def get_forecast(date: str = Query(..., description="Date in YYYY-MM-DD format")):
    requested_date = parse_date(date)
    result = get_forecast_data()

    selected = next(
        (f for f in result["forecasts"] if f["date"] == requested_date.isoformat()),
        None,
    )
    if selected is None:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Date is outside the available forecast range.",
                "available_dates": [f["date"] for f in result["forecasts"]],
            },
        )
    return {
        "model": result["model"],
        "unit": result["unit"],
        "date": selected["date"],
        "predicted_energy_kwh": selected["predicted_energy_kwh"],
        "comparison_source": result.get("comparison_source"),
        "comparison_status": result.get("comparison_status"),
        "forecast_solar_energy_kwh": selected.get("forecast_solar_energy_kwh"),
        "difference_kwh": selected.get("difference_kwh"),
    }
