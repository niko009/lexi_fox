from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class DialogueStartRequest(BaseModel):
    lesson_id: UUID
    topic: str


class DialogueStartResponse(BaseModel):
    session_id: UUID
    ai_reply: str
    done: bool


class DialogueTurnRequest(BaseModel):
    user_text: str


class DialogueTurnResponse(BaseModel):
    user_text: str
    feedback: str
    ai_reply: str
    done: bool
