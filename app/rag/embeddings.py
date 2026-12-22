# app\rag\embeddings.py


from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import settings


class EmbeddingService:
    """Generate vector embeddings for document chunks and queries."""

    QUERY_INSTRUCTION = (
        "Represent this sentence for searching relevant passages: "
    )

    def __init__(self) -> None:
        self.model = SentenceTransformer(
            settings.embedding_model,
            device="cpu",
        )

    def embed_documents(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        """Convert document chunks into numerical vectors."""

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        return embeddings.tolist()

    def embed_query(self, query: str) -> list[float]:
        """Convert a search query into a numerical vector."""

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        query = self.QUERY_INSTRUCTION + query.strip()

        embedding = self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False,
        )

        return embedding.tolist()


@lru_cache(maxsize=1)
def get_embedding_service() -> EmbeddingService:
    """Return a shared embedding service, loading the model only once."""

    return EmbeddingService()
