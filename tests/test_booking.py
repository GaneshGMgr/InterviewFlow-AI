# tests/test_booking.py

from collections.abc import Generator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.connection import Base
from app.database.models import Booking
from app.schemas.booking import BookingDetails
from app.services.booking_service import BookingService


class FakeBookingExtractor:
    """Return predefined booking details without calling an LLM."""

    def __init__(self, details: BookingDetails) -> None:
        self.details = details

    def extract(
        self,
        message: str,
        chat_history=None,
    ) -> BookingDetails:
        return self.details


@pytest.fixture
def test_session_factory() -> Generator:
    """Create an isolated in-memory SQLite database for each test."""

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestSessionLocal = sessionmaker(
        bind=engine,
        class_=Session,
        expire_on_commit=False,
    )

    yield TestSessionLocal

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def complete_booking_details() -> BookingDetails:
    """Provide fictional candidate booking information."""

    return BookingDetails(
        candidate_name="Alex Morgan",
        email="alex.morgan@example.com",
        preferred_date="December 28, 2026",
        preferred_time="10:00 AM",
    )


def test_incomplete_booking_is_not_saved(
    test_session_factory,
) -> None:
    """Incomplete booking details should not create a database record."""

    details = BookingDetails(
        candidate_name="Alex Morgan",
        email="alex.morgan@example.com",
    )

    service = BookingService(
        extractor=FakeBookingExtractor(details),
        session_factory=test_session_factory,
    )

    extracted_details, booking = service.process_message(
        message="My name is Alex Morgan.",
        conversation_id="conversation-1",
    )

    assert extracted_details.candidate_name == "Alex Morgan"
    assert booking is None

    with test_session_factory() as db:
        assert db.query(Booking).count() == 0


def test_complete_booking_is_saved(
    test_session_factory,
    complete_booking_details,
) -> None:
    """Complete booking details should be saved successfully."""

    service = BookingService(
        extractor=FakeBookingExtractor(complete_booking_details),
        session_factory=test_session_factory,
    )

    details, booking = service.process_message(
        message="Here are my interview details.",
        conversation_id="conversation-1",
    )

    assert details.candidate_name == "Alex Morgan"
    assert booking is not None
    assert booking.candidate_name == "Alex Morgan"
    assert booking.email == "alex.morgan@example.com"
    assert booking.preferred_date == "December 28, 2026"
    assert booking.preferred_time == "10:00 AM"
    assert booking.status == "pending"

    with test_session_factory() as db:
        assert db.query(Booking).count() == 1


def test_duplicate_booking_is_prevented(
    test_session_factory,
    complete_booking_details,
) -> None:
    """Repeated booking requests should not create duplicate records."""

    service = BookingService(
        extractor=FakeBookingExtractor(complete_booking_details),
        session_factory=test_session_factory,
    )

    _, first_booking = service.process_message(
        message="Book my interview.",
        conversation_id="conversation-1",
    )

    _, second_booking = service.process_message(
        message="Here are my details again.",
        conversation_id="conversation-1",
    )

    assert first_booking is not None
    assert second_booking is not None
    assert first_booking.id == second_booking.id

    with test_session_factory() as db:
        assert db.query(Booking).count() == 1


def test_different_conversations_create_separate_bookings(
    test_session_factory,
    complete_booking_details,
) -> None:
    """Different conversations should have independent bookings."""

    service = BookingService(
        extractor=FakeBookingExtractor(complete_booking_details),
        session_factory=test_session_factory,
    )

    _, first_booking = service.process_message(
        message="Book an interview.",
        conversation_id="conversation-1",
    )

    _, second_booking = service.process_message(
        message="Book an interview.",
        conversation_id="conversation-2",
    )

    assert first_booking is not None
    assert second_booking is not None
    assert first_booking.id != second_booking.id

    with test_session_factory() as db:
        assert db.query(Booking).count() == 2
