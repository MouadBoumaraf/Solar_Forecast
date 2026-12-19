# Problems and lessons

Summary: The problems met during the project and how they were solved: the date understanding of the assistant, Docker, and the forecast API.
Last updated: 2026-12-19

## What problems occurred with the data?

- Different timestamp formats: the PVGIS and Open-Meteo files use different formats. Solution: convert all timestamps to UTC datetimes before joining the data.
- Zero output in daylight: some PVGIS records show no output when the sun was above 3° elevation. Solution: treat those days as invalid and remove them. This removed 266 days, about 3.8%.

## Why can the Forecast.Solar comparison be misread?

The API can show the difference between the model and Forecast.Solar. This is a comparison of two forecasts, not of accuracy, because neither one is a measurement. The README states this so the difference is not read as an error.

## What was the problem with the assistant's date understanding, and how was it solved?

Problem: the assistant sometimes failed on phrases such as "after tomorrow", "in 3 days" or slang such as "after tmr". The first version let the small model (llama3.2:3b) choose the date itself, using a date table in the prompt.

What was tried, in order:

1. A numbered calendar in the prompt, with the model picking day numbers. A scored test of 17 phrases gave only 6 correct. The model returned several days for "in 3 days" and often returned nothing.
2. Ready-made date libraries. Two were tested, and both read "after tomorrow" as just tomorrow.
3. Rules for standard English date wording, plus the model only rewriting slang. The first test run gave 16 of 17 correct.

Two further problems were found:

- When asked to rewrite "what data were you trained on", the model answered the question instead. The test still passed because it only checked the days, but on the website the question would have been treated as a forecast question. Solution: a message is a forecast question only if the rules find a day, and a rewrite that is much longer than the original is ignored.
- The model dropped the word "sat" when rewriting "whats sat gonna be like". Solution: the rules understand short weekday names (mon, tue, wed, thu, fri, sat). "sun" is not included because it often means the sun.

## What problems occurred when running the project with Docker?

- Folder name in capital letters: the Docker build failed at `COPY docs/` because the folder was called `Docs`. Windows ignores upper and lower case in folder names, but Docker builds inside Linux, where `Docs` and `docs` are different names. Solution: rename the folder to lowercase `docs`, using `git mv` so that git also records the new name.
- Module not found: the container stopped with `ModuleNotFoundError: No module named 'assistant'`. The import path of the program running inside the container was different from the one used on the local computer, and the `assistant` folder was not available in the image of the forecast API. Solution: make the `assistant` package part of the image, make sure `.dockerignore` does not exclude it, and set the Python path correctly.
- Model not found: the document search stopped with the error `model 'nomic-embed-text' not found`. The embedding model had not been downloaded. Solution: `ollama pull nomic-embed-text`.

<!-- TODO (author): describe in your own words how the module-not-found problem was finally solved -->

## What problems occurred in the forecast API and the web page?

- Cache setting in the wrong place: the line `CACHE_TTL = 600` was indented inside a function. The first request worked, and the second request crashed with the error `name 'CACHE_TTL' is not defined`. Solution: define the setting at the top of the file.
- Old endpoint still called: after the API changed from `/forecast?date=...` to `/forecasts?days=7`, the log showed errors 404 for the old address, because the web page still requested every day separately. Solution: the page makes one request to `/forecasts?days=7`. A temporary log line that shows which program sends each request helped to find the caller.
- Different definition of today: the API used the UTC date, and the assistant used the Vienna date. For one or two hours around midnight they disagree. Solution: the API uses the Europe/Vienna timezone.

## What lessons were learned?

- Small language models are weak at date arithmetic. Let code do exact work and let the model handle only the language.
- Measure with a scored test list instead of trying a few messages by hand. The first approach looked reasonable but scored 6 of 17.
- Do not trust a small model's own judgement of the type of question. The "is this a forecast question" flag from the model was unreliable.
- A test that checks only part of the output can hide a bug.
- Windows and Linux treat folder names differently. Use lowercase names for folders that are used in Docker.
- Test the project in the same environment where it will run. A program that works on the local computer can fail in a container because of paths, ignored files or missing models.
- Log who sends each request. This finds old callers quickly.
- Test a feature twice. The cache setting worked on the first request and failed on the second.
