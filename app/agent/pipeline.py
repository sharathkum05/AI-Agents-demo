from __future__ import annotations

import asyncio
import json
from typing import Any, Dict, Iterable

import structlog
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

from app.config import Settings
from app.schemas import AnalysisResult, AnalyzeRequest, KeywordInsight, SectionSuggestion
from app.services.claude_client import ClaudeClient, build_prompt_template
from app.services.keyword_service import KeywordService

logger = structlog.get_logger(__name__)


class ResumeAnalysisAgent:
    def __init__(
        self,
        settings: Settings,
        keyword_service: KeywordService,
        claude_client: ClaudeClient | None,
        prompt_template: ChatPromptTemplate | None = None,
    ) -> None:
        self._settings = settings
        self._keyword_service = keyword_service
        self._claude_client = claude_client
        self._prompt_template = prompt_template or build_prompt_template()

    async def analyze(self, payload: AnalyzeRequest) -> AnalysisResult:
        job_keywords = self._keyword_service.extract_keywords(payload.job_description)
        resume_keywords = self._keyword_service.extract_keywords(payload.resume_text)
        missing_keywords = self._keyword_service.find_missing_keywords(job_keywords, resume_keywords)

        if self._claude_client:
            structured = await self._invoke_claude(
                payload=payload,
                job_keywords=job_keywords,
                resume_keywords=resume_keywords,
                missing_keywords=missing_keywords,
            )
        else:
            structured = self._fallback_response(
                job_keywords=job_keywords,
                resume_keywords=resume_keywords,
                missing_keywords=missing_keywords,
            )

        keyword_insights = self._build_keyword_insights(job_keywords, payload.resume_text)
        fit_score = float(structured.get("fit_score", 0))
        fit_score = max(0.0, min(10.0, round(fit_score, 1)))

        improvement_suggestions = self._parse_section_suggestions(
            structured.get("improvement_suggestions")
        )

        result = AnalysisResult(
            fit_score=fit_score,
            summary=structured.get("summary", "No summary provided."),
            matching_keywords=structured.get("matching_keywords", resume_keywords[:10]),
            missing_keywords=missing_keywords,
            keyword_insights=keyword_insights,
            improvement_suggestions=improvement_suggestions,
            raw_claude_output=structured,
        )
        return result

    async def _invoke_claude(
        self,
        payload: AnalyzeRequest,
        job_keywords: Iterable[str],
        resume_keywords: Iterable[str],
        missing_keywords: Iterable[str],
    ) -> Dict[str, Any]:
        assert self._claude_client is not None

        chain: Runnable = self._claude_client.build_chain(self._prompt_template)
        metadata = payload.metadata.model_dump() if payload.metadata else {}

        invoke_payload = {
            "resume_text": payload.resume_text,
            "job_description": payload.job_description,
            "job_keywords": job_keywords,
            "resume_keywords": resume_keywords,
            "missing_keywords": missing_keywords,
            "metadata": metadata,
        }

        logger.info("resume_agent.invoking_claude", metadata=metadata)

        response = await asyncio.to_thread(chain.invoke, invoke_payload)
        content = getattr(response, "content", response)
        try:
            if isinstance(content, list):
                text_fragments = [
                    block.get("text", "")
                    for block in content
                    if isinstance(block, dict) and block.get("type") == "text"
                ]
                content = "".join(text_fragments)

            if isinstance(content, str):
                return json.loads(content)
            if isinstance(content, dict):
                return content
            raise TypeError(f"Unsupported content type: {type(content)!r}")
        except (json.JSONDecodeError, TypeError) as exc:
            logger.warning("resume_agent.parse_failure", error=str(exc))
            return self._fallback_response(job_keywords, resume_keywords, missing_keywords)

    def _fallback_response(
        self,
        job_keywords: Iterable[str],
        resume_keywords: Iterable[str],
        missing_keywords: Iterable[str],
    ) -> Dict[str, Any]:
        matching = [kw for kw in resume_keywords if kw in job_keywords][:10]
        missing = list(missing_keywords)[:10]
        score = max(0.0, min(10.0, 5.0 + (len(matching) - len(missing)) * 0.3))

        return {
            "summary": "Baseline heuristic comparison without Claude. Review missing keywords for improvements.",
            "matching_keywords": matching,
            "missing_keywords": missing,
            "improvement_suggestions": [
                {"section": "Summary", "recommendation": "Incorporate 2-3 missing keywords in the summary."},
                {"section": "Skills", "recommendation": "Add missing keywords to the skills section where relevant."},
            ],
            "fit_score": round(score, 1),
            "rationale": "Heuristic score computed from keyword overlap.",
        }

    def _build_keyword_insights(self, job_keywords: Iterable[str], resume_text: str) -> list[KeywordInsight]:
        frequencies = self._keyword_service.keyword_frequencies(list(job_keywords), resume_text)
        insights = [
            KeywordInsight(
                keyword=kw,
                present_in_resume=freq > 0,
                frequency_in_resume=int(freq),
            )
            for kw, freq in frequencies.items()
        ]
        return insights

    @staticmethod
    def _parse_section_suggestions(payload: Any) -> list[SectionSuggestion]:
        if not payload:
            return []

        suggestions: list[SectionSuggestion] = []
        if isinstance(payload, list):
            for item in payload:
                if isinstance(item, dict) and "section" in item and "recommendation" in item:
                    suggestions.append(
                        SectionSuggestion(section=str(item["section"]), recommendation=str(item["recommendation"]))
                    )
        return suggestions


