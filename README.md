# Sprint 1 Project: Async Document Ingestor Service

Build a production-clean FastAPI microservice that accepts Markdown documents, validates contracts with **Pydantic v2**, splits text deterministically into overlapping chunks, and processes batches concurrently under an `asyncio.Semaphore` limit.

## Setup

```bash
uv sync --dev
uv run pytest -v
uv run ruff check .
```

## Required Implementation

1. **`src/chunker.py`** — Implement `chunk_markdown(text: str, chunk_size: int, chunk_overlap: int) -> list[Chunk]`:
   - Raise `ValueError` if `chunk_size <= 0`, `chunk_overlap < 0`, or `chunk_overlap >= chunk_size`.
   - Return deterministic `Chunk` objects with 0-based `index`, `start_char`, `end_char`, and `text`.
2. **`src/api.py`** — Implement:
   - `GET /health` → `{"status": "ok"}`
   - `POST /ingest` → validates `IngestRequest` (returning HTTP `422` on invalid payloads) and returns `{"doc_id", "chunk_count", "chunks"}`.
   - `POST /ingest/batch` → processes a list of documents concurrently using `asyncio.Semaphore(4)` and explicit per-item timeouts (`asyncio.wait_for`).
3. **`tests/test_ingestor.py`** — Make all automated tests pass locally and on GitHub Actions `CI`.

## How to Complete This Sprint Gate in Ako

1. Fork this template repository on GitHub and clone your fork locally.
2. Implement `src/chunker.py` and `src/api.py`, then verify `uv run pytest -v` and `uv run ruff check .` both pass.
3. Push to `main` and wait for the GitHub Actions **CI** workflow to turn green.
4. Paste your forked repository URL into Ako Sprint 1 and click **Verify CI**.
