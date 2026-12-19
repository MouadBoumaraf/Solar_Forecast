# Project overview

Summary: Solar Forecast is a machine learning application that predicts the daily energy production of an imaginary solar system at the FH3 building in Hagenberg, Austria.
Last updated: 2026-12-19

## What is Solar Forecast?

Solar Forecast predicts how much energy (in kWh per day) a photovoltaic (PV) system would produce on each of the next days. The system is imaginary: it is placed at the FH3 building of FH Upper Austria, Campus Hagenberg (Softwarepark Hagenberg, Austria). The coordinates are 48.368° N, 14.512° E, at an elevation of 439 m.

## What PV system is simulated?

- Size: 5 kWp
- Direction: south-facing
- Tilt: 35°
- Assumed system losses: 14%

There is no real panel at this location. The historical target values are modelled PV output from PVGIS, not measurements.

## What is the goal of the project?

The project is a learning project. Its goal is to build a solar forecasting application while learning about machine learning, API development, Docker and LLM integration. A second goal is to learn the best practices for each of these areas and to become comfortable using them. A third goal is to learn which problems appear when these technologies are combined in one project.

## What are the parts of the project?

- Training: prepares the data, compares baselines and models, and trains the final model.
- Forecasting: gets weather forecasts and turns them into model inputs.
- API: a FastAPI service that returns the predicted energy for the next days, up to 7 days ahead.
- Docker: the API and the trained model are packaged as a Docker image, and Docker Compose starts the whole project with one command.
- Web page: shows the forecast for the next days as a chart and has a chat window.
- Assistant: a chat assistant that answers forecast questions and questions about the project, using a local language model. For project questions it searches the documents in the `docs` folder (RAG).
