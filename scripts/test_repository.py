# scripts/test_repository.py

from uuid import uuid4

from app.database.connection import SessionLocal, init_db
from app.database.models import Document
from app.database.repository import DocumentRepository


def main() -> None:
    init_db()

    db = SessionLocal()
    repository = DocumentRepository(db)

    document_id = str(uuid4())

    try:
        # 1. Create a document record
        document = Document(
            id=document_id,
            filename="interview_guide.txt",
            file_type=".txt",
            chunking_strategy="recursive",
            chunk_count=0,
            status="processing",
        )

        saved_document = repository.create(document)

        print("Document saved:")
        print("ID:", saved_document.id)
        print("Filename:", saved_document.filename)
        print("Status:", saved_document.status)

        # 2. Retrieve the document
        retrieved = repository.get_by_id(document_id)

        print("\nDocument retrieved:")
        print("Filename:", retrieved.filename)

        # 3. Update processing information
        updated = repository.update_processing(
            document_id=document_id,
            chunk_count=3,
            status="completed",
        )

        print("\nDocument updated:")
        print("Chunk count:", updated.chunk_count)
        print("Status:", updated.status)

        # 4. List all documents
        documents = repository.get_all()

        print("\nTotal documents:", len(documents))

    finally:
        db.close()


if __name__ == "__main__":
    main()
