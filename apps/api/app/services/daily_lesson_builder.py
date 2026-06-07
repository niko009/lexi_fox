from __future__ import annotations

from copy import deepcopy

from app.models.user import UserMemory, UserProfile
from app.services.lesson_template_loader import choose_template


def _extract_problem_words(user_memory: UserMemory | None) -> list[str]:
    if user_memory is None:
        return []

    problem_words: list[str] = []
    for item in user_memory.problem_words_json:
        if isinstance(item, str):
            problem_words.append(item)
        elif isinstance(item, dict) and isinstance(item.get("word"), str):
            problem_words.append(item["word"])

    return problem_words[:3]


def build_daily_lesson_payload(
    profile: UserProfile,
    user_memory: UserMemory | None,
) -> dict:
    template = deepcopy(choose_template(profile.level))
    review_words = _extract_problem_words(user_memory)

    template["review_words"] = review_words
    template["personalization"] = {
        "source": "structured_templates_plus_memory",
        "review_words_count": len(review_words),
    }

    return template
