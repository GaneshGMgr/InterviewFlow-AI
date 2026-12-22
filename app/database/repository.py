# app/database/repository.py


from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.models import Booking, Document


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, document: Document) -> Document:
        try:
            self.db.add(document)
            self.db.commit()
            self.db.refresh(document)
            return document
        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, document_id: str) -> Document | None:
        return self.db.get(Document, document_id)

    def get_all(self) -> list[Document]:
        statement = select(Document).order_by(Document.created_at.desc())
        return list(self.db.scalars(statement).all())

    def update_processing(
        self,
        document_id: str,
        chunk_count: int,
        status: str,
    ) -> Document | None:
        document = self.get_by_id(document_id)

        if document is None:
            return None

        document.chunk_count = chunk_count
        document.status = status

        try:
            self.db.commit()
            self.db.refresh(document)
            return document
        except Exception:
            self.db.rollback()
            raise


class BookingRepository:
    """Handle database operations for interview bookings."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, booking: Booking) -> Booking:
        try:
            self.db.add(booking)
            self.db.commit()
            self.db.refresh(booking)
            return booking
        except Exception:
            self.db.rollback()
            raise

    def get_by_id(self, booking_id: str) -> Booking | None:
        return self.db.get(Booking, booking_id)

    def get_by_conversation(
        self,
        conversation_id: str,
    ) -> list[Booking]:
        statement = (
            select(Booking)
            .where(Booking.conversation_id == conversation_id)
            .order_by(Booking.created_at.desc())
        )

        return list(self.db.scalars(statement).all())
