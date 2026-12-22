# app/schemas/conversation.py

from pydantic import BaseModel, Field, field_validator


class ConversationRequest(BaseModel):
    """Validate an incoming conversation message."""

    conversation_id: str | None = None

    message: str = Field(
        min_length=1,
        max_length=4000,
        description="The user's message.",
    )

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Message cannot be empty.")

        return value


class ConversationResponse(BaseModel):
    """Structure the response returned by the conversation API."""

    conversation_id: str
    answer: str
