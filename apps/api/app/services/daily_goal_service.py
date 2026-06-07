from __future__ import annotations

from datetime import date
import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.dialogue import AIDialogueSession
from app.models.lesson import ActivityAttempt, DailyLesson
from app.models.progress import DailyGoal


def get_or_create_daily_goal(
    *,
    db: Session,
    user_id: uuid.UUID,
    goal_date: date,
) -> DailyGoal:
    goal = db.scalar(
        select(DailyGoal).where(
            DailyGoal.user_id == user_id,
            DailyGoal.date == goal_date,
        )
    )
    if goal is None:
        goal = DailyGoal(
            user_id=user_id,
            date=goal_date,
        )
        db.add(goal)
        db.flush()
    return goal


def recompute_daily_goal_progress(
    *,
    db: Session,
    goal: DailyGoal,
) -> DailyGoal:
    goal.done_words = _count_words_for_day(db=db, user_id=goal.user_id, goal_date=goal.date)
    goal.done_speaking = _count_speaking_for_day(db=db, user_id=goal.user_id, goal_date=goal.date)
    goal.done_dialogues = _count_dialogues_for_day(db=db, user_id=goal.user_id, goal_date=goal.date)
    goal.completed = (
        goal.done_words >= goal.target_words
        and goal.done_speaking >= goal.target_speaking
        and goal.done_dialogues >= goal.target_dialogues
    )
    return goal


def _count_words_for_day(*, db: Session, user_id: uuid.UUID, goal_date: date) -> int:
    lessons = db.execute(
        select(DailyLesson.lesson_payload_json)
        .where(
            DailyLesson.user_id == user_id,
            DailyLesson.lesson_date == goal_date,
        )
    ).scalars().all()
    total_words = 0
    for payload in lessons:
        if isinstance(payload, dict):
            total_words += len(payload.get("target_words", []))
    return total_words


def _count_speaking_for_day(*, db: Session, user_id: uuid.UUID, goal_date: date) -> int:
    count = db.scalar(
        select(func.count())
        .select_from(ActivityAttempt)
        .join(DailyLesson, ActivityAttempt.daily_lesson_id == DailyLesson.id)
        .where(
            DailyLesson.user_id == user_id,
            DailyLesson.lesson_date == goal_date,
            ActivityAttempt.activity_type == "speaking",
        )
    )
    return int(count or 0)


def _count_dialogues_for_day(*, db: Session, user_id: uuid.UUID, goal_date: date) -> int:
    count = db.scalar(
        select(func.count())
        .select_from(AIDialogueSession)
        .join(DailyLesson, AIDialogueSession.daily_lesson_id == DailyLesson.id)
        .where(
            DailyLesson.user_id == user_id,
            DailyLesson.lesson_date == goal_date,
            AIDialogueSession.status == "completed",
        )
    )
    return int(count or 0)
