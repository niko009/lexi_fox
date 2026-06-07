from __future__ import annotations

from datetime import date
from uuid import UUID

from pydantic import BaseModel


class DailyGoalResponse(BaseModel):
    id: UUID
    date: date
    target_words: int
    target_speaking: int
    target_dialogues: int
    done_words: int
    done_speaking: int
    done_dialogues: int
    completed: bool
