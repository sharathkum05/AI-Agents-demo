from __future__ import annotations

from typing import Any, Dict, Optional

from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import Runnable

from app.config import Settings
from app.schemas import AnalysisResult


SYSTEM_PROMPT = """You are ResumeFit Analyst, an expert at comparing job descriptions against resumes.
Focus on identifying skill gaps, providing actionable improvements, and scoring fit from 0 to 10.
Always produce concise, structured output following the provided JSON schema."""


class ClaudeClient:
    def __init__(self, settings: Settings):
        if not settings.anthropic_api_key:
            raise ValueError("ClaudeClient requires an Anthropic API key.")

        self._model = ChatAnthropic(
            anthropic_api_key=settings.anthropic_api_key,
            model=settings.anthropic_model,
            max_output_tokens=settings.anthropic_max_output_tokens,
            timeout=settings.request_timeout_seconds,
        )

    def build_chain(self, prompt_template: ChatPromptTemplate) -> Runnable:
        return prompt_template | self._model

    @staticmethod
    def parse_response(payload: Dict[str, Any]) -> Dict[str, Any]:
        return payload


def build_prompt_template() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            (
                "human",
                """Resume Text:
```text
{resume_text}
```

Job Description:
```text
{job_description}
```

Job Description Keywords:
{job_keywords}

Resume Keywords:
{resume_keywords}

Missing Keywords:
{missing_keywords}

Metadata:
{metadata}

Return a JSON object with:
- summary: brief summary of alignment,
- matching_keywords: array of keywords present in resume that match the job description,
- missing_keywords: array of most important missing keywords ranked by importance,
- improvement_suggestions: array of objects with section (Summary, Skills, Experience, Education, Other) and recommendation,
- fit_score: float between 0 and 10 with one decimal precision,
- rationale: 2-3 sentences explaining the score.
""",
            ),
        ]
    )


