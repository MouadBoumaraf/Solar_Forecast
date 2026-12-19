# Limitations

Summary: What the forecasting and the chat assistant cannot do yet.
Last updated: 2026-12-19

## What are the limitations of the forecasting?

- The PV system is imaginary. The target is modelled PVGIS output, not measured production.
- The validation results are from 2022 and use historical ERA5 weather, while the application predicts from weather forecasts. The 2023 holdout has not been evaluated yet. The details are in model_and_evaluation.md.
- The data preparation can still be improved. 266 invalid days were removed (see data_preparation.md).
- Forecasts exist only for tomorrow and up to 7 days ahead. There is no forecast for today.

## What are the limitations of the chat assistant?

- The assistant has no memory of the conversation, so follow-up questions such as "and the day after that?" do not work.
- Forecast answers are fixed sentences, not free chat.
- The assistant cannot explain why a specific day has a high or low forecast. The API returns only the predicted number, not the weather behind it.
- Questions with unusual date wording get "which day do you mean?" instead of a forecast.
- A small language model can still guess when it answers project questions.
- A question that contains a day is treated as a forecast question, even when it is about the model, for example "was the model accurate yesterday?".
- The document search needs a minimum similarity value that has to be tuned with the test questions. A value that is too high makes the assistant say it does not know too often, and a value that is too low lets unrelated text through.

Planned improvements are listed in future_work.md.
