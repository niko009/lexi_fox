from __future__ import annotations

from pydantic import BaseModel


class DailyGoalProgressSnapshot(BaseModel):
    target_words: int
    done_words: int
    target_speaking: int
    done_speaking: int
    target_dialogues: int
    done_dialogues: int
    completed: bool


class ProgressSummaryResponse(BaseModel):
    level: str
    level_number: int
    level_progress_xp: int
    next_level_xp: int
    current_streak: int
    total_xp: int
    learned_words: int
    problem_words: int
    daily_goal_completed: bool
    daily_goal: DailyGoalProgressSnapshot
    comparison_hint: str | None
    recent_achievements: list[str]
