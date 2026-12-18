import logging
from datetime import date as Date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from Forecasting.open_meteo_client import WeatherAPIError
from Forecasting.solar_energy_predictor import SolarEnergyPredictor
from assistant.api import router as assistant_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = PROJECT_ROOT / "web"
VIENNA = ZoneInfo("Europe/Vienna")

app = FastAPI(
    title="Solar Forecast API",
    description="Solar energy forecasting and project assistant.",
    version="1.1.0",
)

# The frontend is served by this same application. Keep these origins only
# for local development when the frontend is opened from a separate server.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

predictor = SolarEnergyPredictor()

# Mount the assistant endpoints under /assistant.
app.include_router(assistant_router)


def parse_date(date_text: str) -> Date:
    try:
        requested_date = datetime.strptime(date_text, "%Y-%m-%d").date()
        if requested_date.isoformat() != date_text:
            raise ValueError
        return requested_date
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid date format. Use YYYY-MM-DD.",
        ) from exc


def validate_future_date(requested_date: Date) -> None:
    today = datetime.now(VIENNA).date()
    if requested_date <= today:
        raise HTTPException(
            status_code=400,
            detail="Please select a future date. Past dates and today are not supported.",
        )


def get_forecast_data(days: int = 7) -> dict:
    try:
        return predictor.predict_next_days(days=days)
    except WeatherAPIError as exc:
        logger.exception("Weather request failed")
        raise HTTPException(
            status_code=502,
            detail="Could not retrieve weather forecast data.",
        ) from exc


def find_forecast(result: dict, requested_date: Date) -> dict:
    date_text = requested_date.isoformat()
    selected = next(
        (item for item in result["forecasts"] if item["date"] == date_text),
        None,
    )
    if selected is None:
        available_dates = [item["date"] for item in result["forecasts"]]
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Date is outside the available forecast range.",
                "available_dates": available_dates,
            },
        )
    return selected


def build_response(result: dict, selected: dict) -> dict:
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


@app.get("/health", tags=["forecasting"])
def health():
    return {
        "status": "ok",
        "model": predictor.model_name,
        "services": {
            "forecasting": "available",
            "assistant": "mounted",
        },
    }


@app.get("/forecasts", tags=["forecasting"])
def get_forecasts(days: int = Query(default=7, ge=1, le=7)):
    """Return several days of forecasts (used by the website and assistant)."""
    return get_forecast_data(days=days)


@app.get("/forecast", tags=["forecasting"])
def get_forecast(
    date: str = Query(..., description="Date format: YYYY-MM-DD"),
):
    """Return the prediction for one future date."""
    requested_date = parse_date(date)
    validate_future_date(requested_date)
    result = get_forecast_data(days=7)
    selected = find_forecast(result, requested_date)
    return build_response(result, selected)


# Serve the frontend from the same origin. Keep this mount last so it does not
# intercept /health, /forecast, /forecasts, /assistant/*, or /docs.
if WEB_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")
