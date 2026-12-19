# Running the project

Summary: How to start, stop and update the whole Solar Forecast project with Docker Compose.
Last updated: 2026-12-19

## How do I run the whole project?

The project runs with Docker Compose. Docker Desktop must be installed and running. From the project folder, run:

```
docker compose up --build
```

The forecast API and its interactive documentation are then available at http://localhost:8000/docs.

<!-- TODO (author): the address of the web page, the other services in docker-compose.yml, and whether start.bat and stop.bat exist -->

## What happens on the first start?

The language models must be available in Ollama: the chat model (llama3.2:3b by default) and the embedding model (nomic-embed-text). The first download takes several minutes. The assistant indexes the documents once, and keeps the index until a document or the embedding model changes.

<!-- TODO (author): does docker compose download the models automatically? -->

## How do I stop the project?

Run `docker compose down` in the project folder.

## How do I use a different language model?

Set the model name before starting, for example in PowerShell: `$env:OLLAMA_MODEL="qwen2.5:7b"`, and then run `docker compose up --build`. The model must be available in Ollama.

## How do I update the project after changing the code or the documents?

Run `docker compose up --build` again. Changed documents are indexed again automatically.

## How do I run the project without Docker?

Start the application from the project folder with `py -m uvicorn api.main:app --port 8000`, with Ollama running on the same computer. Serve the `web` folder, for example with the Live Server extension of VS Code.

## What should I check when something does not work?

- Docker Desktop must be running.
- Ports that are already used by programs started by hand must be freed.
- On Windows, folder names are not case-sensitive, but in Docker they are. The folder must be called `docs`, not `Docs`.
- If a model is reported as not found, download it with `ollama pull`, for example `ollama pull nomic-embed-text`.
- Use `docker compose logs` to see the error messages of the services.
