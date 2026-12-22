# scripts/test_full_ingestion.py


from pathlib import Path

from app.database.connection import SessionLocal
from app.database.repository import DocumentRepository
from app.services.ingestion_service import IngestionService


def main() -> None:
    # 1. Locate an existing test document.
    file_path = Path("data/uploads/interview_guide.txt")

    if not file_path.exists():
        raise FileNotFoundError(
            f"Test document not found: {file_path}"
        )

    # 2. Open a real SQLite database session.
    db = SessionLocal()

    service = None
    document_id = None

    try:
        # 3. Initialize the actual ingestion service.
        service = IngestionService(db)

        print("Starting full document ingestion...")

        # 4. Run the complete ingestion pipeline.
        document = service.ingest_file(
            file_path=file_path,
            chunking_strategy="recursive",
            chunk_size=150,
            chunk_overlap=30,
        )

        document_id = document.id

        print("\nIngestion completed!")

        # 5. Display the document metadata.
        print("\nDocument information:")
        print("ID:", document.id)
        print("Filename:", document.filename)
        print("File type:", document.file_type)
        print("Chunking strategy:", document.chunking_strategy)
        print("Chunk count:", document.chunk_count)
        print("Status:", document.status)

        # 6. Verify the actual SQLite record.
        repository = DocumentRepository(db)
        saved_document = repository.get_by_id(document.id)

        assert saved_document is not None
        assert saved_document.status == "completed"
        assert saved_document.chunk_count > 0

        print("\nSQLite record verified!")

        # 7. Verify vectors exist in Qdrant.
        query_embedding = service.embedding_service.embed_query(
            "What information is needed to book an interview?"
        )

        results = service.vector_store.search(
            query_embedding=query_embedding,
            limit=10,
        )

        matching_results = [
            result
            for result in results
            if result["payload"]["document_id"] == document.id
        ]

        print("Matching Qdrant chunks:", len(matching_results))

        assert len(matching_results) > 0

        print("\nFull ingestion integration test passed!")

    finally:
        if service is not None:
            service.close()

        db.close()


if __name__ == "__main__":
    main()
