# Testing

Summary: Which tests exist in the project, how to run them, and what they measure.
Last updated: 2026-12-19

## Which tests does the project have?

Two scripts in the `assistant` folder measure the chat assistant. Both need Ollama to be running.

- `test_dates.py` checks how well the assistant finds the day in a question.
- `test_rag.py` checks the document search and the answers about the project.

## How well does the assistant find the day in a question?

The script `test_dates.py` sends 17 phrases such as "the day after tmrw?", "in 3 days" or "whats sat gonna be like" through the day-finding code and compares the days with the correct days. Run it with `py test_dates.py`.

The first version, with a numbered calendar in the prompt, passed 6 of 17 phrases. The final version, with date rules and a model that only rewrites slang, passed 16 of 17 phrases in its first run. The failing phrase, "whats sat gonna be like", was fixed afterwards by teaching the rules the short weekday names.

## How well does the assistant answer project questions?

The script `test_rag.py` uses the questions in `tests/rag_questions.json`. Every question has the document that should answer it and the key facts the answer must contain. Questions with `"source": null` cannot be answered from the documents, and the assistant must say that it does not know. Run `py test_rag.py` to test only the search, and `py test_rag.py --answers` to test the answers as well.

The search metrics are hit@4, the share of questions for which the right document is among the 4 chunks found, and MRR, which shows how high the right document ranks. The script also prints the lowest similarity of answerable questions and the highest similarity of questions that cannot be answered, which helps to choose the minimum similarity value.

<!-- TODO (author): your test results -->

## What do the tests not cover?

The answer test checks that key facts are present, but not that wrong numbers are absent. The date test checks the days only. There is no automated test of the whole web page.
