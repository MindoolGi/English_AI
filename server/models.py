"""Database tables. Every change here needs an Alembic migration (INF-08)."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    LargeBinary,
    MetaData,
    SmallInteger,
    String,
    Uuid,
    func,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "ix": "ix_%(table_name)s_%(column_0_N_name)s",
            "uq": "uq_%(table_name)s_%(column_0_N_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
            "pk": "pk_%(table_name)s",
        }
    )
    type_annotation_map = {datetime: DateTime(timezone=True)}  # noqa: RUF012 - SQLAlchemy API


def user_foreign_key() -> ForeignKey:
    return ForeignKey("users.id", ondelete="CASCADE")


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("username ~ '^[a-z0-9_]{4,20}$'", name="username_format"),
        CheckConstraint("char_length(nickname) BETWEEN 1 AND 20", name="nickname_length"),
        CheckConstraint("level IN ('A2', 'B1')", name="level_allowed"),
        CheckConstraint("daily_goal BETWEEN 5 AND 100", name="daily_goal_range"),
    )

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    username: Mapped[str] = mapped_column(String(20), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    nickname: Mapped[str] = mapped_column(String(20))
    level: Mapped[str] = mapped_column(String(2), server_default="A2")
    daily_goal: Mapped[int] = mapped_column(SmallInteger, server_default="20")
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class UserSession(Base):
    """A login session. Only the SHA-256 hash of the token is stored (SES-01)."""

    __tablename__ = "sessions"
    __table_args__ = (CheckConstraint("octet_length(token_hash) = 32", name="token_hash_length"),)

    token_hash: Mapped[bytes] = mapped_column(LargeBinary, primary_key=True)
    user_id: Mapped[int] = mapped_column(user_foreign_key(), index=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    expires_at: Mapped[datetime] = mapped_column(index=True)


class LoginFailure(Base):
    """No foreign key: failures for unknown usernames count too (ACC-06, ACC-07)."""

    __tablename__ = "login_failures"
    __table_args__ = (Index(None, "username", "failed_at"),)

    id: Mapped[int] = mapped_column(BigInteger, Identity(always=True), primary_key=True)
    username: Mapped[str] = mapped_column(String(20))
    failed_at: Mapped[datetime] = mapped_column(server_default=func.now())


class Attempt(Base):
    __tablename__ = "attempts"
    __table_args__ = (
        CheckConstraint("question_no >= 0", name="question_no_range"),
        Index(None, "user_id", "answered_at"),
        Index(None, "user_id", "item_id"),
    )

    # The browser creates the ID, so sending the same record twice is harmless (COM-08).
    # The user is part of the key so one user cannot block another user's ID.
    user_id: Mapped[int] = mapped_column(user_foreign_key(), primary_key=True)
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    item_id: Mapped[str] = mapped_column(String(64))
    question_no: Mapped[int] = mapped_column(SmallInteger, server_default="0")
    type: Mapped[str] = mapped_column(String(20))
    category: Mapped[str | None] = mapped_column(String(30))
    is_correct: Mapped[bool]
    answered_at: Mapped[datetime] = mapped_column(server_default=func.now())


class SelfRating(Base):
    __tablename__ = "self_ratings"
    __table_args__ = (
        CheckConstraint("rating IN ('good', 'different', 'again')", name="rating_allowed"),
        Index(None, "user_id", "rated_at"),
        Index(None, "user_id", "item_id"),
    )

    user_id: Mapped[int] = mapped_column(user_foreign_key(), primary_key=True)
    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True)
    item_id: Mapped[str] = mapped_column(String(64))
    rating: Mapped[str] = mapped_column(String(10))
    rated_at: Mapped[datetime] = mapped_column(server_default=func.now())


class VocabProgress(Base):
    __tablename__ = "vocab_progress"
    __table_args__ = (
        CheckConstraint("box BETWEEN 1 AND 5", name="box_range"),
        Index(None, "user_id", "due_date"),
    )

    user_id: Mapped[int] = mapped_column(user_foreign_key(), primary_key=True)
    item_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    box: Mapped[int] = mapped_column(SmallInteger, server_default="1")
    due_date: Mapped[date] = mapped_column(Date)
    added_at: Mapped[datetime] = mapped_column(server_default=func.now())
