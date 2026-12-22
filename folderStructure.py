"""
Initial project scaffolding script.

Creates the directory structure and placeholder files
for the InterviewFlow AI backend project.
"""
from pathlib import Path
project_root = Path(".")

list_of_files = [
    # Root files
    "main.py",
    "compose.yaml",
    ".env",
    ".env.example",
    ".gitignore",
    "requirements.txt",
    "README.md",

    # Application package
    "app/__init__.py",

    # API routes
    "app/api/__init__.py",
    "app/api/ingestion.py",
    "app/api/conversation.py",

    # Core configuration
    "app/core/__init__.py",
    "app/core/config.py",
    "app/core/logging.py",
    "app/core/exceptions.py",

    # RAG components
    "app/rag/__init__.py",
    "app/rag/document_processor.py",
    "app/rag/chunking.py",
    "app/rag/embeddings.py",
    "app/rag/vector_store.py",
    "app/rag/retriever.py",
    "app/rag/generator.py",

    # Business services
    "app/services/__init__.py",
    "app/services/ingestion_service.py",
    "app/services/conversation_service.py",
    "app/services/booking_service.py",

    # SQL database
    "app/database/__init__.py",
    "app/database/connection.py",
    "app/database/models.py",
    "app/database/repository.py",

    # Redis memory
    "app/memory/__init__.py",
    "app/memory/redis_manager.py",

    # LLM
    "app/llm/__init__.py",
    "app/llm/model_loader.py",
    "app/llm/prompts.py",
    "app/llm/booking_extractor.py",

    # Pydantic schemas
    "app/schemas/__init__.py",
    "app/schemas/ingestion.py",
    "app/schemas/conversation.py",
    "app/schemas/booking.py",

    # Tests
    "tests/__init__.py",
    "tests/test_ingestion.py",
    "tests/test_ingestion_api.py",
    "tests/test_ingestion_service.py",
    "tests/test_chunking.py",
    "tests/test_document_processor.py",
    "tests/test_retriever.py",
    "tests/test_conversation.py",
    "tests/test_conversation_api.py",
    "tests/test_booking.py",

    # Data directories
    "data/uploads/.gitkeep",

    # Utility scripts
    "scripts/__init__.py",
    "scripts/health_check.py",
    "scripts/test_redis.py",
    "scripts/test_chunking.py",
    "scripts/test_embeddings.py",
    "scripts/test_vector_store.py",
    "scripts/test_retriever.py",
    "scripts/test_database.py",
    "scripts/test_repository.py",
    "scripts/test_ingestion_service.py",
    "scripts/test_embedding_cache.py",
    "scripts/test_ollama.py",
    "scripts/test_prompt.py",
    "scripts/test_generator.py",
    "scripts/test_qdrant.py",
    "scripts/test_full_ingestion.py",
]

for filepath in list_of_files:
    full_path = project_root / filepath
    full_path.parent.mkdir(parents=True, exist_ok=True)  # Create directories

    if not full_path.exists():
        full_path.touch()  # Create the file
        print(f"Created: {full_path}")
    else:
        print(f"Already exists: {full_path}")

print(f"\nProject structure ready: {project_root.resolve()}")