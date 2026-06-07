from __future__ import annotations

from datetime import date

from fastapi import APIRouter

from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.schemas.goals import DailyGoalResponse
from app.services.daily_goal_service import get_or_create_daily_goal, recompute_daily_goal_progress


router = APIRouter(prefix="/api/goals", tags=["goals"])


@router.get("/today", response_model=DailyGoalResponse)
def get_today_goal(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> DailyGoalResponse:
    goal = get_or_create_daily_goal(
        db=db,
        user_id=user_id,
        goal_date=date.today(),
    )
    goal = recompute_daily_goal_progress(db=db, goal=goal)
    db.commit()
    db.refresh(goal)

    return DailyGoalResponse(
        id=goal.id,
        date=goal.date,
        target_words=goal.target_words,
        target_speaking=goal.target_speaking,
        target_dialogues=goal.target_dialogues,
        done_words=goal.done_words,
        done_speaking=goal.done_speaking,
        done_dialogues=goal.done_dialogues,
        completed=goal.completed,
    )
