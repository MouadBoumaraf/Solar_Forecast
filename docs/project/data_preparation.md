# Data preparation

Summary: How the hourly data becomes one row per day, how invalid days are removed, and how the date becomes model input.
Last updated: 2026-12-19

## How are the different timestamp formats handled?

The PVGIS and Open-Meteo source files use different timestamp formats. All timestamps are converted to UTC datetimes before the datasets are joined. This way every hour of PVGIS output is matched with the weather of the same hour.

<!-- TODO (author): which format does each source use? which timezone defines a "day" (UTC or Vienna)? -->

## How is hourly data changed into daily data?

All source data is hourly, but the model predicts one value per day. The hourly data is aggregated into one row per day. Each column is either summed or averaged, depending on what it measures.

Summed over the day:
- The target, the daily energy in kWh, which is calculated from the hourly PVGIS power output.
- The radiation features: shortwave_radiation, direct_radiation, diffuse_radiation and global_tilted_irradiance. They are converted from Wh/m² to kWh/m².

Averaged over the day:
- temperature_2m
- relative_humidity_2m
- cloud_cover, cloud_cover_low, cloud_cover_mid and cloud_cover_high
- wind_speed_10m

Why: energy and radiation are amounts that add up over the day. Temperature, humidity, cloud cover and wind describe a state at each moment, so the daily average describes the day. Adding up temperatures would have no meaning.

## How is the date turned into model input?

The day of the year is turned into two features, doy_sin and doy_cos, using the sine and cosine functions. This puts the year on a circle, so 31 December and 1 January are next to each other. With a plain day number, 31 December (365) and 1 January (1) would look far apart to the model, although they are neighbouring days with a similar season.

Both functions are needed. Sine alone gives the same value for two different days of the year. Together, sine and cosine give each day its own point on the circle. This gives the model the annual cycle, which strongly affects solar energy.

<!-- TODO (author): the exact formula (divide by 365? 366?) -->


## How are days with zero output handled?

Zero output at night is normal. Zero output in the middle of the day is not, because it means the PVGIS record is wrong. So the data was checked using the sun elevation (the angle of the sun above the horizon). If the sun was above 3° but the recorded output was zero, the whole day was treated as invalid and removed.

This removed 266 days, about 3.8% of the 6,939 calendar days.

<!-- TODO (author): where does the sun elevation come from? why 3 degrees? was this check done before the daily aggregation? were any other days removed? are there missing values? -->

## How are live forecasts prepared?

The same conversion is applied when a forecast is made. The hourly weather forecasts from Open-Meteo are converted into the same 13 daily features, so the model receives the same kind of input as during training.
