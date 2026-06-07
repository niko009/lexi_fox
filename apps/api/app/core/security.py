from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import base64
import hashlib
import hmac
import json
from uuid import UUID
from urllib.parse import parse_qsl


class TelegramInitDataError(ValueError):
    pass


class SessionTokenError(ValueError):
    pass


@dataclass(slots=True)
class TelegramUserPayload:
    id: int
    username: str | None
    first_name: str | None


@dataclass(slots=True)
class TelegramInitDataPayload:
    auth_date: datetime
    query_id: str | None
    user: TelegramUserPayload


def create_session_token(
    *,
    user_id: UUID,
    secret_key: str,
) -> str:
    if not secret_key:
        raise SessionTokenError("session secret key is not configured")

    payload = str(user_id)
    signature = hmac.new(
        secret_key.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    token_bytes = f"{payload}.{signature}".encode("utf-8")
    return base64.urlsafe_b64encode(token_bytes).decode("ascii")


def validate_session_token(
    *,
    token: str,
    secret_key: str,
) -> UUID:
    if not token:
        raise SessionTokenError("session token is required")
    if not secret_key:
        raise SessionTokenError("session secret key is not configured")

    try:
        decoded = base64.urlsafe_b64decode(token.encode("ascii")).decode("utf-8")
        user_id_raw, received_signature = decoded.rsplit(".", 1)
        user_id = UUID(user_id_raw)
    except (ValueError, UnicodeDecodeError, base64.binascii.Error) as exc:
        raise SessionTokenError("session token is invalid") from exc

    expected_signature = hmac.new(
        secret_key.encode("utf-8"),
        str(user_id).encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(expected_signature, received_signature):
        raise SessionTokenError("session token signature is invalid")

    return user_id


def validate_telegram_init_data(
    init_data: str,
    bot_token: str,
    max_age_seconds: int = 86400,
) -> TelegramInitDataPayload:
    if not init_data:
        raise TelegramInitDataError("init_data is required")
    if not bot_token:
        raise TelegramInitDataError("telegram bot token is not configured")

    parsed_items = parse_qsl(init_data, keep_blank_values=True)
    parsed_dict = dict(parsed_items)

    received_hash = parsed_dict.pop("hash", None)
    if not received_hash:
        raise TelegramInitDataError("init_data hash is missing")

    data_check_string = "\n".join(
        f"{key}={value}"
        for key, value in sorted(parsed_dict.items(), key=lambda item: item[0])
    )
    secret_key = hmac.new(b"WebAppData", bot_token.encode("utf-8"), hashlib.sha256).digest()
    calculated_hash = hmac.new(
        secret_key,
        data_check_string.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(calculated_hash, received_hash):
        raise TelegramInitDataError("init_data signature is invalid")

    auth_date_raw = parsed_dict.get("auth_date")
    user_raw = parsed_dict.get("user")
    if not auth_date_raw or not user_raw:
        raise TelegramInitDataError("init_data is missing required fields")

    try:
        auth_date = datetime.fromtimestamp(int(auth_date_raw), tz=UTC)
    except (TypeError, ValueError) as exc:
        raise TelegramInitDataError("auth_date is invalid") from exc

    if max_age_seconds > 0:
        age_seconds = (datetime.now(tz=UTC) - auth_date).total_seconds()
        if age_seconds > max_age_seconds:
            raise TelegramInitDataError("init_data is expired")

    try:
        user_payload = json.loads(user_raw)
    except json.JSONDecodeError as exc:
        raise TelegramInitDataError("user payload is invalid JSON") from exc

    telegram_user_id = user_payload.get("id")
    if not isinstance(telegram_user_id, int):
        raise TelegramInitDataError("user id is invalid")

    return TelegramInitDataPayload(
        auth_date=auth_date,
        query_id=parsed_dict.get("query_id"),
        user=TelegramUserPayload(
            id=telegram_user_id,
            username=user_payload.get("username"),
            first_name=user_payload.get("first_name"),
        ),
    )
