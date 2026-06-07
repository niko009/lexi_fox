from __future__ import annotations

import re
from difflib import SequenceMatcher


def evaluate_speaking_attempt(
    *,
    expected_text: str,
    recognized_text: str,
) -> tuple[int, str, list[str]]:
    expected_normalized = _normalize_text(expected_text)
    recognized_normalized = _normalize_text(recognized_text)

    score = int(round(SequenceMatcher(None, expected_normalized, recognized_normalized).ratio() * 100))
    error_tags = _build_error_tags(expected_normalized, recognized_normalized)
    feedback = _build_feedback(expected_text, recognized_text, score, error_tags)

    return score, feedback, error_tags


def extract_missing_words(
    *,
    expected_text: str,
    recognized_text: str,
) -> list[str]:
    expected_words = _normalize_text(expected_text).split()
    recognized_words = _normalize_text(recognized_text).split()
    return [word for word in expected_words if word not in recognized_words]


def _normalize_text(text: str) -> str:
    lowered = text.lower().strip()
    lowered = re.sub(r"[^a-z0-9\s']", " ", lowered)
    lowered = re.sub(r"\s+", " ", lowered)
    return lowered


def _build_error_tags(expected_text: str, recognized_text: str) -> list[str]:
    expected_words = expected_text.split()
    recognized_words = recognized_text.split()

    missing_words = [word for word in expected_words if word not in recognized_words]
    extra_words = [word for word in recognized_words if word not in expected_words]

    error_tags: list[str] = []
    if missing_words:
        error_tags.append("missing_words")
    if extra_words:
        error_tags.append("extra_words")
    if expected_text == recognized_text:
        return error_tags
    if not error_tags:
        error_tags.append("word_order_or_pronunciation")

    return error_tags


def _build_feedback(
    expected_text: str,
    recognized_text: str,
    score: int,
    error_tags: list[str],
) -> str:
    if score >= 95:
        return "Excellent. Your phrase matches the target very closely."
    if score >= 80:
        return f"Good job. Try to say it even more clearly: {expected_text}"
    if "missing_words" in error_tags:
        return f"You missed part of the phrase. Try again: {expected_text}"
    if "extra_words" in error_tags:
        return f"Keep it closer to the target phrase: {expected_text}"
    return f"Try again and compare your answer with the target phrase: {expected_text}"
