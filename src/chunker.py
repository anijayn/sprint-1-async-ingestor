from pydantic import BaseModel, Field


class Chunk(BaseModel):
    index: int = Field(ge=0)
    start_char: int = Field(ge=0)
    end_char: int = Field(gt=0)
    text: str = Field(min_length=1)


def chunk_markdown(text: str, chunk_size: int = 500, chunk_overlap: int = 50) -> list[Chunk]:
    """Split text into deterministic overlapping chunks.

    Requirements:
    - Raise ValueError if chunk_size <= 0, chunk_overlap < 0, or chunk_overlap >= chunk_size.
    - Return an empty list if text.strip() is empty.
    - Advance by (chunk_size - chunk_overlap) characters and stop once end_char reaches len(text).
    """
    raise NotImplementedError("Implement chunk_markdown for Sprint 1.")
