# tests/test_ingestion_api.py

from datetime import datetime, timezone
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.ingestion import router
from app.database.connection import get_db


app = FastAPI()
app.include_router(router)


def override_get_db():
    yield None


app.dependency_overrides[get_db] = override_get_db


class FakeIngestionService:
    """Simulates the ingestion service without loading ML models."""

    def __init__(self, db):
        pass

    def ingest_file(
        self,
        file_path,
        chunking_strategy,
        chunk_size,
        chunk_overlap,
    ):
        return SimpleNamespace(
            id="test-document-id",
            filename=file_path.name,
            file_type=file_path.suffix.lower(),
            chunking_strategy=chunking_strategy,
            chunk_count=3,
            status="completed",
            created_at=datetime.now(timezone.utc),
        )

    def close(self):
        pass


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(
        "app.api.ingestion.IngestionService",
        FakeIngestionService,
    )
    monkeypatch.setattr(
        "app.api.ingestion.UPLOAD_DIRECTORY",
        tmp_path,
    )

    with TestClient(app) as test_client:
        yield test_client


def test_upload_txt_success(client):
    response = client.post(
        "/api/v1/ingestion/upload",
        files={
            "file": (
                "interview_guide.txt",
                b"Interview booking information.",
                "text/plain",
            )
        },
        data={
            "chunking_strategy": "fixed",
            "chunk_size": "150",
            "chunk_overlap": "30",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["filename"] == "interview_guide.txt"
    assert data["file_type"] == ".txt"
    assert data["chunking_strategy"] == "fixed"
    assert data["chunk_count"] == 3
    assert data["status"] == "completed"


def test_upload_unsupported_file_type(client):
    response = client.post(
        "/api/v1/ingestion/upload",
        files={
            "file": (
                "document.docx",
                b"Unsupported document",
                "application/octet-stream",
            )
        },
    )

    assert response.status_code == 400
    assert "Only PDF and TXT" in response.json()["detail"]


@pytest.mark.parametrize(
    ("chunk_size", "chunk_overlap"),
    [
        (0, 0),
        (100, -1),
        (100, 100),
    ],
)
def test_upload_invalid_chunk_settings(
    client,
    chunk_size,
    chunk_overlap,
):
    response = client.post(
        "/api/v1/ingestion/upload",
        files={
            "file": (
                "interview_guide.txt",
                b"Some interview information.",
                "text/plain",
            )
        },
        data={
            "chunking_strategy": "fixed",
            "chunk_size": str(chunk_size),
            "chunk_overlap": str(chunk_overlap),
        },
    )

    assert response.status_code == 400
