from __future__ import annotations

import uuid
from datetime import date, datetime

from sqlalchemy import Boolean, CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, Text, UniqueConstraint, text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base
from app.models.mixins import CreatedAtMixin, UUIDPrimaryKeyMixin, UpdatedAtMixin


class DailyGoal(UUIDPrimaryKeyMixin, CreatedAtMixin, UpdatedAtMixin, Base):
    __tablename__ = "daily_goals"
    __table_args__ = (
        UniqueConstraint("user_id", "date", name="uq_daily_goals_user_id_date"),
        CheckConstraint("target_words >= 0", name="ck_daily_goals_target_words"),
        CheckConstraint("target_speaking >= 0", name="ck_daily_goals_target_speaking"),
        CheckConstraint("target_dialogues >= 0", name="ck_daily_goals_target_dialogues"),
        CheckConstraint("done_words >= 0", name="ck_daily_goals_done_words"),
        CheckConstraint("done_speaking >= 0", name="ck_daily_goals_done_speaking"),
        CheckConstraint("done_dialogues >= 0", name="ck_daily_goals_done_dialogues"),
        Index("ix_daily_goals_date", "date"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    target_words: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("5"))
    target_speaking: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("2"))
    target_dialogues: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("1"))
    done_words: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    done_speaking: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    done_dialogues: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    completed: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))


class DailyStats(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "daily_stats"
    __table_args__ = (
        UniqueConstraint("user_id", "date", name="uq_daily_stats_user_id_date"),
        CheckConstraint("xp_earned >= 0", name="ck_daily_stats_xp_earned"),
        CheckConstraint("new_words_count >= 0", name="ck_daily_stats_new_words_count"),
        CheckConstraint("speaking_attempts_count >= 0", name="ck_daily_stats_speaking_attempts_count"),
        CheckConstraint("ai_dialogue_turns_count >= 0", name="ck_daily_stats_ai_dialogue_turns_count"),
        Index("ix_daily_stats_date", "date"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    date: Mapped[date] = mapped_column(Date, nullable=False)
    xp_earned: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    completed_lesson: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    new_words_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    speaking_attempts_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    ai_dialogue_turns_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))


class Achievement(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "achievements"
    __table_args__ = (
        CheckConstraint("target_value > 0", name="ck_achievements_target_value"),
        CheckConstraint(
            "metric_type IN ('lessons_completed', 'words_learned', 'dialogues_completed', 'speaking_completed', 'streak_days')",
            name="ck_achievements_metric_type",
        ),
    )

    code: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    target_value: Mapped[int] = mapped_column(Integer, nullable=False)
    metric_type: Mapped[str] = mapped_column(Text, nullable=False)


class UserAchievement(UUIDPrimaryKeyMixin, CreatedAtMixin, UpdatedAtMixin, Base):
    __tablename__ = "user_achievements"
    __table_args__ = (
        UniqueConstraint("user_id", "achievement_id", name="uq_user_achievements_user_id_achievement_id"),
        CheckConstraint("progress_value >= 0", name="ck_user_achievements_progress_value"),
        Index("ix_user_achievements_unlocked", "unlocked"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    achievement_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("achievements.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    progress_value: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    unlocked: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default=text("false"))
    unlocked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
