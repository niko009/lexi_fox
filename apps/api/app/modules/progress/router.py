from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.models.progress import Achievement, UserAchievement
from app.models.user import User
from app.schemas.achievement import AchievementProgressResponse
from app.schemas.progress import ProgressSummaryResponse
from app.services.achievement_service import ensure_achievement_seed, evaluate_user_achievements
from app.services.progress_summary_service import build_progress_summary


router = APIRouter(prefix="/api/achievements", tags=["achievements"])


summary_router = APIRouter(prefix="/api/progress", tags=["progress"])


def _ensure_user_exists(
    *,
    db: DbSessionDep,
    user_id,
) -> None:
    if db.get(User, user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found",
        )


@summary_router.get("", response_model=ProgressSummaryResponse)
def get_progress_summary(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> ProgressSummaryResponse:
    _ensure_user_exists(db=db, user_id=user_id)
    ensure_achievement_seed(db=db)
    evaluate_user_achievements(db=db, user_id=user_id)
    db.flush()

    try:
        summary = build_progress_summary(db=db, user_id=user_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    db.commit()
    return summary


@router.get("", response_model=list[AchievementProgressResponse])
def get_achievements(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> list[AchievementProgressResponse]:
    _ensure_user_exists(db=db, user_id=user_id)
    ensure_achievement_seed(db=db)
    evaluate_user_achievements(db=db, user_id=user_id)
    db.flush()
    db.commit()

    rows = db.execute(
        select(Achievement, UserAchievement)
        .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
        .where(UserAchievement.user_id == user_id)
        .order_by(Achievement.created_at.asc())
    ).all()

    return [
        AchievementProgressResponse(
            achievement_id=achievement.id,
            code=achievement.code,
            title=achievement.title,
            description=achievement.description,
            metric_type=achievement.metric_type,
            target_value=achievement.target_value,
            progress_value=user_achievement.progress_value,
            unlocked=user_achievement.unlocked,
            unlocked_at=user_achievement.unlocked_at,
        )
        for achievement, user_achievement in rows
    ]
