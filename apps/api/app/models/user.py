from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import BigInteger, CheckConstraint, Date, ForeignKey, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.mixins import CreatedAtMixin, UUIDPrimaryKeyMixin, UpdatedAtMixin


class User(UUIDPrimaryKeyMixin, CreatedAtMixin, UpdatedAtMixin, Base):
    __tablename__ = "users"

    telegram_user_id: Mapped[int] = mapped_column(BigInteger, nullable=False, unique=True)
    telegram_username: Mapped[str | None] = mapped_column(Text)
    first_name: Mapped[str | None] = mapped_column(Text)

    profile: Mapped["UserProfile | None"] = relationship(back_populates="user", cascade="all, delete-orphan", uselist=False)
    memory: Mapped["UserMemory | None"] = relationship(back_populates="user", cascade="all, delete-orphan", uselist=False)


class UserProfile(UUIDPrimaryKeyMixin, CreatedAtMixin, UpdatedAtMixin, Base):
    __tablename__ = "user_profiles"
    __table_args__ = (
        UniqueConstraint("user_id", name="uq_user_profiles_user_id"),
        CheckConstraint("profile_type IN ('adult', 'child')", name="ck_user_profiles_profile_type"),
        CheckConstraint("level IN ('beginner', 'elementary', 'intermediate')", name="ck_user_profiles_level"),
        CheckConstraint("ui_language IN ('ru')", name="ck_user_profiles_ui_language"),
        CheckConstraint("ai_provider IN ('auto', 'gemini', 'openrouter', 'zai')", name="ck_user_profiles_ai_provider"),
        CheckConstraint("current_streak >= 0", name="ck_user_profiles_current_streak"),
        CheckConstraint("total_xp >= 0", name="ck_user_profiles_total_xp"),
        CheckConstraint("current_level_number >= 1", name="ck_user_profiles_current_level_number"),
        CheckConstraint("level_progress_xp >= 0", name="ck_user_profiles_level_progress_xp"),
        CheckConstraint("next_level_xp > 0", name="ck_user_profiles_next_level_xp"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    profile_type: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    level: Mapped[str] = mapped_column(Text, nullable=False)
    ui_language: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'ru'"))
    ai_provider: Mapped[str] = mapped_column(Text, nullable=False, server_default=text("'auto'"))
    current_streak: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    total_xp: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    current_level_number: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    level_progress_xp: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    next_level_xp: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("100"))
    last_lesson_date: Mapped[date | None] = mapped_column(Date)

    user: Mapped["User"] = relationship(back_populates="profile")


class UserMemory(UUIDPrimaryKeyMixin, UpdatedAtMixin, Base):
    __tablename__ = "user_memory"
    __table_args__ = (UniqueConstraint("user_id", name="uq_user_memory_user_id"),)

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    problem_words_json: Mapped[list[dict] | list[str]] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    recent_errors_json: Mapped[list[dict] | list[str]] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    preferred_topics_json: Mapped[list[dict] | list[str]] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))
    last_ai_summary: Mapped[str | None] = mapped_column(Text)

    user: Mapped["User"] = relationship(back_populates="memory")
