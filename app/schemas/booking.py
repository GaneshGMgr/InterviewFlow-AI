# app/schemas/booking.py

from pydantic import BaseModel, EmailStr, Field


class BookingDetails(BaseModel):
    """Represent interview booking information extracted from a conversation."""

    candidate_name: str | None = Field(
        default=None,
        description="The candidate's full name.",
    )

    email: EmailStr | None = Field(
        default=None,
        description="The candidate's email address.",
    )

    preferred_date: str | None = Field(
        default=None,
        description="The candidate's preferred interview date.",
    )

    preferred_time: str | None = Field(
        default=None,
        description="The candidate's preferred interview time.",
    )


