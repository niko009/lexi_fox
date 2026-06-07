from __future__ import annotations

import httpx


class AIFeedbackServiceError(RuntimeError):
    pass


async def generate_ai_feedback(
    *,
    expected_text: str,
    recognized_text: str,
    score: int,
    error_tags: list[str],
    ai_provider: str,
    gemini_api_key: str,
    gemini_model: str,
    gemini_api_url: str,
    openrouter_api_key: str,
    openrouter_model: str,
    openrouter_api_url: str,
    zai_api_key: str,
    zai_model: str,
    zai_api_url: str,
) -> str | None:
    prompt = _build_feedback_prompt(
        expected_text=expected_text,
        recognized_text=recognized_text,
        score=score,
        error_tags=error_tags,
    )

    for provider in _resolve_provider_order(ai_provider):
        if provider == "gemini" and gemini_api_key:
            return await _call_gemini(
                prompt=prompt,
                api_key=gemini_api_key,
                model=gemini_model,
                api_url=gemini_api_url,
            )

        if provider == "openrouter" and openrouter_api_key:
            return await _call_openrouter(
                prompt=prompt,
                api_key=openrouter_api_key,
                model=openrouter_model,
                api_url=openrouter_api_url,
            )

        if provider == "zai" and zai_api_key:
            return await _call_zai(
                prompt=prompt,
                api_key=zai_api_key,
                model=zai_model,
                api_url=zai_api_url,
            )

    return None


def _resolve_provider_order(ai_provider: str) -> list[str]:
    if ai_provider == "auto":
        return ["gemini", "openrouter", "zai"]

    return [ai_provider]


def _build_feedback_prompt(
    *,
    expected_text: str,
    recognized_text: str,
    score: int,
    error_tags: list[str],
) -> str:
    return (
        "You are LexiFox, a friendly English tutor. "
        "Give one short correction message for a learner. "
        "Keep it under 25 words. Mention the correct phrase when helpful. "
        f"Expected: {expected_text}\n"
        f"Recognized: {recognized_text}\n"
        f"Score: {score}\n"
        f"Error tags: {', '.join(error_tags) if error_tags else 'none'}"
    )


async def _call_gemini(
    *,
    prompt: str,
    api_key: str,
    model: str,
    api_url: str,
) -> str | None:
    request_url = api_url.format(model=model)
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt,
                    }
                ]
            }
        ]
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                request_url,
                params={"key": api_key},
                json=payload,
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise AIFeedbackServiceError("gemini feedback request failed") from exc

    payload = response.json()
    candidates = payload.get("candidates")
    if isinstance(candidates, list) and candidates:
        content = candidates[0].get("content", {})
        parts = content.get("parts", [])
        if isinstance(parts, list) and parts:
            text = parts[0].get("text")
            if isinstance(text, str) and text.strip():
                return text.strip()

    return None


async def _call_openrouter(
    *,
    prompt: str,
    api_key: str,
    model: str,
    api_url: str,
) -> str | None:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                api_url,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise AIFeedbackServiceError("openrouter feedback request failed") from exc

    payload = response.json()
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {})
        text = message.get("content")
        if isinstance(text, str) and text.strip():
            return text.strip()

    return None


async def _call_zai(
    *,
    prompt: str,
    api_key: str,
    model: str,
    api_url: str,
) -> str | None:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                api_url,
                json=payload,
                headers=headers,
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise AIFeedbackServiceError("zai feedback request failed") from exc

    payload = response.json()
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {})
        text = message.get("content")
        if isinstance(text, str) and text.strip():
            return text.strip()

    return None
