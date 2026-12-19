# Forecasting and machine learning basics

Summary: The basic ideas of machine learning and forecasting that are used in the Solar Forecast project, explained in simple words.
Last updated: 2026-12-19

## What is a regression model?

A regression model predicts a number. In this project it predicts the energy in kWh per day from weather and date values. The values that the model uses as input are called features, and the value that it predicts is called the target.

## What is a baseline and why is it needed?

A baseline is a simple method that makes forecasts without machine learning. If a machine learning model is not better than a simple baseline, it is not worth using. This project compares the models with the persistence baseline (tomorrow is like today), the seasonal average and the cloud rule.

## Why must the data be split in time order?

A forecast always uses the past to predict the future. If the data were split randomly, the model could learn from days that come after the days it is tested on, and the test would look better than the real use. A chronological split trains on earlier years and tests on later years, as in real use.

## What is the difference between validation and test data?

Validation data is used to compare models and to choose one. Test data, also called holdout, is kept separate and used once at the end, to estimate how well the chosen model works on new data. If the test data is used again and again to choose models, it no longer gives a fair result.

## What is overfitting?

A model overfits when it learns the details and the noise of the training data so well that it does worse on new data. Evaluating on data that the model has not seen shows overfitting.

## What do MAE and RMSE measure?

MAE (mean absolute error) is the average size of the errors. RMSE (root mean squared error) also measures the errors, but it gives more weight to large errors. For both, lower is better. The unit is the same as the target, here kWh per day.

## What is the difference between reanalysis data and weather forecasts?

ERA5 is a reanalysis. It combines a weather model with observations to reconstruct the weather of the past, so it describes what really happened. A weather forecast is a prediction of the future and contains prediction errors. A model that is trained on reanalysis data but used with forecasts will usually be less accurate in use than in the evaluation on historical data.

## What is gradient boosting?

Gradient boosting builds many small decision trees one after another. Each new tree tries to correct the errors that the earlier trees made. HistGradientBoosting is an implementation in the scikit-learn library that groups the feature values into bins, which makes the training fast.

## What is data leakage?

Data leakage means that the model gets information during training or evaluation that it would not have in real use, for example information from the future. It makes the evaluation look better than the real performance.

## Why is a forecast less certain for days that are further away?

The weather forecast itself becomes less accurate for days that are further in the future, and the energy forecast depends on it.
