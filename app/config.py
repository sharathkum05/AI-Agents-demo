from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    environment: Literal["local", "staging", "production"] = "local"
    api_prefix: str = "/api"
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-3-haiku-20240307"
    anthropic_max_output_tokens: int = 1024
    request_timeout_seconds: int = 60
    enable_rate_limiting: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


