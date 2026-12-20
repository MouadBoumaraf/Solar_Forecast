# Model training

Summary: How the model is trained, which data it uses, how the data is split, and where the trained model is saved.
Last updated: 2026-12-19

## What is the model trained to predict?

The model predicts the daily energy production in kWh per day of the imaginary 5 kWp PV system in Hagenberg. The target values come from PVGIS-SARAH3. The inputs are 13 daily weather and date features, which are listed in data.md and calculated as described in data_preparation.md. The inputs are 13 daily weather and date features, which are listed in data.md and calculated as described in data_preparation.md.

## How is the data split for training and validation?

The data covers 2005 to 2023. The split is chronological, which means that later years are not used to predict earlier years. The calendar year 2022 is the validation period used to compare the models. The final model is retrained on historical data through 2022.

## Which models were trained and compared?

Three regression models were trained and compared on the validation period: Linear Regression, Random Forest and HistGradientBoosting. Three baselines were evaluated as well. The results are in model_and_evaluation.md, and the reasons for the selection are in decisions.md.

## Where is the trained model saved?

The trained model is saved as `models/model.joblib`. The class `SolarEnergyPredictor` in `Forecasting/solar_energy_predictor.py` is used by the API to predict the energy.

## Where is the training code?

The code for the data preparation, the comparison of the models and the training is in the `Training` folder.
