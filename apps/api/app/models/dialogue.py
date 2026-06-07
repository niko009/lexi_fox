from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.mixins import CreatedAtMixin, UUIDPrimaryKeyMixin


class AIDialogueSession(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "ai_dialogue_sessions"
    __table_args__ = (
        CheckConstraint("status IN ('new', 'in_progress', 'completed')", name="ck_ai_dialogue_sessions_status"),
        Index("ix_ai_dialogue_sessions_daily_lesson_id", "daily_lesson_id"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    daily_lesson_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("daily_lessons.id", ondelete="SET NULL"),
        index=True,
    )
    topic: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False)
    summary_text: Mapped[str | None] = mapped_column(Text)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class AIDialogueTurn(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "ai_dialogue_turns"
    __table_args__ = (
        CheckConstraint("speaker IN ('ai', 'user')", name="ck_ai_dialogue_turns_speaker"),
    )

    session_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("ai_dialogue_sessions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    speaker: Mapped[str] = mapped_column(Text, nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    stt_confidence: Mapped[Decimal | None] = mapped_column(Numeric(5, 4))
    feedback_text: Mapped[str | None] = mapped_column(Text)
