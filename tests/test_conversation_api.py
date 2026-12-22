# tests/test_conversation_api.py

from contextlib import asynccontextmanager
from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.conversation import router as conversation_router


class FakeConversationService:
    """Simulate the conversation service without external dependencies."""

    async def chat(
        self,
        message: str,
        conversation_id: str | None = None,
    ):
        return SimpleNamespace(
            conversation_id=conversation_id or "test-conversation-123",
            answer=f"Test answer for: {message}",
        )


@asynccontextmanager
async def lifespan_for_tests(app: FastAPI):
    """Provide a test lifespan without starting real services."""
    yield


def create_test_client() -> TestClient:
    """Create a FastAPI test application with a fake service."""

    test_app = FastAPI(lifespan=lifespan_for_tests)
    test_app.include_router(conversation_router)
    test_app.state.conversation_service = FakeConversationService()

    return TestClient(test_app)


def test_chat_endpoint_success():
    """A valid request should return HTTP 200 and an answer."""

    with create_test_client() as client:
        response = client.post(
            "/api/v1/conversations/chat",
            json={"message": "What is the interview process?"},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["conversation_id"] == "test-conversation-123"
    assert data["answer"] == (
        "Test answer for: What is the interview process?"
    )


def test_chat_endpoint_missing_message():
    """A request without a message should return HTTP 422."""

    with create_test_client() as client:
        response = client.post(
            "/api/v1/conversations/chat",
            json={},
        )

    assert response.status_code == 422


def test_chat_endpoint_service_unavailable():
    """The endpoint should return HTTP 503 when the service is unavailable."""

    test_app = FastAPI(lifespan=lifespan_for_tests)
    test_app.include_router(conversation_router)
    test_app.state.conversation_service = None

    with TestClient(test_app) as client:
        response = client.post(
            "/api/v1/conversations/chat",
            json={"message": "What is the interview process?"},
        )

    assert response.status_code == 503
    assert response.json()["detail"] == (
        "Conversation service is not available."
    )
