# Forecasting API and Docker

Summary: How the forecast is produced, the API endpoints, and how to run the API with Docker.
Last updated: 2026-12-19

## How is a forecast produced?

1. The application gets hourly weather forecasts from the Open-Meteo Forecast API.
2. The application converts the forecasts into the 13 daily features the model expects.
3. The trained model (`models/model.joblib`) predicts the daily energy in kWh per day.
4. Where an estimate is available, the API also compares the prediction with Forecast.Solar.

The code for this is in the `Forecasting` folder: `open_meteo_client.py`, `prepare_forecast_inputs.py`, `solar_energy_predictor.py` and `forecast_solar_client.py`. The API itself is in `api/main.py` and is built with FastAPI. The chat assistant is a FastAPI router from the `assistant` package that is included in the same application (see assistant.md).

<!-- TODO (author): which file does which step? what is the .cache folder used for? what is the path of the assistant chat endpoint in the API? -->

## What endpoints does the forecasting API have?

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Returns the API status and the name of the loaded model |
| GET | /forecasts?days=N | Returns the forecasts for the next N days (N from 1 to 7, default 7) |

The response contains the model name, the unit, the Forecast.Solar comparison source and status, and a list called `forecasts` with one entry per day. Each entry contains the date and the predicted energy in kWh per day and, when available, the Forecast.Solar estimate and the absolute difference between the two estimates. Interactive API documentation is available at `/docs`.

## How does the forecast API handle caching and errors?

The API keeps the forecast result in memory for 10 minutes, and only for the current day, so repeated requests do not call the weather service again. If the weather forecast cannot be retrieved, the API returns the error 502 with the message "Could not retrieve weather forecast data."

## How is the API run with Docker?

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

The whole project, including the assistant and the web page, is started with Docker Compose. This is described in run_the_project.md.

## What is the structure of the repository?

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
