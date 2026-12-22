# main.py


from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.conversation import router as conversation_router
from app.api.ingestion import router as ingestion_router
from app.core.config import settings
from app.database.connection import init_db
from app.memory.redis_manager import RedisManager
from app.rag.generator import ResponseGenerator
from app.rag.retriever import DocumentRetriever
from app.services.booking_service import BookingService
from app.services.conversation_service import ConversationService


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Initialize application resources and clean them up on shutdown."""

    # 1. Initialize the SQL database.
    init_db()

    # 2. Initialize Redis and check the connection.
    redis_manager = RedisManager()
    await redis_manager.connect()

    # 3. Initialize document retrieval using Qdrant.
    retriever = DocumentRetriever()

    # 4. Initialize the response generator using Ollama.
    generator = ResponseGenerator()

    # 5. Initialize the booking service.
    booking_service = BookingService()

    # 6. Create the conversation service.
    app.state.conversation_service = ConversationService(
        redis_manager=redis_manager,
        retriever=retriever,
        generator=generator,
        booking_service=booking_service,
    )

    yield

    # 7. Close connections when the application shuts down.
    retriever.close()
    await redis_manager.close()


app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    lifespan=lifespan,
)

# Register API routers.
app.include_router(ingestion_router)
app.include_router(conversation_router)


@app.get("/")
def health_check() -> dict[str, str]:
    return {"message": "InterviewFlow AI API is running."}





# uv run uvicorn main:app --reload