from __future__ import annotations

from typing import Optional

from pydantic import BaseModel, Field, field_validator


class AnalyzeMetadata(BaseModel):
    role: Optional[str] = Field(None, description="Target role title.")
    seniority: Optional[str] = Field(None, description="Seniority level for the position.")
    location: Optional[str] = Field(None, description="Location or region considered for the role.")


class AnalyzeRequest(BaseModel):
    resume_text: str = Field(..., min_length=50, description="Plain text representation of the resume.")
    job_description: str = Field(..., min_length=50, description="Job description text to evaluate against.")
    metadata: Optional[AnalyzeMetadata] = Field(None, description="Optional extra context for analysis.")

    @field_validator("resume_text", "job_description")
    @classmethod
    def strip_whitespace(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            msg = "Text value cannot be empty or whitespace."
            raise ValueError(msg)
        return cleaned


class KeywordInsight(BaseModel):
    keyword: str
    present_in_resume: bool
    frequency_in_resume: int


class SectionSuggestion(BaseModel):
    section: str = Field(..., description="Resume section this suggestion targets.")
    recommendation: str = Field(..., description="Description of the improvement opportunity.")


class AnalysisResult(BaseModel):
    fit_score: float = Field(..., ge=0.0, le=10.0)
    summary: str
    matching_keywords: list[str]
    missing_keywords: list[str]
    keyword_insights: list[KeywordInsight]
    improvement_suggestions: list[SectionSuggestion]
    raw_claude_output: Optional[dict] = None


class ErrorResponse(BaseModel):
    detail: str


