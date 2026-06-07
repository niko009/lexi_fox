from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.models.user import User, UserProfile
from app.schemas.profile import ProfileResponse, ProfileUpsertRequest


router = APIRouter(prefix="/api/profile", tags=["profile"])


def serialize_profile(profile: UserProfile) -> ProfileResponse:
    return ProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        profile_type=profile.profile_type,
        display_name=profile.display_name,
        level=profile.level,
        ui_language=profile.ui_language,
        ai_provider=profile.ai_provider,
        current_streak=profile.current_streak,
        total_xp=profile.total_xp,
        current_level_number=profile.current_level_number,
        level_progress_xp=profile.level_progress_xp,
        next_level_xp=profile.next_level_xp,
        last_lesson_date=profile.last_lesson_date,
    )


@router.get("", response_model=ProfileResponse)
def get_profile(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> ProfileResponse:
    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="profile not found",
        )

    return serialize_profile(profile)


@router.post("", response_model=ProfileResponse)
def upsert_profile(
    payload: ProfileUpsertRequest,
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> ProfileResponse:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="user not found",
        )

    profile = db.scalar(select(UserProfile).where(UserProfile.user_id == user_id))
    if profile is None:
        profile = UserProfile(
            user_id=user_id,
            profile_type=payload.profile_type,
            display_name=payload.display_name,
            level=payload.level,
            ai_provider=payload.ai_provider,
        )
        db.add(profile)
        db.flush()
    else:
        profile.profile_type = payload.profile_type
        profile.display_name = payload.display_name
        profile.level = payload.level
        profile.ai_provider = payload.ai_provider

    db.commit()
    db.refresh(profile)

    return serialize_profile(profile)
