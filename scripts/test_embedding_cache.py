# scripts/test_embedding_cache.py

from app.rag.embeddings import get_embedding_service


first = get_embedding_service()
second = get_embedding_service()

print("Same instance:", first is second)
print("Model:", first.model)
