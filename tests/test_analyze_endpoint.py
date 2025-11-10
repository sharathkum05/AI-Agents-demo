import os

import pytest
from httpx import ASGITransport, AsyncClient

from app.config import get_settings
from app.main import create_app


@pytest.fixture(scope="module")
def app():
    os.environ["ENABLE_RATE_LIMITING"] = "false"
    os.environ.pop("ANTHROPIC_API_KEY", None)
    get_settings.cache_clear()  # type: ignore[attr-defined]
    return create_app()


@pytest.mark.asyncio
async def test_healthcheck(app) -> None:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_analyze_returns_result(app) -> None:
    payload = {
        "resume_text": (
            "Experienced software engineer skilled in Python, FastAPI, and microservices. "
            "Delivered NLP pipelines and machine learning models for HR analytics."
        ),
        "job_description": (
            "We seek an AI engineer with Python, FastAPI, LangChain, and Anthropic Claude experience. "
            "Responsibilities include building resume analyzers and keyword extraction tools."
        ),
    }

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/analyze", json=payload)

    assert response.status_code == 200
    data = response.json()

    assert "fit_score" in data
    assert 0 <= data["fit_score"] <= 10
    assert "missing_keywords" in data
    assert isinstance(data["missing_keywords"], list)

