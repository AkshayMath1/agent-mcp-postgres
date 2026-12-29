"""The database tables, written as Python classes (SQLAlchemy).

Alembic compares these classes with the real database to draft a migration. Change a class,
then write a migration for it: the tests fail if the two don't match.
"""

from datetime import datetime

from sqlalchemy import DateTime, Identity, String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Every table class inherits from this. Base.metadata is the list of all tables."""


class Name(Base):
    """One saved name and what it means."""

    __tablename__ = "names"

    # Postgres picks the next number itself: 1, 2, 3...
    id: Mapped[int] = mapped_column(Identity(), primary_key=True)
    # unique: the same name can't be saved twice; the database itself refuses it.
    name: Mapped[str] = mapped_column(String(100), unique=True)
    meaning: Mapped[str] = mapped_column(String(500))
    # Added later, so rows saved before have no origin: None (NULL) is allowed.
    origin: Mapped[str | None] = mapped_column(String(100))
    # Postgres fills this in with the time of the insert.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
