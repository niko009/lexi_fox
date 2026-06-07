from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import Settings, get_settings
from app.core.db import get_db_session
from app.core.security import SessionTokenError, validate_session_token


def get_app_settings() -> Settings:
    return get_settings()


def get_current_user_id(
    settings: Annotated[Settings, Depends(get_app_settings)],
    x_session_token: str | None = Header(default=None, alias="X-Session-Token"),
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
) -> UUID:
    if x_session_token:
        try:
            return validate_session_token(
                token=x_session_token,
                secret_key=settings.session_secret_key,
            )
        except SessionTokenError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=str(exc),
            ) from exc

    if settings.app_env == "local" and x_user_id:
        try:
            return UUID(x_user_id)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="X-User-Id header must be a valid UUID",
            ) from exc

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="X-Session-Token header is required",
    )


SettingsDep = Annotated[Settings, Depends(get_app_settings)]
DbSessionDep = Annotated[Session, Depends(get_db_session)]
CurrentUserIdDep = Annotated[UUID, Depends(get_current_user_id)]
