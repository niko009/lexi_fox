from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel


VocabularyStatus = Literal["new", "learning", "learned", "problem"]


class VocabularyItemResponse(BaseModel):
    vocabulary_item_id: UUID
    word: str
    translation: str
    level: str
    status: VocabularyStatus
    times_seen: int
    times_correct: int
    times_wrong: int
    last_seen_at: datetime | None


class ProblemVocabularyResponse(BaseModel):
    words: list[str]
