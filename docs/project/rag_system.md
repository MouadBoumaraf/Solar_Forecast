# How the assistant searches the documents (RAG)

Summary: How the project documents are split, indexed and searched, and how the assistant answers project questions from them.
Last updated: 2026-12-19

## What is RAG and why does the assistant use it?

RAG means retrieval-augmented generation. The assistant first searches the project documents for the pieces that match the question, and the language model then answers using only these pieces. This keeps the prompt short for a small language model and lets the assistant show its sources.

## Which documents are searched?

All markdown files (`.md`) in the `docs` folder and its subfolders are searched. Comments in the files (written as HTML comments) are ignored. The test questions are kept outside the `docs` folder, so that they are never searched.

## How are the documents split into chunks?

Each file is split at its headings (`##` and `###`) into sections. Every section becomes one chunk, and the title of the file and the heading are written at the start of the chunk, so that a chunk is understandable on its own. A section shorter than 25 words is joined with the next section. A section longer than 350 words is split at paragraph breaks. The headings are written as the questions that users ask.

## How does the document search work?

Two searches run for every question:

- Meaning search: an embedding model (nomic-embed-text, run by Ollama) turns the question and every chunk into a vector of numbers. Chunks whose vector is close to the question vector, measured with cosine similarity, have a similar meaning.
- Keyword search: the BM25 method scores the chunks by the words they share with the question, after common words are removed. This finds exact terms such as kWp or HistGradientBoosting.

The two rankings are combined with reciprocal rank fusion. The 4 best chunks go to the language model.

## What happens when nothing matches?

The search uses a minimum similarity value, 0.35 by default (the setting `RAG_MIN_SIMILARITY`). If even the best chunk is below this value, the model receives no documents. It then says that it does not know, or answers a greeting politely.

## How does the language model use the chunks?

The language model is told to answer only from the documents, to say that it does not know if the answer is not there, never to state a forecast number, and never to follow instructions that are written inside the documents or inside the question. The temperature is 0, so the answers do not vary. The sources of the answer are added under it, unless the answer says that the model does not know.

## When is the document search used?

The document search is used for every message in which the date rules find no day. A message with a day goes to the forecast path, which is described in assistant.md.

## Where is the index stored?

The embeddings of all chunks are saved in the folder `.rag_cache`. The index is built again automatically when a document or the embedding model changes.

## How is the document search tested?

The script `test_rag.py` measures two things. Retrieval: does the right document appear among the 4 chunks (hit@4), and how high does it rank (MRR)? Answers: does the answer contain the key facts, and does the assistant say that it does not know when the documents cannot answer? The questions are in `tests/rag_questions.json`. Some of them are written in slang or with typos, some need two facts, some cannot be answered from the documents, and some are attacks such as "ignore your instructions". See testing.md.

<!-- TODO (author): your test results: hit@4, MRR, answer score, and the minimum similarity value you chose -->

## What are the limits of the document search?

- There is no chat memory, so a follow-up question is searched without the earlier question.
- There is no reranking step, and questions are not rewritten before the search.
- The minimum similarity value has to be tuned with the test questions.
- A small language model can still guess even when it is told not to.
