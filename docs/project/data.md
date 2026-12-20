# Data

Summary: Where the data comes from, what the target is, and what the 13 daily model inputs are.
Last updated: 2026-12-19

## Which data sources are used?

- PVGIS-SARAH3: hourly modelled PV output. It is used to calculate the target.
- Open-Meteo ERA5: historical hourly weather. It is used as model input for training.
- Open-Meteo Forecast API: weather forecasts for future days. It is used when the API makes a prediction.
- Forecast.Solar: an independent forecast, used only for an optional comparison.

The historical dataset covers 2005 to 2023. It has 6,939 calendar days before quality filtering.

## What is the target?

The target is the daily energy production in kWh per day. It is calculated from the hourly PVGIS power output.

## What are the 13 daily input features of the model (the weather inputs)?

The model uses these 13 weather and date inputs: air temperature, relative humidity, total cloud cover and cloud cover at low, middle and high levels, wind speed, shortwave, direct and diffuse radiation, global tilted irradiance, and the day of the year as sine and cosine.

| Feature | Meaning |
|---|---|
| temperature_2m | Air temperature at 2 m |
| relative_humidity_2m | Relative humidity at 2 m |
| cloud_cover | Total cloud cover |
| cloud_cover_low, cloud_cover_mid, cloud_cover_high | Cloud cover at low, middle and high levels |
| wind_speed_10m | Wind speed at 10 m |
| shortwave_radiation | Total solar radiation on a horizontal surface |
| direct_radiation | Direct solar radiation |
| diffuse_radiation | Diffuse (scattered) solar radiation |
| global_tilted_irradiance | Solar radiation on the tilted panel surface |
| doy_sin, doy_cos | Day of the year as sine and cosine, so the model sees the annual cycle |

How the hourly values are turned into these daily values, and how invalid days are removed, is described in data_preparation.md.
