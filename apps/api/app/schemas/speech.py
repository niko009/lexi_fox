from __future__ import annotations

from pydantic import BaseModel, Field


class TTSRequest(BaseModel):
    text: str = Field(min_length=1, max_length=500)
    voice: str | None = None


class STTResponse(BaseModel):
    text: str
    confidence: float


class SpeakingCheckResponse(BaseModel):
    recognized_text: str
    score: int
    feedback: str
    error_tags: list[str]
