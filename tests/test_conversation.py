# tests/test_conversation.py

import asyncio
from uuid import UUID

from langchain_core.messages import AIMessage, HumanMessage

from app.schemas.booking import BookingDetails
from app.services.conversation_service import ConversationService


class FakeRedisManager:
    """Simulate Redis conversation history."""

    def __init__(self, history=None) -> None:
        self.messages = history or {}

    async def get_history(self, conversation_id: str):
        return list(self.messages.get(conversation_id, []))

    async def append_message(self, conversation_id: str, message: dict) -> None:
        self.messages.setdefault(conversation_id, []).append(message)


class FakeRetriever:
    """Simulate Qdrant document retrieval."""

    def __init__(self) -> None:
        self.called = False

    def retrieve(self, message: str):
        self.called = True
        return [
            {
                "payload": {
                    "text": "Interview candidates must provide their name and email."
                }
            }
        ]


class FakeGenerator:
    """Simulate Ollama response generation."""

    def __init__(self) -> None:
        self.called = False
        self.received_history = []

    def generate(self, question, context, chat_history=None):
        self.called = True
        self.received_history = chat_history or []
        return "Candidates must provide their name and email."


class FakeBookingService:
    """Simulate booking detail extraction and storage."""

    def __init__(self, details=None, booking=None) -> None:
        self.details = details or BookingDetails()
        self.booking = booking
        self.called = False
        self.received_history = []

    def process_message(
        self,
        message,
        conversation_id,
        chat_history=None,
    ):
        self.called = True
        self.received_history = chat_history or []
        return self.details, self.booking


def create_conversation_service(history=None):
    """Create a conversation service using fake dependencies."""

    redis_manager = FakeRedisManager(history)
    retriever = FakeRetriever()
    generator = FakeGenerator()
    booking_service = FakeBookingService()

    service = ConversationService(
        redis_manager=redis_manager,
        retriever=retriever,
        generator=generator,
        booking_service=booking_service,
    )

    return service, redis_manager, retriever, generator, booking_service


def test_new_conversation_uses_rag_and_saves_history():
    """A normal question should use RAG and create a conversation ID."""

    service, redis, retriever, generator, booking = (
        create_conversation_service()
    )

    response = asyncio.run(
        service.chat(message="What information do candidates need?")
    )

    # A new conversation ID should be generated.
    UUID(response.conversation_id)

    # The RAG components should be called.
    assert retriever.called is True
    assert generator.called is True

    # Booking extraction should not be called.
    assert booking.called is False

    # The answer should come from the fake generator.
    assert response.answer == (
        "Candidates must provide their name and email."
    )

    # Both messages should be saved in Redis.
    saved_messages = redis.messages[response.conversation_id]

    assert len(saved_messages) == 2
    assert saved_messages[0]["role"] == "user"
    assert saved_messages[1]["role"] == "assistant"


def test_existing_conversation_history_is_passed_to_generator():
    """Previous messages should be included in the RAG conversation."""

    conversation_id = "conversation-123"

    history = {
        conversation_id: [
            {"role": "user", "content": "What is the interview process?"},
            {"role": "assistant", "content": "Please check the guide."},
        ]
    }

    service, _, _, generator, _ = create_conversation_service(history)

    response = asyncio.run(
        service.chat(
            message="Can you explain it further?",
            conversation_id=conversation_id,
        )
    )

    assert response.conversation_id == conversation_id
    assert generator.called is True

    assert len(generator.received_history) == 2
    assert isinstance(generator.received_history[0], HumanMessage)
    assert isinstance(generator.received_history[1], AIMessage)

    assert generator.received_history[0].content == (
        "What is the interview process?"
    )


def test_booking_message_uses_booking_service():
    """An interview booking request should use the booking flow."""

    service, redis, retriever, generator, booking = (
        create_conversation_service()
    )

    response = asyncio.run(
        service.chat(message="I want to book an interview.")
    )

    assert booking.called is True

    # RAG should not run for a booking request.
    assert retriever.called is False
    assert generator.called is False

    # The assistant should ask for the missing booking details.
    assert "full name" in response.answer
    assert "email address" in response.answer
    assert "interview date" in response.answer
    assert "interview time" in response.answer

    # Both messages should still be saved in Redis.
    saved_messages = redis.messages[response.conversation_id]

    assert len(saved_messages) == 2
    assert saved_messages[0]["role"] == "user"
    assert saved_messages[1]["role"] == "assistant"


def test_booking_flow_continues_using_previous_user_message():
    """A previous booking request should keep the conversation in booking mode."""

    conversation_id = "conversation-456"

    history = {
        conversation_id: [
            {"role": "user", "content": "I want to book an interview."},
            {
                "role": "assistant",
                "content": "Please provide your booking details.",
            },
        ]
    }

    service, _, retriever, generator, booking = (
        create_conversation_service(history)
    )

    response = asyncio.run(
        service.chat(
            message="My name is Alex Morgan.",
            conversation_id=conversation_id,
        )
    )

    assert response.conversation_id == conversation_id
    assert booking.called is True

    # Previous user and assistant messages should reach the booking service.
    assert len(booking.received_history) == 2
    assert isinstance(booking.received_history[0], HumanMessage)
    assert isinstance(booking.received_history[1], AIMessage)

    # The RAG components should not run.
    assert retriever.called is False
    assert generator.called is False

    assert "email address" in response.answer

def test_booking_information_question_uses_rag():
    """Questions about booking requirements should use RAG."""

    service, _, retriever, generator, booking = (
        create_conversation_service()
    )

    response = asyncio.run(
        service.chat(
            message="What details do I need to provide to book an interview?"
        )
    )

    assert retriever.called is True
    assert generator.called is True
    assert booking.called is False

    assert response.answer == (
        "Candidates must provide their name and email."
    )