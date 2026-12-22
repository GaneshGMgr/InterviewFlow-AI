# scripts/test_embeddings.py
from app.rag.document_processor import DocumentProcessor
from app.rag.chunking import DocumentChunker
from app.rag.embeddings import EmbeddingService


def main() -> None:
    # 1. Extract text from your actual document.
    processor = DocumentProcessor()

    text = processor.extract_text(
        "data/uploads/interview_guide.txt"
    )

    # 2. Split the document into chunks.
    chunker = DocumentChunker(
        chunk_size=150,
        chunk_overlap=30,
    )

    chunks = chunker.recursive_chunking(text)

    print(f"Number of chunks: {len(chunks)}")

    # 3. Load the embedding model.
    print("\nLoading embedding model...")

    embedding_service = EmbeddingService()

    # 4. Convert chunks into vectors.
    print("Generating document embeddings...")

    vectors = embedding_service.embed_documents(chunks)

    # 5. Display vector information.
    print("\nEmbedding results:")

    for index, vector in enumerate(vectors, start=1):
        print(f"\nChunk {index}")
        print("Vector dimensions:", len(vector))
        print("First 5 values:", vector[:5])

    # 6. Embed a sample question.
    question = "What information is needed to book an interview?"

    query_vector = embedding_service.embed_query(question)

    print("\nQuery:", question)
    print("Query vector dimensions:", len(query_vector))
    print("First 5 values:", query_vector[:5])

    # 7. Verify embedding results.
    assert len(vectors) == len(chunks)
    assert all(len(vector) == 768 for vector in vectors)
    assert len(query_vector) == 768

    print("\nEmbedding test passed!")


if __name__ == "__main__":
    main()
