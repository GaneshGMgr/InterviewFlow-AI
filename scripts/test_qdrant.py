# scripts/test_qdrant.py

from uuid import uuid4

from app.rag.vector_store import QdrantVectorStore


def main():
    store = QdrantVectorStore()
    document_id = str(uuid4())

    # Create a sample 768-dimensional embedding.
    embedding = [0.1] * 768

    try:
        # 1. Store one sample document chunk.
        count = store.store_chunks(
            document_id=document_id,
            source="qdrant_test.txt",
            chunks=["This is a test interview document."],
            embeddings=[embedding],
        )

        print("Stored chunks:", count)

        # 2. Search for the stored chunk.
        results = store.search(
            query_embedding=embedding,
            limit=3,
        )

        print("Search results:", len(results))

        if results:
            print("Retrieved text:", results[0]["payload"]["text"])

        # 3. Delete the test document.
        store.delete_document(document_id)

        # 4. Confirm the document was deleted.
        remaining = store.search(
            query_embedding=embedding,
            limit=10,
        )

        matching_documents = [
            result
            for result in remaining
            if result["payload"]["document_id"] == document_id
        ]

        print("Remaining test chunks:", len(matching_documents))

        assert count == 1
        assert len(results) >= 1
        assert len(matching_documents) == 0

        print("Qdrant integration test passed!")

    finally:
        # Ensure test data is cleaned up even if an assertion fails.
        store.delete_document(document_id)
        store.close()


if __name__ == "__main__":
    main()
