from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field


class TelegramAuthRequest(BaseModel):
    init_data: str = Field(min_length=1)


class TelegramAuthResponse(BaseModel):
    user_id: UUID
    profile_exists: bool
    session_token: str
