# app\services\conversation_service.py
import asyncio
from uuid import uuid4

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from app.llm.booking_extractor import BookingExtractor
from app.memory.redis_manager import RedisManager
from app.rag.generator import ResponseGenerator
from app.rag.retriever import DocumentRetriever
from app.schemas.conversation import ConversationResponse
from app.services.booking_service import BookingService


class ConversationService:
    """Coordinate RAG, conversation history, and interview bookings."""

    BOOKING_TRIGGERS = (
        "book an interview",
        "book interview",
        "interview booking",
        "booking",
        "schedule an interview",
        "schedule interview",
        "schedule my interview",
        "want to book",
        "like to book",
    )

    def __init__(
        self,
        redis_manager: RedisManager,
        retriever: DocumentRetriever,
        generator: ResponseGenerator,
        booking_service: BookingService,
    ) -> None:
        self.redis_manager = redis_manager
        self.retriever = retriever
        self.generator = generator
        self.booking_service = booking_service

    def _is_booking_conversation(
        self,
        message: str,
        chat_history: list[BaseMessage],
    ) -> bool:
        """Detect new booking requests and active booking follow-ups."""

        message_lower = message.lower().strip()

        # Questions asking for information should use RAG,
        # even when they mention interview booking.
        informational_phrases = (
            "what details",
            "what information",
            "what do i need",
            "what should i provide",
            "which details",
            "what is needed",
            "what's needed",
            "how do i",
            "how can i",
            "what are the requirements",
        )

        if any(
            phrase in message_lower
            for phrase in informational_phrases
        ):
            return False

        # Check whether the most recent assistant response
        # indicates that an interview booking is in progress.
        last_assistant_message = next(
            (
                item.content
                for item in reversed(chat_history)
                if isinstance(item, AIMessage)
                and isinstance(item.content, str)
            ),
            "",
        ).lower()

        booking_fields = (
            "full name",
            "email address",
            "interview date",
            "interview time",
            "booking details",
        )

        is_waiting_for_booking_details = (
            "please provide" in last_assistant_message
            and any(
                field in last_assistant_message
                for field in booking_fields
            )
        )

        if is_waiting_for_booking_details:
            return True

        # Otherwise, check for an explicit booking request
        # in the current message only.
        return any(
            trigger in message_lower
            for trigger in self.BOOKING_TRIGGERS
        )

    def _build_booking_response(
        self,
        details,
        booking,
    ) -> str:
        """Build a response based on the extracted booking information."""

        if booking is not None:
            return (
                "Your interview booking details have been collected "
                "and saved successfully.\n\n"
                "Your booking status is **pending**. "
                "This does not mean an interview appointment has "
                "been confirmed."
            )

        missing_fields = []

        if not details.candidate_name:
            missing_fields.append("your full name")

        if not details.email:
            missing_fields.append("your email address")

        if not details.preferred_date:
            missing_fields.append("your preferred interview date")

        if not details.preferred_time:
            missing_fields.append("your preferred interview time")

        if len(missing_fields) == 1:
            missing_text = missing_fields[0]
        else:
            missing_text = (
                ", ".join(missing_fields[:-1])
                + ", and "
                + missing_fields[-1]
            )

        return (
            "I'd be happy to help you book an interview. "
            f"Please provide {missing_text}."
        )

    async def chat(
        self,
        message: str,
        conversation_id: str | None = None,
    ) -> ConversationResponse:
        """Process a message and return an appropriate response."""

        # 1. Create a conversation ID if this is a new conversation.
        if conversation_id is None:
            conversation_id = str(uuid4())

        # 2. Retrieve previous conversation messages from Redis.
        stored_history = await self.redis_manager.get_history(
            conversation_id
        )

        # Convert stored messages into LangChain message objects.
        chat_history: list[BaseMessage] = []

        for item in stored_history:
            if item["role"] == "user":
                chat_history.append(
                    HumanMessage(content=item["content"])
                )
            elif item["role"] == "assistant":
                chat_history.append(
                    AIMessage(content=item["content"])
                )

        # 3. Check whether this conversation is about interview booking.
        if self._is_booking_conversation(message, chat_history):

            # Extract booking details using the LLM.
            details, booking = await asyncio.to_thread(
                self.booking_service.process_message,
                message=message,
                conversation_id=conversation_id,
                chat_history=chat_history,
            )

            # Ask for missing information or report the saved booking.
            answer = self._build_booking_response(details, booking)

        else:
            # 4. Retrieve relevant document chunks from Qdrant.
            retrieved_chunks = await asyncio.to_thread(
                self.retriever.retrieve,
                message,
            )

            # 5. Build context from retrieved document chunks.
            context_parts: list[str] = []

            for chunk in retrieved_chunks:
                payload = chunk.get("payload")

                if isinstance(payload, dict):
                    text = payload.get("text")

                    if isinstance(text, str) and text.strip():
                        context_parts.append(text)

            context = "\n\n".join(context_parts)

            # 6. Generate an answer using Ollama.
            answer = await asyncio.to_thread(
                self.generator.generate,
                question=message,
                context=context,
                chat_history=chat_history,
            )

        # 7. Save the user message and AI response in Redis.
        await self.redis_manager.append_message(
            conversation_id,
            {
                "role": "user",
                "content": message,
            },
        )

        await self.redis_manager.append_message(
            conversation_id,
            {
                "role": "assistant",
                "content": answer,
            },
        )

        # 8. Return the API response.
        return ConversationResponse(
            conversation_id=conversation_id,
            answer=answer,
        )
