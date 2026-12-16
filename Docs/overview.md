# Project overview

Summary: Solar Forecast is a machine learning application that predicts the daily energy production of an imaginary solar system Above FH3 Building Hagenberg, Austria.
Last updated: 2026-12-16

## What the project is

Solar Forecast predicts how much energy (in kWh per day) a photovoltaic (PV) system would produce on each of the next days. The system is imaginary: it is placed at the FH3 building of FH Upper Austria, Campus Hagenberg (Softwarepark Hagenberg, Austria). The coordinates are 48.368° N, 14.512° E, at an elevation of 439 m.

## The simulated PV system

- Size: 5 kWp
- Direction: south-facing
- Tilt: 35°
- Assumed system losses: 14%

There is no real panel at this location. The historical target values are modelled PV output from PVGIS, not measurements.

## Goal of the project

The project is a learning project. Its goal is to build a solar forecasting application while learning about machine learning, API development, Docker, LLM integration.Second goal is to know the best practices for each aspect and become comfortable using them . A third goal is to learn which problems appear when these technologies are combined in one project.

## The parts of the project

- Training: prepares the data, compares baselines and models, and trains the final model.
- Forecasting: gets weather forecasts and turns them into model inputs.
- API: a FastAPI service that returns the predicted energy for a future date.
- Docker: the API and the trained model are packaged as a Docker image.
- Assistant: a chat assistant that answers questions about the forecasts and the project, using a local language model.
