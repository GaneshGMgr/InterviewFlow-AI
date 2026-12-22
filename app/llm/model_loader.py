# app/llm/model_loader.py

from functools import lru_cache

from langchain_ollama import ChatOllama

from app.core.config import settings


@lru_cache(maxsize=1)
def get_llm() -> ChatOllama:
    """Return a shared ChatOllama instance."""

    return ChatOllama(
        model=settings.ollama_model,
        base_url=settings.ollama_base_url,
        temperature=0.0,
    )
