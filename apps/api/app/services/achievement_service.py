from __future__ import annotations

from datetime import UTC, datetime
import uuid

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.dialogue import AIDialogueSession
from app.models.lesson import ActivityAttempt, DailyLesson
from app.models.progress import Achievement, UserAchievement
from app.models.user import UserProfile
from app.models.vocabulary import UserVocabulary


ACHIEVEMENT_DEFINITIONS = [
    {
        "code": "first_lesson",
        "title": "First Lesson",
        "description": "Finish your first lesson.",
        "target_value": 1,
        "metric_type": "lessons_completed",
    },
    {
        "code": "first_words",
        "title": "First Words",
        "description": "Learn 10 words.",
        "target_value": 10,
        "metric_type": "words_learned",
    },
    {
        "code": "first_dialogue",
        "title": "First Dialogue",
        "description": "Finish your first AI dialogue.",
        "target_value": 1,
        "metric_type": "dialogues_completed",
    },
    {
        "code": "speaker",
        "title": "Speaker",
        "description": "Complete 25 speaking exercises.",
        "target_value": 25,
        "metric_type": "speaking_completed",
    },
    {
        "code": "consistency",
        "title": "Consistency",
        "description": "Keep a 3-day streak.",
        "target_value": 3,
        "metric_type": "streak_days",
    },
    {
        "code": "dedicated_learner",
        "title": "Dedicated Learner",
        "description": "Keep a 7-day streak.",
        "target_value": 7,
        "metric_type": "streak_days",
    },
    {
        "code": "vocabulary_builder",
        "title": "Vocabulary Builder",
        "description": "Learn 50 words.",
        "target_value": 50,
        "metric_type": "words_learned",
    },
    {
        "code": "brave_speaker",
        "title": "Brave Speaker",
        "description": "Finish 10 AI dialogues.",
        "target_value": 10,
        "metric_type": "dialogues_completed",
    },
]


def ensure_achievement_seed(*, db: Session) -> list[Achievement]:
    achievements: list[Achievement] = []
    for definition in ACHIEVEMENT_DEFINITIONS:
        achievement = db.scalar(
            select(Achievement).where(Achievement.code == definition["code"])
        )
        if achievement is None:
            achievement = Achievement(**definition)
            db.add(achievement)
            db.flush()
        achievements.append(achievement)
    return achievements


def evaluate_user_achievements(
    *,
    db: Session,
    user_id: uuid.UUID,
) -> list[UserAchievement]:
    achievements = ensure_achievement_seed(db=db)
    unlocked_now: list[UserAchievement] = []

    for achievement in achievements:
        user_achievement = db.scalar(
            select(UserAchievement).where(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement.id,
            )
        )
        if user_achievement is None:
            user_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=achievement.id,
            )
            db.add(user_achievement)
            db.flush()

        progress_value = compute_metric_value(
            db=db,
            user_id=user_id,
            metric_type=achievement.metric_type,
        )
        user_achievement.progress_value = progress_value

        if not user_achievement.unlocked and progress_value >= achievement.target_value:
            user_achievement.unlocked = True
            user_achievement.unlocked_at = datetime.now(tz=UTC)
            unlocked_now.append(user_achievement)

    return unlocked_now


def compute_metric_value(
    *,
    db: Session,
    user_id: uuid.UUID,
    metric_type: str,
) -> int:
    if metric_type == "lessons_completed":
        value = db.scalar(
            select(func.count())
            .select_from(DailyLesson)
            .where(
                DailyLesson.user_id == user_id,
                DailyLesson.status == "completed",
            )
        )
        return int(value or 0)

    if metric_type == "words_learned":
        value = db.scalar(
            select(func.count())
            .select_from(UserVocabulary)
            .where(UserVocabulary.user_id == user_id)
        )
        return int(value or 0)

    if metric_type == "dialogues_completed":
        value = db.scalar(
            select(func.count())
            .select_from(AIDialogueSession)
            .where(
                AIDialogueSession.user_id == user_id,
                AIDialogueSession.status == "completed",
            )
        )
        return int(value or 0)

    if metric_type == "speaking_completed":
        value = db.scalar(
            select(func.count())
            .select_from(ActivityAttempt)
            .join(DailyLesson, ActivityAttempt.daily_lesson_id == DailyLesson.id)
            .where(
                DailyLesson.user_id == user_id,
                ActivityAttempt.activity_type == "speaking",
            )
        )
        return int(value or 0)

    if metric_type == "streak_days":
        profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
        return int(profile.current_streak if profile is not None else 0)

    return 0


def get_recent_unlocked_titles(
    *,
    db: Session,
    user_id: uuid.UUID,
    limit: int = 5,
) -> list[str]:
    rows = db.execute(
        select(Achievement.title)
        .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
        .where(
            UserAchievement.user_id == user_id,
            UserAchievement.unlocked.is_(True),
        )
        .order_by(UserAchievement.unlocked_at.desc())
        .limit(limit)
    ).all()
    return [row[0] for row in rows]
