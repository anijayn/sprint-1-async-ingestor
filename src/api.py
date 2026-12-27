import asyncio
from typing import Awaitable, Callable, TypeVar

from fastapi import FastAPI
from pydantic import BaseModel, Field, model_validator

from src.chunker import Chunk, chunk_markdown

T = TypeVar("T")
R = TypeVar("R")

app = FastAPI(title="Ako Sprint 1 — Async Document Ingestor")


class IngestRequest(BaseModel):
    doc_id: str = Field(min_length=1, max_length=120)
    markdown: str = Field(min_length=1)
    chunk_size: int = Field(default=500, ge=50, le=4000)
    chunk_overlap: int = Field(default=50, ge=0, le=1000)

    @model_validator(mode="after")
    def validate_overlap(self) -> "IngestRequest":
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError("chunk_overlap must be strictly less than chunk_size")
        return self


class IngestResponse(BaseModel):
    doc_id: str
    chunk_count: int
    chunks: list[Chunk]


class BatchIngestRequest(BaseModel):
    documents: list[IngestRequest] = Field(min_length=1)


async def map_bounded(
    items: list[T],
    worker: Callable[[T], Awaitable[R]],
    max_concurrency: int = 4,
    timeout_seconds: float = 10.0,
) -> list[R]:
    """Run async workers over items with bounded concurrency and per-item timeout."""
    raise NotImplementedError("Implement map_bounded using asyncio.Semaphore and asyncio.wait_for.")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ingest", response_model=IngestResponse)
async def ingest_document(payload: IngestRequest) -> IngestResponse:
    chunks = chunk_markdown(
        payload.markdown,
        chunk_size=payload.chunk_size,
        chunk_overlap=payload.chunk_overlap,
    )
    return IngestResponse(doc_id=payload.doc_id, chunk_count=len(chunks), chunks=chunks)


@app.post("/ingest/batch", response_model=list[IngestResponse])
async def ingest_batch(payload: BatchIngestRequest) -> list[IngestResponse]:
    async def _process(doc: IngestRequest) -> IngestResponse:
        return await ingest_document(doc)

    return await map_bounded(payload.documents, _process, max_concurrency=4)
