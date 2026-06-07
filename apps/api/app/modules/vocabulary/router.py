from __future__ import annotations

from fastapi import APIRouter

from app.core.deps import CurrentUserIdDep, DbSessionDep
from app.schemas.vocabulary import ProblemVocabularyResponse, VocabularyItemResponse
from app.services.vocabulary_service import list_problem_words, list_user_vocabulary


router = APIRouter(prefix="/api/vocabulary", tags=["vocabulary"])


@router.get("", response_model=list[VocabularyItemResponse])
def get_vocabulary(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> list[VocabularyItemResponse]:
    rows = list_user_vocabulary(db=db, user_id=user_id)
    return [
        VocabularyItemResponse(
            vocabulary_item_id=item.id,
            word=item.word,
            translation=item.translation,
            level=item.level,
            status=user_vocab.status,
            times_seen=user_vocab.times_seen,
            times_correct=user_vocab.times_correct,
            times_wrong=user_vocab.times_wrong,
            last_seen_at=user_vocab.last_seen_at,
        )
        for user_vocab, item in rows
    ]


@router.get("/problem", response_model=ProblemVocabularyResponse)
def get_problem_vocabulary(
    user_id: CurrentUserIdDep,
    db: DbSessionDep,
) -> ProblemVocabularyResponse:
    return ProblemVocabularyResponse(
        words=list_problem_words(db=db, user_id=user_id),
    )
