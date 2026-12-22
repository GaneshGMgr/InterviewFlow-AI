# app/schemas/ingestion.py

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


ChunkingStrategy = Literal["fixed", "recursive"]


class IngestionResponse(BaseModel):
    """Response returned after a document is ingested."""

    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    file_type: str
    chunking_strategy: ChunkingStrategy
    chunk_count: int
    status: str
    created_at: datetime
