# scripts/test_ingestion_service.py

from app.database.connection import SessionLocal, init_db
from app.services.ingestion_service import IngestionService


def main() -> None:
    init_db()

    db = SessionLocal()
    ingestion_service = IngestionService(db)

    try:
        result = ingestion_service.ingest_file(
            file_path="data/uploads/interview_guide.txt",
            chunking_strategy="recursive",
            chunk_size=150,
            chunk_overlap=30,
        )

        print("\n========== INGESTION RESULT ==========")
        print("Document ID:", result.id)
        print("Filename:", result.filename)
        print("File type:", result.file_type)
        print("Chunking strategy:", result.chunking_strategy)
        print("Number of chunks:", result.chunk_count)
        print("Status:", result.status)

    finally:
        ingestion_service.close()
        db.close()


if __name__ == "__main__":
    main()
