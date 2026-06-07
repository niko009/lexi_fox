from __future__ import annotations

from datetime import date
from uuid import UUID

from fastapi import APIRouter, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select

from app.core.config import get_settings
from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.models.lesson import ActivityAttempt, DailyLesson
from app.models.user import UserProfile
from app.schemas.speech import SpeakingCheckResponse
from app.services.achievement_service import evaluate_user_achievements
from app.services.ai_feedback_service import AIFeedbackServiceError, generate_ai_feedback
from app.services.daily_goal_service import get_or_create_daily_goal, recompute_daily_goal_progress
from app.services.progression_service import XP_FOR_SPEAKING, apply_xp, get_or_create_daily_stats
from app.services.speaking_service import evaluate_speaking_attempt, extract_missing_words
from app.services.stt_service import STTServiceError, transcribe_audio
from app.services.vocabulary_service import mark_problem_words


router = APIRouter(prefix="/api/speaking", tags=["speaking"])


@router.post("/check", response_model=SpeakingCheckResponse)
async def speaking_check(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
    lesson_id: UUID = Form(...),
    expected_text: str = Form(...),
    file: UploadFile = File(...),
) -> SpeakingCheckResponse:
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

    settings = get_settings()
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    audio_bytes = await file.read()

    try:
        transcription = await transcribe_audio(
            audio_bytes=audio_bytes,
            filename=file.filename or "audio.webm",
            content_type=file.content_type or "application/octet-stream",
            api_url=settings.whisper_api_url,
            api_key=settings.whisper_api_key,
            model=settings.whisper_api_model,
        )
    except STTServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    score, fallback_feedback, error_tags = evaluate_speaking_attempt(
        expected_text=expected_text,
        recognized_text=transcription.text,
    )
    missing_words = extract_missing_words(
        expected_text=expected_text,
        recognized_text=transcription.text,
    )
    feedback = fallback_feedback

    try:
        ai_feedback = await generate_ai_feedback(
            expected_text=expected_text,
            recognized_text=transcription.text,
            score=score,
            error_tags=error_tags,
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
    except AIFeedbackServiceError:
        ai_feedback = None

    if ai_feedback:
        feedback = ai_feedback

    attempt = ActivityAttempt(
        daily_lesson_id=lesson.id,
        activity_type="speaking",
        prompt_text=expected_text,
        expected_answer=expected_text,
        user_answer_text=transcription.text,
        score=score,
        feedback_text=feedback,
        error_tags_json=error_tags,
    )
    db.add(attempt)

    if lesson.status == "new":
        lesson.status = "in_progress"

    mark_problem_words(
        db=db,
        user_id=user_id,
        level=lesson.level,
        words=missing_words,
    )
    apply_xp(
        db=db,
        user_id=user_id,
        xp_amount=XP_FOR_SPEAKING,
        stats_date=lesson.lesson_date or date.today(),
    )
    stats = get_or_create_daily_stats(
        db=db,
        user_id=user_id,
        stats_date=lesson.lesson_date or date.today(),
    )
    stats.speaking_attempts_count += 1
    goal = get_or_create_daily_goal(
        db=db,
        user_id=user_id,
        goal_date=lesson.lesson_date or date.today(),
    )
    recompute_daily_goal_progress(db=db, goal=goal)
    evaluate_user_achievements(db=db, user_id=user_id)

    db.commit()

    return SpeakingCheckResponse(
        recognized_text=transcription.text,
        score=score,
        feedback=feedback,
        error_tags=error_tags,
    )
