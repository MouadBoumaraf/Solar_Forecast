# Future work

Summary: Everything that is planned but not done yet, including experiments for better forecasts and improvements to the application and the assistant.
Last updated: 2026-12-19

Nothing in this file has been implemented yet. These are planned experiments and ideas. Their effect has to be measured by evaluation before they count as improvements.

## Planned (not done yet): evaluate the 2023 holdout

The 2023 holdout should be evaluated once, after the modelling and preprocessing decisions are final, and reported as the final test result.

## Planned (not done yet): evaluate with archived weather forecasts

Operational forecasting performance should eventually be evaluated using archived weather forecasts and the correct forecast issue times, instead of historical ERA5 data only.

## Planned experiment (not done yet): improve historical and forecast data

The goal is to find weather information that better represents the conditions available when the application makes a prediction. Possible experiments:

- Compare ECMWF IFS forecasts with DWD ICON forecasts.
- Investigate higher-resolution regional weather forecasts.
- Compare historical ERA5 inputs with archived operational forecasts.
- Investigate whether additional weather variables improve the predictions.

## Planned experiment (not done yet): improve feature engineering

The current model uses daily aggregated weather features. Aggregating hourly weather into daily values can lose useful information. Possible improvements:

- Calculate cloud-cover statistics using daylight hours only.
- Separate morning, midday and afternoon radiation.
- Add daily sunshine duration.
- Investigate clear-sky radiation and clear-sky indices.
- Add solar geometry features such as day length and solar elevation.
- Investigate maximum and minimum daylight temperatures.

## Planned experiment (not done yet): additional machine learning algorithms

HistGradientBoosting is currently the best of the evaluated models. The goal is to find out whether other algorithms can beat it on the same validation and test data:

- XGBoost: a gradient boosting implementation for nonlinear regression problems.
- LightGBM: a gradient boosting framework designed for efficient training on structured datasets.
- CatBoost: a gradient boosting framework that can also handle categorical features.
- Ensemble models: combine the predictions of several models if this improves validation performance.

## Planned experiment (not done yet): probabilistic forecasting

Currently the application gives one energy prediction per day. Future experiments could estimate uncertainty:

- Quantile regression to predict lower, median and upper estimates.
- Weather ensemble forecasts to represent different possible atmospheric conditions.
- Prediction intervals to show users how uncertain a forecast is.

## Planned experiment (not done yet): deep learning and neural networks

If the existing models and feature engineering reach their limits, deep learning could be investigated:

- LSTM and GRU networks for sequential weather and energy data.
- Temporal Fusion Transformer for time-series forecasting.
- Other pretrained time-series forecasting models.

These approaches must be compared with the existing models on the same data and with the same evaluation procedure. Deep learning is an experimental direction, not a guaranteed improvement over gradient boosting.

## Planned checks for every new model (not done yet)

A new model should be checked on these questions:

1. Does the new model improve MAE and RMSE?
2. Is the improvement consistent across the seasons?
3. Does the new model perform well on both cloudy and clear days?
4. Does the accuracy drop at longer forecast horizons?
5. Does the new model generalize to previously unseen dates?

## Planned experiment (not done yet): improve the document search of the assistant

The document search (RAG) works, and its quality is measured with a scored list of test questions. Experiments that could be measured with the same list:

- Compare different chunk sizes and different numbers of retrieved chunks.
- Add a reranking step that reorders the retrieved chunks.
- Rewrite follow-up questions into complete questions before searching.
- Compare other embedding models and other language models.

## Planned improvements to the application and the assistant (not done yet)

- Better data preparation and better data quality.
- Chat memory, so follow-up questions such as "and the day after that?" work.
- Explanations of why a specific day has a high or low forecast. This needs the API to return the weather behind each prediction.
- More thorough tests of the assistant against attacks such as prompt injection, and further protection if the tests find weaknesses.

## Useful references for the experiments

- Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api
- Open-Meteo Historical Forecast API: https://open-meteo.com/en/docs/historical-forecast-api
- Open-Meteo Previous Model Runs API: https://open-meteo.com/en/docs/previous-runs-api
- Open-Meteo Ensemble API: https://open-meteo.com/en/docs/ensemble-api
