from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

import httpx


class STTServiceError(RuntimeError):
    pass


@dataclass(slots=True)
class STTTranscriptionResult:
    text: str
    confidence: float


async def transcribe_audio(
    *,
    audio_bytes: bytes,
    filename: str,
    content_type: str,
    api_url: str,
    api_key: str,
    model: str,
) -> STTTranscriptionResult:
    if not api_key:
        raise STTServiceError("whisper api key is not configured")
    if not audio_bytes:
        raise STTServiceError("audio file is empty")

    files = {
        "file": (
            filename,
            BytesIO(audio_bytes),
            content_type or "application/octet-stream",
        ),
    }
    data = {
        "model": model,
        "response_format": "verbose_json",
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
    }

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                api_url,
                data=data,
                files=files,
                headers=headers,
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise STTServiceError("stt transcription failed") from exc

    payload = response.json()
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        raise STTServiceError("stt returned empty text")

    confidence = _extract_confidence(payload)
    return STTTranscriptionResult(
        text=text.strip(),
        confidence=confidence,
    )


def _extract_confidence(payload: dict) -> float:
    segments = payload.get("segments")
    if isinstance(segments, list) and segments:
        confidences: list[float] = []
        for segment in segments:
            if not isinstance(segment, dict):
                continue
            segment_confidence = segment.get("avg_logprob")
            if isinstance(segment_confidence, (int, float)):
                normalized = max(0.0, min(1.0, float(segment_confidence) + 1.0))
                confidences.append(normalized)
        if confidences:
            return round(sum(confidences) / len(confidences), 4)

    language_probability = payload.get("language_probability")
    if isinstance(language_probability, (int, float)):
        return round(max(0.0, min(1.0, float(language_probability))), 4)

    return 0.0
