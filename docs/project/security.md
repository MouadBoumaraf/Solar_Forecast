# Security

Summary: Which protections the application has and which ones are still missing.
Last updated: 2026-12-19

## Which protections does the application have?

- Input limits: a chat message has 1 to 500 characters, and at most 14 days of page predictions are accepted.
- Browser access: the API only accepts requests from the web page addresses http://localhost:5500 and http://127.0.0.1:5500 (CORS).
- Forecast numbers are never written by the language model. The code writes them into the answer.
- The prompt of the assistant tells the model to answer only from the documents, never to state a forecast number, and never to follow instructions that are written inside the documents or inside the question.
- The assistant uses only the project documents, which the author controls, and a local model. No question is sent to an outside service.
- The web page shows text from the assistant as plain text, not as HTML.

## What is not protected yet?

- There is no login and no rate limit.
- Protection against prompt injection depends on the instruction to the model. A small model can still follow instructions that it should ignore. The test questions contain a few attacks, and further tests are planned.
- The answers of the model are not filtered.

<!-- TODO (author): any other protection you added, for example in the Docker image -->
