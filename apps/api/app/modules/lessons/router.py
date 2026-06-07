from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.models.lesson import DailyLesson
from app.models.user import User, UserMemory, UserProfile
from app.schemas.lesson import TodayLessonResponse
from app.services.achievement_service import evaluate_user_achievements
from app.services.daily_lesson_builder import build_daily_lesson_payload
from app.services.daily_goal_service import get_or_create_daily_goal, recompute_daily_goal_progress
from app.services.progression_service import (
    XP_FOR_LESSON,
    XP_FOR_NEW_WORD,
    apply_xp,
    get_or_create_daily_stats,
    update_lesson_streak,
)
from app.services.vocabulary_service import sync_lesson_vocabulary


router = APIRouter(prefix="/api/lessons", tags=["lessons"])


def _serialize_lesson(lesson: DailyLesson) -> TodayLessonResponse:
    payload = lesson.lesson_payload_json
    return TodayLessonResponse(
        lesson_id=lesson.id,
        lesson_date=lesson.lesson_date,
        title=lesson.title,
        level=lesson.level,
        status=lesson.status,
        template_id=payload["template_id"],
        topic=payload["topic"],
        target_words=payload.get("target_words", []),
        review_words=payload.get("review_words", []),
        activities=payload.get("activities", []),
    )


@router.get("/today", response_model=TodayLessonResponse)
def get_today_lesson(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> TodayLessonResponse:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found",
        )

    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="profile not found",
        )

    today = date.today()
    lesson = db.scalar(
        select(DailyLesson).where(
            DailyLesson.user_id == user_id,
            DailyLesson.lesson_date == today,
        )
    )
    if lesson is not None:
        return _serialize_lesson(lesson)

    user_memory = db.scalar(select(UserMemory).where(UserMemory.user_id == user_id))
    payload = build_daily_lesson_payload(profile=profile, user_memory=user_memory)

    lesson = DailyLesson(
        user_id=user_id,
        lesson_date=today,
        level=profile.level,
        title=payload["title"],
        lesson_payload_json=payload,
        status="new",
    )
    db.add(lesson)
    created_words = sync_lesson_vocabulary(
        db=db,
        user_id=user_id,
        level=profile.level,
        target_words=payload.get("target_words", []),
    )
    apply_xp(
        db=db,
        user_id=user_id,
        xp_amount=created_words * XP_FOR_NEW_WORD,
        stats_date=today,
    )
    stats = get_or_create_daily_stats(db=db, user_id=user_id, stats_date=today)
    stats.new_words_count += created_words
    goal = get_or_create_daily_goal(db=db, user_id=user_id, goal_date=today)
    recompute_daily_goal_progress(db=db, goal=goal)
    evaluate_user_achievements(db=db, user_id=user_id)
    db.commit()
    db.refresh(lesson)

    return _serialize_lesson(lesson)


@router.post("/{lesson_id}/complete", response_model=TodayLessonResponse)
def complete_lesson(
    lesson_id: UUID,
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> TodayLessonResponse:
    lesson = db.scalar(
        select(DailyLesson).where(
            DailyLesson.id == lesson_id,
            DailyLesson.user_id == user_id,
        )
    )
    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="lesson not found",
        )
    if lesson.status == "completed":
        return _serialize_lesson(lesson)

    lesson.status = "completed"
    stats = get_or_create_daily_stats(db=db, user_id=user_id, stats_date=lesson.lesson_date)
    stats.completed_lesson = True
    lesson.completed_at = lesson.completed_at or datetime.now(tz=UTC)

    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="profile not found",
        )

    streak_bonus_xp = update_lesson_streak(profile=profile, lesson_date=lesson.lesson_date)
    apply_xp(
        db=db,
        user_id=user_id,
        xp_amount=XP_FOR_LESSON,
        stats_date=lesson.lesson_date,
    )
    if streak_bonus_xp > 0:
        apply_xp(
            db=db,
            user_id=user_id,
            xp_amount=streak_bonus_xp,
            stats_date=lesson.lesson_date,
        )

    goal = get_or_create_daily_goal(db=db, user_id=user_id, goal_date=lesson.lesson_date)
    recompute_daily_goal_progress(db=db, goal=goal)

    evaluate_user_achievements(db=db, user_id=user_id)
    db.commit()
    db.refresh(lesson)
    return _serialize_lesson(lesson)
