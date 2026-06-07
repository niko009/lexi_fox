from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base
from app.models.mixins import CreatedAtMixin, UUIDPrimaryKeyMixin


class DailyLesson(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "daily_lessons"
    __table_args__ = (
        UniqueConstraint("user_id", "lesson_date", name="uq_daily_lessons_user_id_lesson_date"),
        CheckConstraint("level IN ('beginner', 'elementary', 'intermediate')", name="ck_daily_lessons_level"),
        CheckConstraint("status IN ('new', 'in_progress', 'completed')", name="ck_daily_lessons_status"),
        Index("ix_daily_lessons_lesson_date", "lesson_date"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    lesson_date: Mapped[date] = mapped_column(Date, nullable=False)
    level: Mapped[str] = mapped_column(Text, nullable=False)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    lesson_payload_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    attempts: Mapped[list["ActivityAttempt"]] = relationship(back_populates="daily_lesson", cascade="all, delete-orphan")


class ActivityAttempt(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "activity_attempts"
    __table_args__ = (
        CheckConstraint("activity_type IN ('listening', 'speaking', 'vocabulary', 'dialogue')", name="ck_activity_attempts_activity_type"),
        CheckConstraint("score >= 0 AND score <= 100", name="ck_activity_attempts_score"),
        Index("ix_activity_attempts_activity_type", "activity_type"),
    )

    daily_lesson_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("daily_lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    activity_type: Mapped[str] = mapped_column(Text, nullable=False)
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    expected_answer: Mapped[str | None] = mapped_column(Text)
    user_answer_text: Mapped[str | None] = mapped_column(Text)
    score: Mapped[int | None] = mapped_column(Integer)
    feedback_text: Mapped[str | None] = mapped_column(Text)
    error_tags_json: Mapped[list[str] | list[dict]] = mapped_column(JSONB, nullable=False, server_default=text("'[]'::jsonb"))

    daily_lesson: Mapped["DailyLesson"] = relationship(back_populates="attempts")
