from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.progress import DailyStats
from app.models.user import UserProfile


XP_FOR_LESSON = 25
XP_FOR_NEW_WORD = 3
XP_FOR_SPEAKING = 10
XP_FOR_DIALOGUE = 15
STREAK_BONUS_XP = {
    7: 25,
    14: 50,
    30: 100,
}

LEVEL_THRESHOLDS = [
    0,
    40,
    100,
    180,
    280,
    400,
    540,
    700,
    880,
    1080,
]


@dataclass(slots=True)
class LevelState:
    level_number: int
    current_level_start_xp: int
    next_level_total_xp: int
    level_progress_xp: int


def apply_xp(
    *,
    db: Session,
    user_id: uuid.UUID,
    xp_amount: int,
    stats_date: date,
) -> UserProfile:
    if xp_amount <= 0:
        return db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))

    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        raise ValueError("profile not found for xp update")

    profile.total_xp += xp_amount
    level_state = calculate_level_state(profile.total_xp)
    profile.current_level_number = level_state.level_number
    profile.level_progress_xp = level_state.level_progress_xp
    profile.next_level_xp = level_state.next_level_total_xp

    daily_stats = db.scalar(
        select(DailyStats).where(
            DailyStats.user_id == user_id,
            DailyStats.date == stats_date,
        )
    )
    if daily_stats is None:
        daily_stats = DailyStats(user_id=user_id, date=stats_date)
        db.add(daily_stats)
        db.flush()

    daily_stats.xp_earned += xp_amount
    return profile


def get_or_create_daily_stats(
    *,
    db: Session,
    user_id: uuid.UUID,
    stats_date: date,
) -> DailyStats:
    daily_stats = db.scalar(
        select(DailyStats).where(
            DailyStats.user_id == user_id,
            DailyStats.date == stats_date,
        )
    )
    if daily_stats is None:
        daily_stats = DailyStats(user_id=user_id, date=stats_date)
        db.add(daily_stats)
        db.flush()
    return daily_stats


def update_lesson_streak(
    *,
    profile: UserProfile,
    lesson_date: date,
) -> int:
    if profile.last_lesson_date is None:
        profile.current_streak = 1
    else:
        day_delta = (lesson_date - profile.last_lesson_date).days
        if day_delta <= 0:
            return 0
        if day_delta == 1:
            profile.current_streak += 1
        else:
            profile.current_streak = 1

    profile.last_lesson_date = lesson_date
    return STREAK_BONUS_XP.get(profile.current_streak, 0)


def calculate_level_state(total_xp: int) -> LevelState:
    thresholds = _expand_thresholds(total_xp)
    level_number = 1
    current_level_start_xp = thresholds[0]
    next_level_total_xp = thresholds[1]

    for index in range(1, len(thresholds)):
        if total_xp < thresholds[index]:
            level_number = index
            current_level_start_xp = thresholds[index - 1]
            next_level_total_xp = thresholds[index]
            break
    else:
        level_number = len(thresholds) - 1
        current_level_start_xp = thresholds[-2]
        next_level_total_xp = thresholds[-1]

    return LevelState(
        level_number=level_number,
        current_level_start_xp=current_level_start_xp,
        next_level_total_xp=next_level_total_xp,
        level_progress_xp=total_xp - current_level_start_xp,
    )


def _expand_thresholds(total_xp: int) -> list[int]:
    thresholds = LEVEL_THRESHOLDS[:]
    while thresholds[-1] <= total_xp + 200:
        step = thresholds[-1] - thresholds[-2]
        thresholds.append(thresholds[-1] + step + 20)
    return thresholds
