FROM python:3.14-slim

# /app is on the Python path, so "from assistant.chat import ..." works.
# /app/assistant is on it too, so plain imports like "from tools import ..." also work.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app:/app/assistant

WORKDIR /app

# Install the dependencies first, so Docker can reuse this layer when only the code changes
COPY assistant/requirements.txt assistant/requirements.txt
RUN pip install --no-cache-dir -r assistant/requirements.txt

# The code lives in /app/assistant and the documents in /app/docs (rag.py looks for ../docs)
COPY assistant/ /app/assistant/
COPY docs/ /app/docs/

# Do not run as root
RUN useradd --create-home appuser \
    && mkdir -p /app/assistant/.rag_cache \
    && chown -R appuser /app
USER appuser

EXPOSE 8001
CMD ["uvicorn", "assistant.api:app", "--host", "0.0.0.0", "--port", "8001"]