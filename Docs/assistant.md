# The chat assistant

Summary: How the chat assistant understands questions, finds the day, gets the forecast and answers project questions.
Last updated: 2026-12-16

## What does the chat assistant do?

The assistant answers two kinds of questions: forecast questions ("what is the forecast for after tomorrow?") and questions about the project. The assistant runs locally with Ollama. The default model is llama3.2:3b, and the model can be changed with the setting `OLLAMA_MODEL`.

## Why does the language model not calculate dates?

A small language model is unreliable at date arithmetic. So the work is split. Python finds the day and calculates the date. The language model only cleans up the wording, for example slang and typos. Python also writes the numbers into the answer, so the model cannot change or invent a forecast value.

## How does the assistant handle a forecast question?

1. The code looks for a day in the message, using rules for standard English date wording: today, tomorrow, the day after tomorrow, in 3 days, 2 days from now, in a week, next 3 days, this weekend, weekday names and short weekday names such as fri and sat.
2. The language model rewrites the message in standard English, for example turning "tmrw" into "tomorrow". The rules then read the rewritten version too. The rewrite is only used if it finds everything the original found, and it is ignored if it is much longer than the original, which means the model answered instead of rewriting.
3. Python converts the day numbers to dates using the Europe/Vienna timezone.
4. Only dates from tomorrow up to 7 days ahead are accepted. For other dates the assistant says which dates it can forecast. There is no forecast for today.
5. The value comes from the predictions already shown on the page, or from the forecast API. The assistant asks the API for all days at once (GET /forecasts) and keeps the answer for 2 minutes.
6. The reply names each day with its date and gives the value in kWh. When several days are asked for, it also names the highest and the lowest day.

If the message names no day, the question goes to the project-question path. If it contains "this day" and a day is selected on the page, the forecast for the selected day is given. If someone wants a forecast but names no day, the assistant asks which day.

## How does the assistant handle a project question?

Messages without a day are answered by the language model using only the project information given to it. If the answer is not in that information, the model should say it does not know. The model must never state a forecast number. At the moment the project information is read from a text file. The plan is to replace this with retrieval-augmented generation (RAG) over several documents.

## What does the assistant API provide?

The assistant has its own FastAPI service with two endpoints:

- GET /health returns the status and the model name.
- POST /chat takes a message of 1 to 500 characters, an optional selected date, and up to 14 days of predictions shown on the page. The endpoint returns the answer.

The service accepts browser requests from http://localhost:5500 and http://127.0.0.1:5500. It reads the forecast API address from the setting `FORECAST_API_URL` (default http://localhost:8000).

## Which files make up the chat assistant?

- `date_parser.py`: the date rules
- `chat.py`: the main logic
- `tools.py`: gets a forecast value from the forecast API
- `api.py`: the assistant API
- `test_dates.py`: a scored list of phrases that checks how well days are found
