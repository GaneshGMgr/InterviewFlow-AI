# app/database/connection.py
from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database models."""


def create_database_engine() -> Engine:
    """Create and configure the SQLAlchemy engine."""

    database_url = settings.database_url

    connect_args: dict[str, object] = {}

    if database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False

        # Ensure the local database directory exists.
        if database_url.startswith("sqlite:///"):
            database_path = database_url.replace("sqlite:///", "", 1)

            if database_path != ":memory:":
                Path(database_path).parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

    return create_engine(
        database_url,
        connect_args=connect_args,
        pool_pre_ping=True,
    )


engine = create_database_engine()

SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Provide a database session and always close it."""

    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Create database tables defined by registered models."""

    from app.database import models

    Base.metadata.create_all(bind=engine)