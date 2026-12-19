# PVGIS, Open-Meteo and Forecast.Solar

Summary: What the data sources of the Solar Forecast project are and what the project uses from each of them.
Last updated: 2026-12-19

Check the official websites for the current details.

## What is PVGIS?

PVGIS (Photovoltaic Geographical Information System) is a free online tool of the European Commission's Joint Research Centre. It calculates the energy that a PV system would produce at a place, and it provides solar radiation data. Website: https://re.jrc.ec.europa.eu/pvg_tools/en/

## What is PVGIS-SARAH3?

PVGIS-SARAH3 is a solar radiation database in PVGIS that is derived from satellite observations. This project uses the hourly modelled PV output of PVGIS-SARAH3 for the years 2005 to 2023.

## What does the project use from PVGIS?

The project uses the hourly modelled power output of an imaginary system (5 kWp, south-facing, 35° tilt, 14% losses) at the FH3 building in Hagenberg. The daily energy calculated from it is the target of the model. It is modelled output and not a measurement.

## What is Open-Meteo?

Open-Meteo is a free weather API. It provides historical weather data and weather forecasts for any place, with hourly values such as temperature, humidity, cloud cover, wind and solar radiation. Website: https://open-meteo.com/en/docs

## What does the project use from Open-Meteo?

The project uses two parts of Open-Meteo. The Historical Weather API provides the ERA5 data that the model is trained on. The Forecast API provides the weather forecasts for the next days that the application uses to make predictions.

## What is ERA5?

ERA5 is a reanalysis of the weather of the past. It combines a weather model with observations. It is produced by the European Centre for Medium-Range Weather Forecasts (ECMWF) and is available for many years back, which is why it is used for training.

## What is Forecast.Solar?

Forecast.Solar is a service that gives estimates of the energy production of solar systems. The project uses it for an optional comparison with its own prediction. Website: https://forecast.solar

## Which Open-Meteo pages describe archived forecasts and ensembles?

- Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- Historical Forecast API: https://open-meteo.com/en/docs/historical-forecast-api
- Previous Model Runs API: https://open-meteo.com/en/docs/previous-runs-api
- Ensemble API: https://open-meteo.com/en/docs/ensemble-api
