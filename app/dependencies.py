from __future__ import annotations

from functools import lru_cache
from typing import Optional

from slowapi import Limiter
from slowapi.util import get_remote_address

from app.agent.pipeline import ResumeAnalysisAgent
from app.config import Settings, get_settings
from app.services.claude_client import ClaudeClient, build_prompt_template
from app.services.keyword_service import KeywordService


@lru_cache
def get_keyword_service() -> KeywordService:
    return KeywordService()


def get_limiter(settings: Settings) -> Optional[Limiter]:
    if not settings.enable_rate_limiting:
        return None
    return Limiter(key_func=get_remote_address)


def get_claude_client(settings: Settings) -> Optional[ClaudeClient]:
    if not settings.anthropic_api_key:
        return None
    try:
        return ClaudeClient(settings)
    except ValueError:
        return None


def get_agent() -> ResumeAnalysisAgent:
    settings = get_settings()
    keyword_service = get_keyword_service()
    claude_client = get_claude_client(settings)
    prompt = build_prompt_template()
    return ResumeAnalysisAgent(
        settings=settings,
        keyword_service=keyword_service,
        claude_client=claude_client,
        prompt_template=prompt,
    )


def get_rate_limiter() -> Optional[Limiter]:
    settings = get_settings()
    return get_limiter(settings)


