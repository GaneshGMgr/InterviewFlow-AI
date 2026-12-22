# app/api/conversation.py

from fastapi import APIRouter, HTTPException, Request, status

from app.schemas.conversation import (
    ConversationRequest,
    ConversationResponse,
)
from app.services.conversation_service import ConversationService


router = APIRouter(
    prefix="/api/v1/conversations",
    tags=["Conversations"],
)


@router.post(
    "/chat",
    response_model=ConversationResponse,
    status_code=status.HTTP_200_OK,
)
async def chat(
    payload: ConversationRequest,
    request: Request,
) -> ConversationResponse:
    """Send a message and receive an AI-generated response."""

    conversation_service: ConversationService | None = getattr(
        request.app.state,
        "conversation_service",
        None,
    )

    if conversation_service is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Conversation service is not available.",
        )

    return await conversation_service.chat(
        message=payload.message,
        conversation_id=payload.conversation_id,
    )
