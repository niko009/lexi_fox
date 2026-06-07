from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.mixins import CreatedAtMixin, UUIDPrimaryKeyMixin, UpdatedAtMixin


class VocabularyItem(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "vocabulary_items"
    __table_args__ = (
        UniqueConstraint("word", "level", name="uq_vocabulary_items_word_level"),
        CheckConstraint("level IN ('beginner', 'elementary', 'intermediate')", name="ck_vocabulary_items_level"),
    )

    word: Mapped[str] = mapped_column(Text, nullable=False)
    translation: Mapped[str] = mapped_column(Text, nullable=False)
    example_text: Mapped[str | None] = mapped_column(Text)
    level: Mapped[str] = mapped_column(Text, nullable=False)


class UserVocabulary(UUIDPrimaryKeyMixin, UpdatedAtMixin, Base):
    __tablename__ = "user_vocabulary"
    __table_args__ = (
        UniqueConstraint("user_id", "vocabulary_item_id", name="uq_user_vocabulary_user_id_vocabulary_item_id"),
        CheckConstraint("status IN ('new', 'learning', 'learned', 'problem')", name="ck_user_vocabulary_status"),
        CheckConstraint("times_seen >= 0", name="ck_user_vocabulary_times_seen"),
        CheckConstraint("times_correct >= 0", name="ck_user_vocabulary_times_correct"),
        CheckConstraint("times_wrong >= 0", name="ck_user_vocabulary_times_wrong"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    vocabulary_item_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("vocabulary_items.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(Text, nullable=False, index=True)
    times_seen: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    times_correct: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    times_wrong: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    last_seen_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
