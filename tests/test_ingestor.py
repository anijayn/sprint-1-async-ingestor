import asyncio

import pytest
from fastapi.testclient import TestClient

from src.api import app, map_bounded
from src.chunker import chunk_markdown

client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chunk_markdown_overlap_validation() -> None:
    with pytest.raises(ValueError):
        chunk_markdown("hello world", chunk_size=100, chunk_overlap=100)
    with pytest.raises(ValueError):
        chunk_markdown("hello world", chunk_size=100, chunk_overlap=-5)


def test_chunk_markdown_deterministic_slices() -> None:
    text = "A" * 120 + "B" * 120
    chunks = chunk_markdown(text, chunk_size=100, chunk_overlap=20)
    assert len(chunks) >= 3
    assert chunks[0].index == 0
    assert chunks[0].start_char == 0
    assert chunks[0].end_char == 100
    assert chunks[1].start_char == 80
    assert chunks[-1].end_char == len(text)


def test_ingest_endpoint_validation_and_success() -> None:
    bad = client.post(
        "/ingest",
        json={"doc_id": "doc-1", "markdown": "hello", "chunk_size": 100, "chunk_overlap": 100},
    )
    assert bad.status_code == 422

    ok = client.post(
        "/ingest",
        json={"doc_id": "doc-1", "markdown": "Hello Ako! " * 30, "chunk_size": 100, "chunk_overlap": 20},
    )
    assert ok.status_code == 200
    body = ok.json()
    assert body["doc_id"] == "doc-1"
    assert body["chunk_count"] == len(body["chunks"])
    assert body["chunk_count"] >= 3


@pytest.mark.asyncio
async def test_map_bounded_enforces_max_concurrency() -> None:
    in_flight = 0
    peak = 0

    async def worker(x: int) -> int:
        nonlocal in_flight, peak
        in_flight += 1
        peak = max(peak, in_flight)
        await asyncio.sleep(0.02)
        in_flight -= 1
        return x * 2

    results = await map_bounded(list(range(12)), worker, max_concurrency=4)
    assert results == [x * 2 for x in range(12)]
    assert peak <= 4
