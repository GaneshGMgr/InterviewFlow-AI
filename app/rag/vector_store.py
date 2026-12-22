# app\rag\vector_store.py

from uuid import NAMESPACE_URL, uuid5

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.core.config import settings


class QdrantVectorStore:
    """Store and search document embeddings using Qdrant."""

    COLLECTION_NAME = "interviewflow_documents"
    VECTOR_SIZE = 768

    def __init__(self) -> None:
        self.client = QdrantClient(
            url=settings.qdrant_url,
            api_key=settings.qdrant_api_key,
        )

    def create_collection(self) -> None:
        """Create the collection if it does not already exist."""

        if self.client.collection_exists(self.COLLECTION_NAME):
            return

        self.client.create_collection(
            collection_name=self.COLLECTION_NAME,
            vectors_config=VectorParams(
                size=self.VECTOR_SIZE,
                distance=Distance.COSINE,
            ),
        )

    def store_chunks(
        self,
        document_id: str,
        source: str,
        chunks: list[str],
        embeddings: list[list[float]],
    ) -> int:
        """Store document chunks, vectors, and metadata."""

        if len(chunks) != len(embeddings):
            raise ValueError(
                "The number of chunks must match the number of embeddings."
            )

        self.create_collection()

        points: list[PointStruct] = []

        for index, (chunk, embedding) in enumerate(
            zip(chunks, embeddings)
        ):
            if len(embedding) != self.VECTOR_SIZE:
                raise ValueError(
                    f"Expected {self.VECTOR_SIZE} dimensions, "
                    f"received {len(embedding)}."
                )

            point_id = str(
                uuid5(
                    NAMESPACE_URL,
                    f"interviewflow:{document_id}:{index}",
                )
            )

            points.append(
                PointStruct(
                    id=point_id,
                    vector=embedding,
                    payload={
                        "document_id": document_id,
                        "chunk_index": index,
                        "source": source,
                        "text": chunk,
                    },
                )
            )

        if points:
            self.client.upsert(
                collection_name=self.COLLECTION_NAME,
                points=points,
            )

        return len(points)

    def search(
        self,
        query_embedding: list[float],
        limit: int = 3,
    ) -> list[dict[str, object]]:
        """Find the most relevant document chunks."""

        if len(query_embedding) != self.VECTOR_SIZE:
            raise ValueError(
                f"Expected {self.VECTOR_SIZE} dimensions, "
                f"received {len(query_embedding)}."
            )

        if not self.client.collection_exists(self.COLLECTION_NAME):
            return []

        response = self.client.query_points(
            collection_name=self.COLLECTION_NAME,
            query=query_embedding,
            limit=limit,
            with_payload=True,
        )

        return [
            {
                "score": point.score,
                "payload": point.payload,
            }
            for point in response.points
        ]

    def delete_document(self, document_id: str) -> None:
        """Delete all stored chunks belonging to a document."""

        if not self.client.collection_exists(self.COLLECTION_NAME):
            return

        self.client.delete(
            collection_name=self.COLLECTION_NAME,
            points_selector=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=document_id),
                    )
                ]
            ),
        )

    def close(self) -> None:
        """Close the Qdrant client connection."""

        self.client.close()
