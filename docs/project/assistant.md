# The chat assistant

Summary: How the chat assistant understands questions, finds the day, gets the forecast and answers project questions.
Last updated: 2026-12-19

## What does the chat assistant do?

The assistant answers two kinds of questions: forecast questions ("what is the forecast for after tomorrow?") and questions about the project. The assistant runs locally with Ollama. The default chat model is llama3.2:3b, and the model can be changed with the setting `OLLAMA_MODEL`.

## Where does the assistant run?

The assistant is a FastAPI router in the `assistant` package. The main API (`api/main.py`) includes this router, so the forecast API and the assistant run as one application. The web page sends the chat messages to it.

## Why does the language model not calculate dates?

A small language model is unreliable at date arithmetic. So the work is split. Python finds the day and calculates the date. The language model only cleans up the wording, for example slang and typos. Python also writes the numbers into the answer, so the model cannot change or invent a forecast value. The reasons are described in decisions.md.

## How does the assistant handle a forecast question?

1. The code looks for a day in the message, using rules for standard English date wording: today, tomorrow, the day after tomorrow, in 3 days, 2 days from now, in a week, next 3 days, this weekend, weekday names and short weekday names such as fri and sat.
2. The language model rewrites the message in standard English, for example turning "tmrw" into "tomorrow". The rules then read the rewritten version too. The rewrite is only used if it finds everything the original found, and it is ignored if it is much longer than the original, which means the model answered instead of rewriting.
3. Python converts the day numbers to dates using the Europe/Vienna timezone.
4. Only dates from tomorrow up to 7 days ahead are accepted. For other dates the assistant says which dates it can forecast. There is no forecast for today.
5. The value comes from the predictions already shown on the page, or from the forecast API. The assistant asks the API for all days at once (GET /forecasts) and keeps the answer for 2 minutes.
6. The reply names each day with its date and gives the value in kWh. When several days are asked for, it also names the highest and the lowest day.

If the message names no day, the question goes to the project-question path. If it contains "this day" and a day is selected on the page, the forecast for the selected day is given.

## How does the assistant handle a project question?

A message without a day is a project question. The assistant searches the markdown documents in the `docs` folder, takes the best matching pieces and gives them to the language model. The model must answer only from these pieces and say that it does not know if the answer is not there. It must never state a forecast number. If someone wants a forecast but names no day, the assistant asks which day. The sources of the answer are shown under it. The search is described in rag_system.md.

## Does the assistant remember earlier messages?

No. The assistant has no memory of the conversation. Every message is answered on its own, so a follow-up question such as "and the day after that?" does not work.

## Does the assistant remember earlier messages?

No. The assistant has no memory of the conversation. Every message is answered on its own, so a follow-up question such as "and the day after that?" does not work.

## What does the chat endpoint accept?

The chat endpoint takes a message of 1 to 500 characters, an optional selected date, and up to 14 days of predictions shown on the page. It returns the answer as text. The assistant reads the forecast API address from the setting `FORECAST_API_URL` (default http://localhost:8000).

## Which files make up the chat assistant?

- `date_parser.py`: the date rules
- `chat.py`: the main logic
- `rag.py`: the document search
- `tools.py`: gets a forecast value from the forecast API
- `api.py`: the FastAPI router with the chat endpoint
- `test_dates.py`: a scored list of phrases that checks how well days are found
- `test_rag.py`: measures the document search and the answers
