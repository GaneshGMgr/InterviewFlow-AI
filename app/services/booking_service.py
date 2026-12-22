# app/services/booking_service.py
from collections.abc import Callable
from uuid import uuid4

from langchain_core.messages import BaseMessage
from sqlalchemy.orm import Session

from app.database.connection import SessionLocal
from app.database.models import Booking
from app.database.repository import BookingRepository
from app.llm.booking_extractor import BookingExtractor
from app.schemas.booking import BookingDetails


class BookingService:
    """Manage interview booking information and database storage."""

    def __init__(
        self,
        extractor: BookingExtractor | None = None,
        session_factory: Callable[[], Session] | None = None,
    ) -> None:
        self.extractor = extractor or BookingExtractor()
        self.session_factory = session_factory or SessionLocal

    def process_message(
        self,
        message: str,
        conversation_id: str,
        chat_history: list[BaseMessage] | None = None,
    ) -> tuple[BookingDetails, Booking | None]:
        """Extract booking details and save them when complete."""

        # 1. Extract booking information using the LLM.
        details = self.extractor.extract(
            message=message,
            chat_history=chat_history,
        )

        # 2. Check whether all required fields are available.
        if not all(
            [
                details.candidate_name,
                details.email,
                details.preferred_date,
                details.preferred_time,
            ]
        ):
            return details, None

        # 3. Open a database session.
        with self.session_factory() as db:
            repository = BookingRepository(db)

            # 4. Avoid creating duplicate bookings for one conversation.
            existing_bookings = repository.get_by_conversation(
                conversation_id
            )

            if existing_bookings:
                return details, existing_bookings[0]

            # 5. Create a booking record.
            booking = Booking(
                id=str(uuid4()),
                conversation_id=conversation_id,
                candidate_name=details.candidate_name,
                email=str(details.email),
                preferred_date=details.preferred_date,
                preferred_time=details.preferred_time,
                status="pending",
            )

            # 6. Save the booking in SQLite.
            saved_booking = repository.create(booking)

            return details, saved_booking
