import logging
from pathlib import Path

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


app = FastAPI(
    title="Solar Forecast API",
    description="Solar energy forecasting and project assistant.",
    version="1.1.0",
)


# The frontend is served by this same application.
# Keep these origins for local development with a separate frontend server.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


predictor = SolarEnergyPredictor()

# Mount the assistant endpoints under /assistant.
app.include_router(assistant_router)


def get_forecast_data(days: int = 7) -> dict:
    try:
        return predictor.predict_next_days(days=days)
    except WeatherAPIError as exc:
        logger.exception("Weather request failed")
        raise HTTPException(
            status_code=502,
            detail="Could not retrieve weather forecast data.",
        ) from exc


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


# Serve the frontend from the same origin.
# Keep this mount last so it does not intercept API routes or /docs.
if WEB_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(WEB_DIR), html=True), name="web")