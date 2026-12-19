"""RAG for the Solar Forecast assistant.

Steps: load the .md documents -> split them into chunks -> embed the chunks (once, cached)
-> for each question find the best chunks with vector search + keyword search.
"""
import hashlib
import json
import math
import os
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

import ollama

EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
DOCS_DIR = Path(os.getenv("RAG_DOCS_DIR", Path(__file__).resolve().parent.parent / "docs"))
CACHE_FILE = Path(__file__).resolve().parent / ".rag_cache" / "index.json"

TOP_K = 4                 # how many chunks the model gets
MIN_SIMILARITY = float(os.getenv("RAG_MIN_SIMILARITY", "0.35"))  # tune this with test_rag.py
MAX_WORDS = 350           # longer sections are split
MIN_WORDS = 25            # shorter sections are joined with the next one
RRF_K = 60                # constant of reciprocal rank fusion

STOPWORDS = set(
    "a an the is are was were be of to in on at and or for with what how why when which who "
    "do does did it this that you your i me my there their can".split()
)


@dataclass
class Chunk:
    source: str    # file name, shown to the user as the source
    heading: str   # section path inside the file
    text: str      # what the language model reads


@dataclass
class Result:
    chunk: Chunk
    similarity: float   # vector search score (cosine, -1..1)
    keyword: float      # keyword search score (BM25)


# ---------- 1. Load and split the documents ----------

def words(text: str) -> int:
    return len(text.split())


def split_document(path: Path) -> list[Chunk]:
    """One chunk per section. Headings are kept so that each chunk stands alone."""
    text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    title, h2, h3, in_code = path.stem, "", "", False
    sections, heading, body = [], path.stem, []

    def flush():
        content = "\n".join(body).strip()
        if content:
            sections.append((heading, content))
        body.clear()

    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and line.startswith("# "):
            title = line[2:].strip()
            heading = title
        elif not in_code and line.startswith("## "):
            flush()
            h2, h3 = line[3:].strip(), ""
            heading = h2
        elif not in_code and line.startswith("### "):
            flush()
            h3 = line[4:].strip()
            heading = f"{h2} > {h3}"
        else:
            body.append(line)
    flush()

    # Join very short sections with the next one (a heading alone says too little)
    merged, carry = [], ""
    for i, (heading, content) in enumerate(sections):
        content = f"{carry}\n\n{content}".strip() if carry else content
        carry = ""
        if words(content) < MIN_WORDS and i < len(sections) - 1:
            carry = f"{heading}\n{content}"
            continue
        merged.append((heading, content))

    chunks = []
    for heading, content in merged:
        for part in split_long(content):
            chunks.append(Chunk(path.name, heading, f"{title} > {heading}\n\n{part}"))
    return chunks


def split_long(content: str) -> list[str]:
    if words(content) <= MAX_WORDS:
        return [content]
    parts, current = [], []
    for paragraph in content.split("\n\n"):
        if current and words("\n\n".join(current + [paragraph])) > MAX_WORDS:
            parts.append("\n\n".join(current))
            current = []
        current.append(paragraph)
    parts.append("\n\n".join(current))
    return parts


def build_chunks() -> list[Chunk]:
    chunks = []
    for path in sorted(DOCS_DIR.rglob("*.md")):
        chunks += split_document(path)
    return chunks


# ---------- 2. Embeddings (meaning search) ----------

def normalize(vector: list[float]) -> list[float]:
    length = math.sqrt(sum(x * x for x in vector)) or 1.0
    return [x / length for x in vector]


def with_prefix(text: str, kind: str) -> str:
    # nomic-embed-text works better when it is told what the text is for
    if "nomic" in EMBED_MODEL:
        return ("search_query: " if kind == "query" else "search_document: ") + text
    return text


def embed(texts: list[str], kind: str) -> list[list[float]]:
    vectors = []
    for i in range(0, len(texts), 16):
        batch = [with_prefix(t, kind) for t in texts[i:i + 16]]
        vectors += [normalize(v) for v in ollama.embed(model=EMBED_MODEL, input=batch).embeddings]
    return vectors


# ---------- 3. Keyword search (BM25) ----------

def stem(word: str) -> str:
    """Cut common endings, so that cache, caches, cached and caching count as the same word."""
    for suffix in ("ing", "ed", "es", "s", "e"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)]
    return word


def tokens(text: str) -> list[str]:
    return [stem(t) for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


class BM25:
    def __init__(self, documents: list[str], k1: float = 1.5, b: float = 0.75):
        self.k1, self.b = k1, b
        self.counts = [Counter(tokens(d)) for d in documents]
        self.lengths = [sum(c.values()) for c in self.counts]
        self.average = sum(self.lengths) / len(self.lengths)
        frequency = Counter(t for c in self.counts for t in c)
        n = len(documents)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in frequency.items()}

    def scores(self, query: str) -> list[float]:
        result = []
        for counts, length in zip(self.counts, self.lengths):
            score = 0.0
            for t in set(tokens(query)):
                if t in counts:
                    tf = counts[t]
                    score += self.idf[t] * tf * (self.k1 + 1) / (
                        tf + self.k1 * (1 - self.b + self.b * length / self.average))
            result.append(score)
        return result


# ---------- 4. The index (built once, cached on disk) ----------

class Index:
    def __init__(self, chunks, vectors):
        self.chunks, self.vectors = chunks, vectors
        self.bm25 = BM25([c.text for c in chunks])


_index: Optional[Index] = None


def load_index(embedder: Callable = embed) -> Index:
    global _index
    if _index is not None:
        return _index
    chunks = build_chunks()
    if not chunks:
        raise RuntimeError(f"No .md documents found in {DOCS_DIR}")
    signature = hashlib.sha256(
        (EMBED_MODEL + "\n" + "\n".join(c.text for c in chunks)).encode("utf-8")).hexdigest()

    vectors = None
    if CACHE_FILE.exists():
        cached = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        if cached.get("signature") == signature:
            vectors = cached["vectors"]
    if vectors is None:  # the documents or the embedding model changed
        print(f"Indexing {len(chunks)} chunks from {DOCS_DIR} ...")
        vectors = embedder([c.text for c in chunks], "document")
        CACHE_FILE.parent.mkdir(exist_ok=True)
        CACHE_FILE.write_text(json.dumps({"signature": signature, "vectors": vectors}), encoding="utf-8")
    _index = Index(chunks, vectors)
    return _index


# ---------- 5. Retrieval ----------

def retrieve(question: str, k: int = TOP_K, gate: bool = True, embedder: Callable = embed):
    """Return (best chunks, best similarity).

    Vector search finds chunks with the same meaning, keyword search finds exact terms
    (kWp, HistGradientBoosting). Both rankings are combined with reciprocal rank fusion.
    With gate=True, nothing is returned if even the best chunk is not similar enough.
    """
    index = load_index(embedder)
    query = embedder([question], "query")[0]
    similarity = [sum(a * b for a, b in zip(query, v)) for v in index.vectors]
    keyword = index.bm25.scores(question)
    best = max(similarity)
    if gate and best < MIN_SIMILARITY:
        return [], best

    def ranks(scores):
        order = sorted(range(len(scores)), key=lambda i: -scores[i])
        return {i: r for r, i in enumerate(order)}

    by_meaning, by_keyword = ranks(similarity), ranks(keyword)
    fused = {
        i: 1 / (RRF_K + by_meaning[i]) + (1 / (RRF_K + by_keyword[i]) if keyword[i] > 0 else 0)
        for i in range(len(index.chunks))
    }
    top = sorted(fused, key=fused.get, reverse=True)[:k]
    return [Result(index.chunks[i], similarity[i], keyword[i]) for i in top], best


if __name__ == "__main__":
    # Look at what is retrieved:  py rag.py "why was HistGradientBoosting selected?"
    question = " ".join(sys.argv[1:]) or "What is the goal of the project?"
    results, best = retrieve(question, gate=False)
    print(f"best similarity {best:.2f} (limit {MIN_SIMILARITY})")
    for r in results:
        print(f"- {r.chunk.source} > {r.chunk.heading}  similarity {r.similarity:.2f}  keyword {r.keyword:.1f}")
