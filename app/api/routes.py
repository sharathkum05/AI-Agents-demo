from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.agent.pipeline import ResumeAnalysisAgent
from app.dependencies import get_agent
from app.schemas import AnalysisResult, AnalyzeRequest, ErrorResponse

router = APIRouter()


@router.get("/healthz", summary="Health check")
async def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.post(
    "/analyze",
    response_model=AnalysisResult,
    responses={
        status.HTTP_500_INTERNAL_SERVER_ERROR: {"model": ErrorResponse},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ErrorResponse},
    },
)
async def analyze_resume(
    payload: AnalyzeRequest,
    agent: ResumeAnalysisAgent = Depends(get_agent),
) -> AnalysisResult:
    try:
        return await agent.analyze(payload)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to analyze resume: {exc}",
        ) from exc


