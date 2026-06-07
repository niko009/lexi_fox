from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from fastapi.responses import Response

from app.core.config import get_settings
from app.schemas.speech import STTResponse, TTSRequest
from app.services.stt_service import STTServiceError, transcribe_audio
from app.services.tts_service import TTSServiceError, synthesize_speech


router = APIRouter(prefix="/api/speech", tags=["speech"])


@router.post("/tts")
async def text_to_speech(payload: TTSRequest) -> Response:
    settings = get_settings()
    voice = payload.voice or settings.tts_default_voice

    try:
        audio_bytes = await synthesize_speech(
            text=payload.text,
            voice=voice,
        )
    except TTSServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    return Response(
        content=audio_bytes,
        media_type="audio/mpeg",
        headers={
            "Content-Disposition": 'inline; filename="lexifox-tts.mp3"',
            "X-TTS-Voice": voice,
        },
    )


@router.post("/stt", response_model=STTResponse)
async def speech_to_text(
    file: UploadFile = File(...),
) -> STTResponse:
    settings = get_settings()
    audio_bytes = await file.read()

    try:
        result = await transcribe_audio(
            audio_bytes=audio_bytes,
            filename=file.filename or "audio.webm",
            content_type=file.content_type or "application/octet-stream",
            api_url=settings.whisper_api_url,
            api_key=settings.whisper_api_key,
            model=settings.whisper_api_model,
        )
    except STTServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    return STTResponse(
        text=result.text,
        confidence=result.confidence,
    )
