# Forecasting API and Docker

Summary: How the forecast is produced, the API endpoints, and how to run the API with Docker.
Last updated: 2026-12-16

## How a forecast is produced

1. The application gets hourly weather forecasts from the Open-Meteo Forecast API.
2. It converts them into the 13 daily features the model expects.
3. The trained model (`models/model.joblib`) predicts the daily energy in kWh per day.
4. Where an estimate is available, the API also compares the prediction with Forecast.Solar.

The code for this is in the `Forecasting` folder: `open_meteo_client.py`, `prepare_forecast_inputs.py`, `solar_energy_predictor.py` and `forecast_solar_client.py`. The API itself is in `api/main.py` and is built with FastAPI.

<!-- TODO (author): which file does which step? any caching (.cache folder)? -->

## Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Returns the API status and the name of the loaded model |
| GET | /forecast?date=YYYY-MM-DD | Returns the predicted daily energy for a future date inside the available forecast window |

The forecast response contains the predicted energy in kWh per day. When available it also contains the Forecast.Solar estimate and the absolute difference between the two estimates. Interactive API documentation is available at `/docs`.

## Run with Docker

The Docker image contains the application, its Python dependencies and the trained model. The repository has a `Dockerfile` and a `.dockerignore`.

Build and run locally from the project root:

```
docker build -t solar-forecast-api:1.0 .
docker run --name solar-forecast -p 8000:8000 solar-forecast-api:1.0
```

Or use the published image, version 1.0, from Docker Hub (mouadboumaraf/solar-forecast-api):

```
docker pull mouadboumaraf/solar-forecast-api:1.0
docker run --name solar-forecast -p 8000:8000 mouadboumaraf/solar-forecast-api:1.0
```

Then open http://localhost:8000/docs.

## Project structure

```
Solar_Forecast/
  api/main.py
  Forecasting/   (open_meteo_client.py, prepare_forecast_inputs.py,
                  solar_energy_predictor.py, forecast_solar_client.py)
  Training/
  models/model.joblib
  data/
  results/
  requirements.txt, Dockerfile, .dockerignore, README.md
```
