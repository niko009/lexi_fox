from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LexiFox API"
    app_version: str = "0.1.0"
    app_env: str = "local"
    api_base_path: str = "/api"
    session_secret_key: str = ""
    database_url: str = "postgresql+psycopg://lexifox:lexifox@localhost:15432/lexifox"
    telegram_bot_token: str = ""
    telegram_auth_max_age_seconds: int = 86400
    tts_default_voice: str = "en-US-AnaNeural"
    whisper_api_key: str = ""
    whisper_api_url: str = "https://api.openai.com/v1/audio/transcriptions"
    whisper_api_model: str = "whisper-1"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash"
    gemini_api_url: str = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    openrouter_api_key: str = ""
    openrouter_model: str = "google/gemini-2.0-flash-001"
    openrouter_api_url: str = "https://openrouter.ai/api/v1/chat/completions"
    zai_api_key: str = ""
    zai_model: str = "glm-4.6"
    zai_api_url: str = "https://api.z.ai/api/paas/v4/chat/completions"

    model_config = SettingsConfigDict(
        env_file=(".env", "..\\.env", "..\\..\\.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @field_validator("database_url", mode="before")
    @classmethod
    def normalize_database_url(cls, value: str) -> str:
        if isinstance(value, str) and value.startswith("postgresql://"):
            return value.replace("postgresql://", "postgresql+psycopg://", 1)
        return value


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
