# app/rag/retriever.py


from app.rag.embeddings import get_embedding_service
from app.rag.vector_store import QdrantVectorStore


class DocumentRetriever:
    """Retrieve relevant document chunks using vector similarity."""

    def __init__(self) -> None:
        self.embedding_service = get_embedding_service()
        self.vector_store = QdrantVectorStore()

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
    ) -> list[dict[str, object]]:
        """Find the most relevant document chunks."""

        query_embedding = self.embedding_service.embed_query(query)

        return self.vector_store.search(
            query_embedding=query_embedding,
            limit=top_k,
        )

    def close(self) -> None:
        """Close the vector database connection."""

        self.vector_store.close()
