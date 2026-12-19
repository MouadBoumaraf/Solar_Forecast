# Decisions: why things were done this way

Summary: The reasons behind the important decisions of the Solar Forecast project, the options that were considered, and what each decision costs.
Last updated: 2026-12-19

Each section has the same fields: the decision, the options considered, why this option was chosen, why the others were not, and the trade-off.

## Why does Python find the dates and not the language model?

Decision: Python rules find the day in the question and calculate the date. The language model only rewrites slang and typos in standard English.

Options considered: the model chooses the date itself from a date table in the prompt; the model picks a day number from a numbered calendar; ready-made date libraries; rules for standard English date wording plus the model for rewriting.

Why this option: a small language model is unreliable at date arithmetic. On a scored test of 17 phrases, the numbered calendar gave only 6 correct answers, and the rules with the rewriting model gave 16 correct answers in the first test run.

Why not the others: with the calendar the model returned several days for "in 3 days". Two ready-made date libraries were tested, and both read "after tomorrow" as just tomorrow.

Trade-off: the rules only cover standard English date wording. Unusual wording gets the answer "which day do you mean?", and the rules must be maintained.

## Why does Python write the forecast numbers into the answer?

Decision: the code builds the reply sentence, with the day, the date and the value in kWh. The language model does not write forecast answers.

Why this option: the model cannot change or invent a forecast value.

Trade-off: forecast answers are fixed sentences, not free chat.

## Why is a message a forecast question only when Python finds a day?

Decision: a message goes to the forecast path only if the date rules find a day in it. Everything else goes to the document search.

Why this option: the "is this a forecast question" flag from the small model was unreliable.

Trade-off: a question that contains a day but is about the model, for example "was the model accurate yesterday?", is treated as a forecast question.

## Why was HistGradientBoosting selected?

Decision: HistGradientBoosting is the model of the application.

Options considered: Linear Regression, Random Forest and HistGradientBoosting, compared with three baselines.

Why this option: on the 2022 validation period it had the lowest MAE (2.514 kWh/day) and the lowest RMSE (3.353 kWh/day).

Why not the others: Random Forest had an MAE of 2.594 and Linear Regression had an MAE of 2.756.

Trade-off: the improvement over Random Forest is only about 3.1%. Other algorithms (XGBoost, LightGBM, CatBoost) and deep learning have not been tested yet.

## Why were baselines evaluated before the machine learning models?

Decision: three simple baselines were evaluated first: persistence, seasonal average and cloud rule.

Why this option: baselines show whether machine learning improves on straightforward approaches. The best baseline, the cloud rule, had an MAE of 4.75 kWh/day, and HistGradientBoosting reduced the MAE by about 47.1% compared with it.

Trade-off: the baselines have no RMSE value recorded.

## Why is the day of the year encoded with sine and cosine?

Decision: the day of the year is turned into two features, doy_sin and doy_cos.

Options considered: the plain day number from 1 to 365.

Why this option: the sine and cosine put the year on a circle, so 31 December and 1 January are next to each other. With a plain number they would look far apart to the model, although they are neighbouring days with a similar season. Both functions are needed, because sine alone gives the same value for two different days of the year.

Trade-off: two features replace one, and the values are harder to read.

## Why are radiation and energy summed, but temperature, humidity, cloud cover and wind averaged?

Decision: the hourly values are aggregated to one value per day. Energy and radiation are summed. Temperature, humidity, cloud cover and wind are averaged.

Why this option: energy and radiation are amounts that add up over the day. Temperature, humidity, cloud cover and wind describe a state at each moment, so the daily average describes the day. Adding up temperatures would have no meaning.

Trade-off: a daily value loses information about the course of the day. Features such as morning, midday and afternoon radiation are listed as future experiments.

## Why is a whole day removed when the output is zero during daylight?

Decision: if the sun elevation was above 3° but the recorded output was zero, the whole day is treated as invalid and removed.

Options considered: keep these days, or remove only the affected hours.

Why this option: zero output in the middle of the day means that the PVGIS record is wrong. The daily energy is calculated from the hourly values, so one wrong hour makes the value of that day wrong.

Trade-off: this removed 266 days, about 3.8% of the 6,939 calendar days.

## Why are all timestamps converted to UTC before the data is joined?

Decision: the PVGIS and Open-Meteo files use different timestamp formats, so all timestamps are converted to UTC datetimes before the datasets are joined.

Why this option: every hour of PVGIS output is then matched with the weather of the same hour.

## Why is the 2023 data not used for model selection?

Decision: the selected model was retrained on historical data through 2022, and the 2023 holdout is kept untouched.

Why this option: the holdout must stay separate from model selection, so that it can be used once for a fair final test.

Trade-off: there is no final test result yet, and the deployed model has not seen the data of 2023.

## Why is the Forecast.Solar comparison shown, and why is it not an accuracy measure?

Decision: the API can return an independent Forecast.Solar estimate and the difference to the model's prediction.

Why this option: a second forecast gives a reference for comparison.

Trade-off: this is a comparison of two forecasts, not a measurement of accuracy, because neither one is a measurement. The accuracy is measured against the PVGIS-simulated energy.

## Why does the project use simulated PVGIS data and no real panel data?

Decision: the target is the energy that PVGIS calculates for an imaginary 5 kWp system in Hagenberg.

Why this option: there is no real panel at this location, and the project is a learning project.

Trade-off: the model has not been validated against real measurements.

## Why does the forecast API keep its result for 10 minutes?

Decision: the API keeps the forecast result in memory for 10 minutes, and only for the current day.

Why this option: repeated requests, for example from the page and the chat, do not call the weather service again.

Trade-off: a forecast can be up to 10 minutes old.

## Why does the assistant search documents (RAG) and not read one big text file?

Decision: for project questions the assistant searches the documents in the `docs` folder and gives only the best matching pieces to the language model.

Options considered: the first version put one text file with all project information into the prompt.

Why this option: a small language model works better with a short, relevant text. The search keeps working when the documents grow, and the sources can be shown under the answer.

Trade-off: it needs an embedding model, an index and a minimum similarity value that has to be tuned. With very few documents it is not necessarily better than the whole file. The comparison is measured with the test questions. The details are in rag_system.md.

## Why does the project run with Docker Compose?

Decision: one command, `docker compose up --build`, starts the whole project.

Options considered: starting every program by hand; a single executable file.

Why this option: the project consists of several programs: the API with the assistant, the language model server Ollama and the web page. A single executable would have to contain all of them and a language model of several gigabytes.

Trade-off: Docker Desktop is required. Ollama in a container can be slower than Ollama installed directly on the computer, because it uses the processor unless a graphics card is configured.

## Why is deep learning not used yet?

Decision: the application uses gradient boosting, and deep learning is a planned experiment.

Why this option: deep learning is an experimental direction, not a guaranteed improvement over gradient boosting. It should be investigated if the existing models and the feature engineering reach their limits.

Trade-off: possible improvements from sequence models such as LSTM or Temporal Fusion Transformer are not explored yet.

<!--
TODO (author): decisions that only you can explain. Write each one with the same fields.
- Why Open-Meteo for the weather, and why PVGIS-SARAH3 for the energy data?
- Why a 5 kWp system, 35 degree tilt, facing south, with 14% losses?
- Why daily forecasts and not hourly?
- Why a chronological split, and why 2022 as the validation year?
- Why MAE as the main metric?
- Why FastAPI?
- Why a local language model with Ollama and why llama3.2:3b?
- Why not a hosted language model?
-->
