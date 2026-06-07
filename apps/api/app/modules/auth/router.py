from __future__ import annotations

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.core.config import get_settings
from app.core.deps import DbSessionDep
from app.core.security import (
    SessionTokenError,
    TelegramInitDataError,
    create_session_token,
    validate_telegram_init_data,
)
from app.models.user import User, UserProfile
from app.schemas.auth import TelegramAuthRequest, TelegramAuthResponse


router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/telegram", response_model=TelegramAuthResponse)
def telegram_auth(
    payload: TelegramAuthRequest,
    db: DbSessionDep,
) -> TelegramAuthResponse:
    settings = get_settings()

    try:
        init_data = validate_telegram_init_data(
            init_data=payload.init_data,
            bot_token=settings.telegram_bot_token,
            max_age_seconds=settings.telegram_auth_max_age_seconds,
        )
    except TelegramInitDataError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(exc),
        ) from exc

    user = db.scalar(
        select(User).where(User.telegram_user_id == init_data.user.id)
    )
    if user is None:
        user = User(
            telegram_user_id=init_data.user.id,
            telegram_username=init_data.user.username,
            first_name=init_data.user.first_name,
        )
        db.add(user)
        db.flush()
    else:
        user.telegram_username = init_data.user.username
        user.first_name = init_data.user.first_name

    profile_exists = db.scalar(
        select(UserProfile.id).where(UserProfile.user_id == user.id)
    ) is not None

    db.commit()
    db.refresh(user)

    try:
        session_token = create_session_token(
            user_id=user.id,
            secret_key=settings.session_secret_key,
        )
    except SessionTokenError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc

    return TelegramAuthResponse(
        user_id=user.id,
        profile_exists=profile_exists,
        session_token=session_token,
    )
