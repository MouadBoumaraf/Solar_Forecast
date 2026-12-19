# Glossary

Summary: Short explanations of the terms that are used in the Solar Forecast project.
Last updated: 2026-12-19

## Which solar terms are used in the project?

- PV (photovoltaic): turning sunlight into electricity with solar panels.
- kWp: the peak power of a solar system under standard test conditions.
- kWh: a unit of energy, one kilowatt for one hour.
- Irradiance: the strength of the sunlight on a surface, in W/m².
- Shortwave radiation: the sunlight that reaches a horizontal surface.
- Direct radiation: sunlight that arrives straight from the sun.
- Diffuse radiation: sunlight that is scattered by the atmosphere and clouds.
- Global tilted irradiance: the total sunlight on the tilted panel surface.
- Tilt: the angle of the panels against the horizontal ground.
- Azimuth: the compass direction the panels face.

## Which data terms are used in the project?

- PVGIS: the tool of the European Commission that calculates PV output.
- SARAH3: the satellite-based radiation database used by PVGIS in this project.
- Open-Meteo: the weather API used for historical weather and forecasts.
- ERA5: a reanalysis, a reconstruction of past weather.
- Reanalysis: past weather reconstructed from a weather model and observations.
- Forecast.Solar: a service that estimates solar energy, used for comparison.
- Target: the value that the model predicts, here the energy in kWh per day.
- Feature: an input value of the model, for example the cloud cover.
- UTC: the world time standard, used to match the timestamps of all sources.

## Which model and evaluation terms are used in the project?

- Baseline: a simple method used as a reference.
- Persistence: a baseline that predicts the same value as yesterday.
- Regression: predicting a number.
- HistGradientBoosting: the gradient boosting model of the project.
- MAE: mean absolute error, the average size of the errors.
- RMSE: root mean squared error, which weighs large errors more.
- Validation: the data used to compare and choose models, here the year 2022.
- Holdout: data kept for the final test, here the year 2023.
- Overfitting: learning the training data too closely, so that new data is predicted worse.
- Data leakage: using information that would not be available in real use.

## Which assistant terms are used in the project?

- LLM: large language model. This project uses a small one, llama3.2:3b.
- Ollama: the program that runs the language models on the local computer.
- RAG: retrieval-augmented generation, searching documents before answering.
- Embedding: a list of numbers that represents the meaning of a text.
- Chunk: one section of a document that is searched and given to the model.
- BM25: a keyword search method.
- Prompt injection: an attack that tries to make the model ignore its instructions.
- Cache: a stored result that is reused, so that it need not be calculated again.
- Docker Compose: a tool that starts several containers with one command.
