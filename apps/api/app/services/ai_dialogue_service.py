from __future__ import annotations

import httpx


class AIDialogueServiceError(RuntimeError):
    pass


MAX_DIALOGUE_USER_TURNS = 3


async def generate_dialogue_reply(
    *,
    topic: str,
    history: list[dict[str, str]],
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
) -> str:
    fallback_reply = _fallback_dialogue_reply(topic=topic, history=history)

    for provider in _resolve_provider_order(ai_provider):
        try:
            if provider == "gemini" and gemini_api_key:
                reply = await _call_gemini(
                    topic=topic,
                    history=history,
                    api_key=gemini_api_key,
                    model=gemini_model,
                    api_url=gemini_api_url,
                )
                if reply:
                    return reply

            if provider == "openrouter" and openrouter_api_key:
                reply = await _call_openrouter(
                    topic=topic,
                    history=history,
                    api_key=openrouter_api_key,
                    model=openrouter_model,
                    api_url=openrouter_api_url,
                )
                if reply:
                    return reply

            if provider == "zai" and zai_api_key:
                reply = await _call_zai(
                    topic=topic,
                    history=history,
                    api_key=zai_api_key,
                    model=zai_model,
                    api_url=zai_api_url,
                )
                if reply:
                    return reply
        except AIDialogueServiceError:
            return fallback_reply

    return fallback_reply


def _resolve_provider_order(ai_provider: str) -> list[str]:
    if ai_provider == "auto":
        return ["gemini", "openrouter", "zai"]

    return [ai_provider]


def build_dialogue_feedback(user_text: str) -> str:
    return f"Good try. You can also say it a little more clearly: {user_text}"


def _build_prompt(topic: str, history: list[dict[str, str]]) -> str:
    formatted_history = "\n".join(
        f"{item['speaker']}: {item['text']}" for item in history
    )
    return (
        "You are LexiFox, a friendly English tutor for short dialogue practice. "
        "Reply with one short question or short encouraging answer in simple English. "
        "Keep it under 18 words.\n"
        f"Topic: {topic}\n"
        f"History:\n{formatted_history}"
    )


def _fallback_dialogue_reply(topic: str, history: list[dict[str, str]]) -> str:
    user_turns = [item for item in history if item["speaker"] == "user"]
    turn_index = len(user_turns)
    if turn_index == 0:
        return f"Hello! Let's talk about {topic}. What can you say about it?"
    if turn_index == 1:
        return f"Nice. What else can you say about {topic}?"
    if turn_index == 2:
        return f"Good job. Can you give one more sentence about {topic}?"
    return f"Great work talking about {topic} today."


async def _call_gemini(
    *,
    topic: str,
    history: list[dict[str, str]],
    api_key: str,
    model: str,
    api_url: str,
) -> str | None:
    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": _build_prompt(topic, history),
                    }
                ]
            }
        ]
    }
    request_url = api_url.format(model=model)

    try:
        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.post(
                request_url,
                params={"key": api_key},
                json=payload,
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise AIDialogueServiceError("gemini dialogue request failed") from exc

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
    topic: str,
    history: list[dict[str, str]],
    api_key: str,
    model: str,
    api_url: str,
) -> str | None:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": _build_prompt(topic, history),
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
        raise AIDialogueServiceError("openrouter dialogue request failed") from exc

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
    topic: str,
    history: list[dict[str, str]],
    api_key: str,
    model: str,
    api_url: str,
) -> str | None:
    payload = {
        "model": model,
        "messages": [
            {
                "role": "user",
                "content": _build_prompt(topic, history),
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
        raise AIDialogueServiceError("zai dialogue request failed") from exc

    payload = response.json()
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        message = choices[0].get("message", {})
        text = message.get("content")
        if isinstance(text, str) and text.strip():
            return text.strip()
    return None
