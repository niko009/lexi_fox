from __future__ import annotations

from datetime import date
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel


LessonStatus = Literal["new", "in_progress", "completed"]


class TodayLessonResponse(BaseModel):
    lesson_id: UUID
    lesson_date: date
    title: str
    level: str
    status: LessonStatus
    template_id: str
    topic: str
    target_words: list[dict[str, Any]]
    review_words: list[str]
    activities: list[dict[str, Any]]
