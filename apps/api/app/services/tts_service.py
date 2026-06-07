from __future__ import annotations

from collections.abc import AsyncIterator

import edge_tts


class TTSServiceError(RuntimeError):
    pass


async def synthesize_speech(
    text: str,
    voice: str,
) -> bytes:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    audio_chunks: list[bytes] = []

    try:
        chunk: dict
        async for chunk in _stream_chunks(communicate):
            if chunk["type"] == "audio":
                audio_chunks.append(chunk["data"])
    except Exception as exc:  # pragma: no cover - provider failures are environment-dependent
        raise TTSServiceError("tts generation failed") from exc

    if not audio_chunks:
        raise TTSServiceError("tts returned no audio")

    return b"".join(audio_chunks)


async def _stream_chunks(communicate: edge_tts.Communicate) -> AsyncIterator[dict]:
    async for chunk in communicate.stream():
        yield chunk
