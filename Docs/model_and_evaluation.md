# Model evaluation

Summary: How the baselines and models were compared, the validation results, why the results must be interpreted carefully, and the rules for evaluating future models.
Last updated: 2026-12-16

## What does the evaluation measure?

The evaluation measures how well a model predicts the daily photovoltaic (PV) energy production in kWh/day from weather data.

The target comes from PVGIS-SARAH3. The target is the simulated energy production of a hypothetical 5 kWp PV installation at FH Upper Austria, Hagenberg. The installation assumptions are:

- Installed capacity: 5 kWp
- Panel orientation: south-facing
- Panel tilt: 35 degrees
- Assumed system losses: 14%

The models predict PVGIS-simulated production, not measurements from a physical PV installation.

## How were the baselines and models compared?

Three simple baseline methods were evaluated first. They show whether machine learning improves on straightforward forecasting approaches. Three regression models were then evaluated on the same chronological validation period, the calendar year 2022.

The main metric is Mean Absolute Error (MAE) in kWh/day. Lower values mean better predictions. Root Mean Squared Error (RMSE) is also reported for the machine learning models.

<!-- TODO (author): which years were used for training? Was the 2022 result produced by a model trained only on years before 2022? Were any hyperparameters tuned? -->

## What is the persistence baseline?

The persistence baseline assumes that today's energy production will be the same as yesterday's.

## What is the seasonal average baseline?

The seasonal average baseline uses a 15-day smoothed historical average for the same calendar day. The seasonal average baseline provides a seasonal reference based on previous years.

## What is the cloud rule baseline?

The cloud rule baseline estimates the expected production under clear-sky conditions and reduces it according to cloud cover. The cloud rule was the best-performing baseline.

<!-- TODO (author): how is the clear-sky production estimated? -->

## What were the validation results?

On the 2022 validation period, the persistence baseline had an MAE of 6.52 kWh/day, the seasonal average baseline 6.86 kWh/day and the cloud rule baseline 4.75 kWh/day. Linear Regression had an MAE of 2.756 kWh/day and an RMSE of 3.590 kWh/day. Random Forest had an MAE of 2.594 kWh/day and an RMSE of 3.466 kWh/day. HistGradientBoosting had an MAE of 2.514 kWh/day and an RMSE of 3.353 kWh/day.

| Model or baseline | MAE (kWh/day) | RMSE (kWh/day) |
|---|---:|---:|
| Persistence | 6.52 | Not recorded |
| Seasonal average | 6.86 | Not recorded |
| Cloud rule | 4.75 | Not recorded |
| Linear Regression | 2.756 | 3.590 |
| Random Forest | 2.594 | 3.466 |
| HistGradientBoosting (selected) | **2.514** | **3.353** |

## Which model was selected and how much better is it?

HistGradientBoosting was selected for the forecasting application because it had the lowest MAE and the lowest RMSE of the evaluated models.

- Compared with the cloud rule baseline, HistGradientBoosting reduced the MAE by about 47.1%.
- Compared with Linear Regression, it reduced the MAE by about 8.8%.
- Compared with Random Forest, it reduced the MAE by about 3.1%. This improvement is small.

HistGradientBoosting performed best among the tested models, but further experiments are needed to find out whether other algorithms or better input features can improve the results.

After the model was selected, HistGradientBoosting was retrained on historical data through 2022. The trained model is saved as `models/model.joblib`.

## What do MAE and RMSE mean?

MAE (Mean Absolute Error) is the average absolute difference between the predicted and the PVGIS-simulated daily energy. An MAE of 2.514 kWh/day means that on the 2022 validation days the predictions differed from the PVGIS-simulated energy by 2.514 kWh on average.

RMSE (Root Mean Squared Error) also measures prediction errors, but it penalizes large errors more strongly than MAE. MAE describes the average error, while RMSE gives more weight to unusually large errors. Both metrics are useful.

## Does the 2022 validation MAE show the accuracy of the deployed application?

No, the 2022 validation results must be interpreted carefully, for three reasons.

### Historical weather versus forecast weather

The historical training data uses Open-Meteo ERA5 weather information. The deployed application gets future weather from the Open-Meteo Forecast API. Historical reanalysis data and operational weather forecasts are not equivalent, because forecasts contain weather prediction uncertainty. Therefore the 2022 validation MAE should not automatically be taken as the expected accuracy of the deployed application. A more realistic evaluation would use archived weather forecasts that were available at the time each prediction would have been made.

### Simulated PV production

The target comes from PVGIS-SARAH3 and represents modelled production for the assumed installation, not measured electricity production. The model has therefore not yet been validated against real PV measurements.

### Validation period and the 2023 holdout

The 2022 results are validation results that were used for model selection. The 2023 holdout has not been evaluated yet. The holdout should stay separate from model selection and be evaluated after the modelling and preprocessing decisions are final.

## What is the Forecast.Solar comparison?

The application can retrieve an additional estimate from Forecast.Solar. The application shows the Forecast.Solar estimate and the absolute difference between that estimate and the model's prediction.

This is a comparison between two forecasts, not a measurement of model accuracy. To measure accuracy, predictions must be compared with an appropriate reference target. In this project the reference target is the PVGIS-simulated daily energy production.

## What are the rules for evaluating future models?

Every new model should be evaluated with the same target, the same data split and the same evaluation metrics as the current models. The 2023 holdout should not be used repeatedly for tuning or for selecting new models. The planned experiments and evaluation checks are described in future_work.md.
