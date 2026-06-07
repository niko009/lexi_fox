from __future__ import annotations

from datetime import UTC, date, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.core.config import get_settings
from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.models.dialogue import AIDialogueSession, AIDialogueTurn
from app.models.lesson import DailyLesson
from app.models.user import UserProfile
from app.schemas.dialogue import (
    DialogueStartRequest,
    DialogueStartResponse,
    DialogueTurnRequest,
    DialogueTurnResponse,
)
from app.services.ai_dialogue_service import (
    MAX_DIALOGUE_USER_TURNS,
    build_dialogue_feedback,
    generate_dialogue_reply,
)
from app.services.achievement_service import evaluate_user_achievements
from app.services.daily_goal_service import get_or_create_daily_goal, recompute_daily_goal_progress
from app.services.progression_service import XP_FOR_DIALOGUE, apply_xp, get_or_create_daily_stats


router = APIRouter(prefix="/api/dialogue", tags=["dialogue"])


@router.post("/start", response_model=DialogueStartResponse)
async def start_dialogue(
    payload: DialogueStartRequest,
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> DialogueStartResponse:
    lesson = db.scalar(
        select(DailyLesson).where(
            DailyLesson.id == payload.lesson_id,
            DailyLesson.user_id == user_id,
        )
    )
    if lesson is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="lesson not found",
        )

    settings = get_settings()
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    ai_reply = await generate_dialogue_reply(
        topic=payload.topic,
        history=[],
        ai_provider=profile.ai_provider if profile is not None else "auto",
        gemini_api_key=settings.gemini_api_key,
        gemini_model=settings.gemini_model,
        gemini_api_url=settings.gemini_api_url,
        openrouter_api_key=settings.openrouter_api_key,
        openrouter_model=settings.openrouter_model,
        openrouter_api_url=settings.openrouter_api_url,
        zai_api_key=settings.zai_api_key,
        zai_model=settings.zai_model,
        zai_api_url=settings.zai_api_url,
    )

    session = AIDialogueSession(
        user_id=user_id,
        daily_lesson_id=lesson.id,
        topic=payload.topic,
        status="in_progress",
    )
    db.add(session)
    db.flush()

    db.add(
        AIDialogueTurn(
            session_id=session.id,
            speaker="ai",
            text=ai_reply,
        )
    )
    db.commit()
    db.refresh(session)

    return DialogueStartResponse(
        session_id=session.id,
        ai_reply=ai_reply,
        done=False,
    )


@router.post("/{session_id}/turn", response_model=DialogueTurnResponse)
async def dialogue_turn(
    session_id: UUID,
    payload: DialogueTurnRequest,
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> DialogueTurnResponse:
    session = db.scalar(
        select(AIDialogueSession).where(
            AIDialogueSession.id == session_id,
            AIDialogueSession.user_id == user_id,
        )
    )
    if session is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="dialogue session not found",
        )

    if session.status == "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="dialogue session is already completed",
        )

    db.add(
        AIDialogueTurn(
            session_id=session.id,
            speaker="user",
            text=payload.user_text,
        )
    )
    db.flush()

    history_rows = db.execute(
        select(AIDialogueTurn)
        .where(AIDialogueTurn.session_id == session.id)
        .order_by(AIDialogueTurn.created_at.asc())
    ).scalars().all()
    history = [{"speaker": row.speaker, "text": row.text} for row in history_rows]

    settings = get_settings()
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    ai_reply = await generate_dialogue_reply(
        topic=session.topic,
        history=history,
        ai_provider=profile.ai_provider if profile is not None else "auto",
        gemini_api_key=settings.gemini_api_key,
        gemini_model=settings.gemini_model,
        gemini_api_url=settings.gemini_api_url,
        openrouter_api_key=settings.openrouter_api_key,
        openrouter_model=settings.openrouter_model,
        openrouter_api_url=settings.openrouter_api_url,
        zai_api_key=settings.zai_api_key,
        zai_model=settings.zai_model,
        zai_api_url=settings.zai_api_url,
    )

    db.add(
        AIDialogueTurn(
            session_id=session.id,
            speaker="ai",
            text=ai_reply,
            feedback_text=build_dialogue_feedback(payload.user_text),
        )
    )

    # Count current user turns after saving the new user message.
    user_turn_total = sum(1 for item in history if item["speaker"] == "user")
    if session.daily_lesson_id is not None:
        lesson = db.get(DailyLesson, session.daily_lesson_id)
        stats_date = lesson.lesson_date if lesson is not None else date.today()
    else:
        lesson = None
        stats_date = date.today()
    stats = get_or_create_daily_stats(db=db, user_id=user_id, stats_date=stats_date)
    stats.ai_dialogue_turns_count += 1

    done = user_turn_total >= MAX_DIALOGUE_USER_TURNS
    if done:
        session.status = "completed"
        session.completed_at = datetime.now(tz=UTC)
        session.summary_text = f"Completed short dialogue about {session.topic}."
        apply_xp(
            db=db,
            user_id=user_id,
            xp_amount=XP_FOR_DIALOGUE,
            stats_date=stats_date,
        )
        goal = get_or_create_daily_goal(db=db, user_id=user_id, goal_date=stats_date)
        recompute_daily_goal_progress(db=db, goal=goal)
        evaluate_user_achievements(db=db, user_id=user_id)

    db.commit()

    return DialogueTurnResponse(
        user_text=payload.user_text,
        feedback=build_dialogue_feedback(payload.user_text),
        ai_reply=ai_reply,
        done=done,
    )
