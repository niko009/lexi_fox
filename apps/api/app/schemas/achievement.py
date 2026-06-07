from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class AchievementProgressResponse(BaseModel):
    achievement_id: UUID
    code: str
    title: str
    description: str
    metric_type: str
    target_value: int
    progress_value: int
    unlocked: bool
    unlocked_at: datetime | None
