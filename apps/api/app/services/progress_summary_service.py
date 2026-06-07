from __future__ import annotations

from datetime import date, timedelta
import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.progress import DailyStats
from app.models.user import UserProfile
from app.models.vocabulary import UserVocabulary
from app.schemas.progress import DailyGoalProgressSnapshot, ProgressSummaryResponse
from app.services.achievement_service import get_recent_unlocked_titles
from app.services.daily_goal_service import get_or_create_daily_goal, recompute_daily_goal_progress


def build_progress_summary(
    *,
    db: Session,
    user_id: uuid.UUID,
) -> ProgressSummaryResponse:
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        raise ValueError("profile not found")

    today = date.today()
    goal = get_or_create_daily_goal(db=db, user_id=user_id, goal_date=today)
    goal = recompute_daily_goal_progress(db=db, goal=goal)

    learned_words = int(
        db.scalar(
            select(func.count())
            .select_from(UserVocabulary)
            .where(UserVocabulary.user_id == user_id)
        )
        or 0
    )
    problem_words = int(
        db.scalar(
            select(func.count())
            .select_from(UserVocabulary)
            .where(
                UserVocabulary.user_id == user_id,
                UserVocabulary.status == "problem",
            )
        )
        or 0
    )

    comparison_hint = build_comparison_hint(
        db=db,
        user_id=user_id,
        level=profile.level,
        summary_date=today,
    )

    return ProgressSummaryResponse(
        level=profile.level,
        level_number=profile.current_level_number,
        level_progress_xp=profile.level_progress_xp,
        next_level_xp=profile.next_level_xp,
        current_streak=profile.current_streak,
        total_xp=profile.total_xp,
        learned_words=learned_words,
        problem_words=problem_words,
        daily_goal_completed=goal.completed,
        daily_goal=DailyGoalProgressSnapshot(
            target_words=goal.target_words,
            done_words=goal.done_words,
            target_speaking=goal.target_speaking,
            done_speaking=goal.done_speaking,
            target_dialogues=goal.target_dialogues,
            done_dialogues=goal.done_dialogues,
            completed=goal.completed,
        ),
        comparison_hint=comparison_hint,
        recent_achievements=get_recent_unlocked_titles(db=db, user_id=user_id),
    )


def build_comparison_hint(
    *,
    db: Session,
    user_id: uuid.UUID,
    level: str,
    summary_date: date,
) -> str | None:
    week_start = summary_date - timedelta(days=6)
    rows = db.execute(
        select(
            UserProfile.user_id,
            func.coalesce(func.sum(DailyStats.xp_earned), 0).label("weekly_xp"),
        )
        .select_from(UserProfile)
        .outerjoin(
            DailyStats,
            (DailyStats.user_id == UserProfile.user_id)
            & (DailyStats.date >= week_start)
            & (DailyStats.date <= summary_date),
        )
        .where(UserProfile.level == level)
        .group_by(UserProfile.user_id)
    ).all()

    if len(rows) < 5:
        return None

    ranked_scores = sorted(int(row.weekly_xp or 0) for row in rows)
    current_score = next(
        (int(row.weekly_xp or 0) for row in rows if row.user_id == user_id),
        None,
    )
    if current_score is None:
        return None

    lower_or_equal_count = sum(1 for score in ranked_scores if score <= current_score)
    percentile = int(round((lower_or_equal_count / len(ranked_scores)) * 100))
    percentile = max(1, min(percentile, 99))
    return f"Ты входишь в топ {100 - percentile + 1}% по активности за неделю."
