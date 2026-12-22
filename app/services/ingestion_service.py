# app/services/ingestion_service.py

from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from app.database.models import Document
from app.database.repository import DocumentRepository
from app.rag.chunking import DocumentChunker
from app.rag.document_processor import DocumentProcessor
from app.rag.embeddings import get_embedding_service
from app.rag.vector_store import QdrantVectorStore


class IngestionService:
    """Coordinate document processing, embedding, and storage."""

    def __init__(self, db: Session) -> None:
        self.repository = DocumentRepository(db)
        self.processor = DocumentProcessor()
        self.embedding_service = get_embedding_service()
        self.vector_store = QdrantVectorStore()

    def ingest_file(
        self,
        file_path: str | Path,
        chunking_strategy: str = "recursive",
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ) -> Document:
        """Process a document and store its chunks and metadata."""

        path = Path(file_path)

        if chunking_strategy not in {"fixed", "recursive"}:
            raise ValueError(
                "Chunking strategy must be 'fixed' or 'recursive'."
            )

        document_id = str(uuid4())

        # 1. Create an initial database record.
        document = Document(
            id=document_id,
            filename=path.name,
            file_type=path.suffix.lower(),
            chunking_strategy=chunking_strategy,
            chunk_count=0,
            status="processing",
        )

        self.repository.create(document)

        try:
            # 2. Extract text from the uploaded document.
            text = self.processor.extract_text(path)

            # 3. Split the text using the selected strategy.
            chunker = DocumentChunker(
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap,
            )

            if chunking_strategy == "fixed":
                chunks = chunker.fixed_size_chunking(text)
            else:
                chunks = chunker.recursive_chunking(text)

            if not chunks:
                raise ValueError("No document chunks were generated.")

            # 4. Generate embeddings for the chunks.
            embeddings = self.embedding_service.embed_documents(chunks)

            # 5. Store vectors and their metadata in Qdrant.
            self.vector_store.store_chunks(
                document_id=document_id,
                source=path.name,
                chunks=chunks,
                embeddings=embeddings,
            )

            # 6. Mark the database record as completed.
            updated_document = self.repository.update_processing(
                document_id=document_id,
                chunk_count=len(chunks),
                status="completed",
            )

            if updated_document is None:
                raise RuntimeError("Document record could not be updated.")

            return updated_document

        except Exception:
            # Remove any vectors stored before the failure.
            try:
                self.vector_store.delete_document(document_id)
            except Exception:
                pass

            # Record the failure so the document isn't left processing.
            self.repository.update_processing(
                document_id=document_id,
                chunk_count=0,
                status="failed",
            )

            raise

    def close(self) -> None:
        """Close the vector database connection."""

        self.vector_store.close()
