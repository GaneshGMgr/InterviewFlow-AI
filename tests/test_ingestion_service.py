# tests/test_ingestion_service.py


from types import SimpleNamespace

import pytest

from app.services.ingestion_service import IngestionService


class FakeRepository:
    """Simulate database operations without a real database."""

    def __init__(self, db):
        self.document = None
        self.status_updates = []

    def create(self, document):
        self.document = document
        return document

    def update_processing(
        self,
        document_id,
        chunk_count,
        status,
    ):
        self.document.chunk_count = chunk_count
        self.document.status = status

        self.status_updates.append(status)

        return self.document


class FakeProcessor:
    """Return sample text without reading a real document."""

    def extract_text(self, path):
        return "This is sample interview information."


class FakeEmbeddingService:
    """Return sample embeddings without loading an ML model."""

    def embed_documents(self, chunks):
        return [[0.1] * 768 for _ in chunks]


class FakeVectorStore:
    """Simulate Qdrant operations."""

    def __init__(self):
        self.deleted_documents = []
        self.stored_documents = []
        self.fail_on_store = False

    def store_chunks(
        self,
        document_id,
        source,
        chunks,
        embeddings,
    ):
        self.stored_documents.append(document_id)

        if self.fail_on_store:
            raise RuntimeError("Qdrant storage failed.")

        return len(chunks)

    def delete_document(self, document_id):
        self.deleted_documents.append(document_id)

    def close(self):
        pass


@pytest.fixture
def ingestion_service(monkeypatch):
    """Create the service with fake dependencies."""

    repository = FakeRepository(db=None)
    vector_store = FakeVectorStore()

    monkeypatch.setattr(
        "app.services.ingestion_service.DocumentRepository",
        lambda db: repository,
    )

    monkeypatch.setattr(
        "app.services.ingestion_service.DocumentProcessor",
        FakeProcessor,
    )

    monkeypatch.setattr(
        "app.services.ingestion_service.get_embedding_service",
        lambda: FakeEmbeddingService(),
    )

    monkeypatch.setattr(
        "app.services.ingestion_service.QdrantVectorStore",
        lambda: vector_store,
    )

    service = IngestionService(db=None)

    return SimpleNamespace(
        service=service,
        repository=repository,
        vector_store=vector_store,
    )


def test_ingest_file_success(ingestion_service, tmp_path):
    """Successful ingestion should complete the document."""

    file_path = tmp_path / "interview_guide.txt"
    file_path.write_text("Sample interview information.")

    document = ingestion_service.service.ingest_file(
        file_path=file_path,
        chunking_strategy="fixed",
        chunk_size=150,
        chunk_overlap=30,
    )

    assert document.filename == "interview_guide.txt"
    assert document.status == "completed"
    assert document.chunk_count > 0

    assert len(
        ingestion_service.vector_store.stored_documents
    ) == 1

    assert ingestion_service.vector_store.deleted_documents == []


def test_ingest_file_failure_cleans_up_vectors(
    ingestion_service,
    tmp_path,
):
    """Failed Qdrant storage should trigger vector cleanup."""

    ingestion_service.vector_store.fail_on_store = True

    file_path = tmp_path / "interview_guide.txt"
    file_path.write_text("Sample interview information.")

    with pytest.raises(
        RuntimeError,
        match="Qdrant storage failed.",
    ):
        ingestion_service.service.ingest_file(
            file_path=file_path,
            chunking_strategy="fixed",
        )

    assert ingestion_service.repository.document.status == "failed"
    assert ingestion_service.repository.document.chunk_count == 0

    assert len(
        ingestion_service.vector_store.deleted_documents
    ) == 1

    assert ingestion_service.repository.status_updates == ["failed"]
