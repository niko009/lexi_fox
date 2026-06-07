from __future__ import annotations

from datetime import UTC, datetime
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import UserMemory
from app.models.vocabulary import UserVocabulary, VocabularyItem


def sync_lesson_vocabulary(
    *,
    db: Session,
    user_id: uuid.UUID,
    level: str,
    target_words: list[dict],
) -> int:
    created_count = 0
    for item in target_words:
        word = item.get("word")
        translation = item.get("translation")
        if not isinstance(word, str) or not isinstance(translation, str):
            continue

        vocabulary_item = db.scalar(
            select(VocabularyItem).where(
                VocabularyItem.word == word,
                VocabularyItem.level == level,
            )
        )
        if vocabulary_item is None:
            vocabulary_item = VocabularyItem(
                word=word,
                translation=translation,
                example_text=item.get("example_text"),
                level=level,
            )
            db.add(vocabulary_item)
            db.flush()

        user_vocabulary = db.scalar(
            select(UserVocabulary).where(
                UserVocabulary.user_id == user_id,
                UserVocabulary.vocabulary_item_id == vocabulary_item.id,
            )
        )
        if user_vocabulary is None:
            db.add(
                UserVocabulary(
                    user_id=user_id,
                    vocabulary_item_id=vocabulary_item.id,
                    status="new",
                    times_seen=1,
                    last_seen_at=datetime.now(tz=UTC),
                )
            )
            created_count += 1

    return created_count


def mark_problem_words(
    *,
    db: Session,
    user_id: uuid.UUID,
    level: str,
    words: list[str],
) -> None:
    if not words:
        return

    normalized_words = []
    seen: set[str] = set()
    for word in words:
        cleaned = word.strip().lower()
        if cleaned and cleaned not in seen:
            normalized_words.append(cleaned)
            seen.add(cleaned)

    if not normalized_words:
        return

    for word in normalized_words:
        vocabulary_item = db.scalar(
            select(VocabularyItem).where(
                VocabularyItem.word == word,
                VocabularyItem.level == level,
            )
        )
        if vocabulary_item is None:
            vocabulary_item = VocabularyItem(
                word=word,
                translation=word,
                level=level,
            )
            db.add(vocabulary_item)
            db.flush()

        user_vocabulary = db.scalar(
            select(UserVocabulary).where(
                UserVocabulary.user_id == user_id,
                UserVocabulary.vocabulary_item_id == vocabulary_item.id,
            )
        )
        if user_vocabulary is None:
            user_vocabulary = UserVocabulary(
                user_id=user_id,
                vocabulary_item_id=vocabulary_item.id,
                status="problem",
                times_seen=0,
                times_wrong=1,
                last_seen_at=datetime.now(tz=UTC),
            )
            db.add(user_vocabulary)
        else:
            user_vocabulary.status = "problem"
            user_vocabulary.times_wrong += 1
            user_vocabulary.last_seen_at = datetime.now(tz=UTC)

    user_memory = db.scalar(select(UserMemory).where(UserMemory.user_id == user_id))
    if user_memory is None:
        user_memory = UserMemory(user_id=user_id, problem_words_json=normalized_words)
        db.add(user_memory)
    else:
        existing_words = []
        for item in user_memory.problem_words_json:
            if isinstance(item, str):
                existing_words.append(item)
            elif isinstance(item, dict) and isinstance(item.get("word"), str):
                existing_words.append(item["word"])

        merged = list(dict.fromkeys(existing_words + normalized_words))
        user_memory.problem_words_json = merged


def list_user_vocabulary(
    *,
    db: Session,
    user_id: uuid.UUID,
) -> list[tuple[UserVocabulary, VocabularyItem]]:
    rows = db.execute(
        select(UserVocabulary, VocabularyItem)
        .join(VocabularyItem, UserVocabulary.vocabulary_item_id == VocabularyItem.id)
        .where(UserVocabulary.user_id == user_id)
        .order_by(VocabularyItem.word.asc())
    )
    return list(rows.all())


def list_problem_words(
    *,
    db: Session,
    user_id: uuid.UUID,
) -> list[str]:
    user_memory = db.scalar(select(UserMemory).where(UserMemory.user_id == user_id))
    if user_memory is None:
        return []

    problem_words: list[str] = []
    for item in user_memory.problem_words_json:
        if isinstance(item, str):
            problem_words.append(item)
        elif isinstance(item, dict) and isinstance(item.get("word"), str):
            problem_words.append(item["word"])

    return problem_words
