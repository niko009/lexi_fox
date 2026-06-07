from __future__ import annotations

from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field


ProfileType = Literal["adult", "child"]
LearningLevel = Literal["beginner", "elementary", "intermediate"]
AIProvider = Literal["auto", "gemini", "openrouter", "zai"]


class ProfileUpsertRequest(BaseModel):
    profile_type: ProfileType
    display_name: str = Field(min_length=1, max_length=120)
    level: LearningLevel
    ai_provider: AIProvider = "auto"


class ProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    profile_type: ProfileType
    display_name: str
    level: LearningLevel
    ui_language: str
    ai_provider: AIProvider
    current_streak: int
    total_xp: int
    current_level_number: int
    level_progress_xp: int
    next_level_xp: int
    last_lesson_date: date | None
