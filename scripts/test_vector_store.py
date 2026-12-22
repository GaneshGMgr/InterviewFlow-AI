# scripts\test_vector_store.py

from app.rag.document_processor import DocumentProcessor
from app.rag.chunking import DocumentChunker
from app.rag.embeddings import EmbeddingService
from app.rag.vector_store import QdrantVectorStore


def main() -> None:
    # 1. Extract document text
    processor = DocumentProcessor()
    file_path = "data/uploads/interview_guide.txt"

    text = processor.extract_text(file_path)

    # 2. Split text into chunks
    chunker = DocumentChunker(
        chunk_size=150,
        chunk_overlap=30,
    )

    chunks = chunker.recursive_chunking(text)

    print("Number of chunks:", len(chunks))

    # 3. Generate embeddings
    print("\nLoading embedding model...")
    embedding_service = EmbeddingService()

    embeddings = embedding_service.embed_documents(chunks)

    print("Generated embeddings:", len(embeddings))

    # 4. Store embeddings in Qdrant
    vector_store = QdrantVectorStore()

    try:
        stored_count = vector_store.store_chunks(
            document_id="interview-guide-001",
            source=file_path,
            chunks=chunks,
            embeddings=embeddings,
        )

        print("\nChunks stored in Qdrant:", stored_count)

        # 5. Search using a question
        question = "What information is needed to book an interview?"

        query_embedding = embedding_service.embed_query(question)

        results = vector_store.search(
            query_embedding=query_embedding,
            limit=3,
        )

        print("\n========== SEARCH RESULTS ==========")

        for index, result in enumerate(results, start=1):
            payload = result["payload"]

            print(f"\nResult {index}")
            print("Score:", result["score"])
            print("Source:", payload["source"])
            print("Chunk:", payload["text"])

    finally:
        vector_store.close()


if __name__ == "__main__":
    main()
