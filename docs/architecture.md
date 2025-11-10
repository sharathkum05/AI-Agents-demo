# Resume Fit Analyzer Architecture

## Product Goals

- **Functional**
  - Accept a raw resume (PDF/text) and a job description payload through the API or future UI.
  - Analyze alignment, spotting keyword gaps and domain-specific requirements absent from the resume.
  - Generate actionable rewrite suggestions scoped to resume sections (summary, skills, experience).
  - Produce an overall fit score from 0–10 with a short rationale.
  - Return structured JSON so the client can render highlights and recommendations.
- **Non-functional**
  - Ensure <5s latency per request assuming standard Claude API response times.
  - Keep user data transient by default; redact sensitive PII if persisted for analytics.
  - Support easy swapping of Claude models (e.g., Haiku → Sonnet) via configuration.
  - Provide metrics and structured logs for monitoring and future fine-tuning.
  - Secure API with token-based auth and enforce rate limits per tenant/user.

## Tech Stack

- **Runtime**: Python 3.11
- **Web Framework**: FastAPI with Uvicorn server
- **Agent Orchestration**: LangChain (LCEL) to compose preprocessing, prompt assembly, Claude call, and post-processing
- **LLM Provider**: Anthropic Claude (via `anthropic` Python SDK) using user-supplied API key stored in `ANTHROPIC_API_KEY`
- **Vector / Keyword Analysis**: `scikit-learn` TF-IDF for keyword extraction in MVP; optional upgrade to embeddings + FAISS for semantic matching
- **Data Validation**: Pydantic models for request/response schemas
- **Observability**: `structlog` for structured logs; Prometheus-compatible metrics via `prometheus_fastapi_instrumentator`
- **Testing**: `pytest` + `httpx.AsyncClient` for endpoint/unit tests
- **Tooling**: `poetry` or `uv` for dependency management (default: Poetry), `pre-commit` hooks for linting/formatting (black, ruff, mypy)

## Claude Integration Strategy

- Use LangChain `ChatAnthropic` binding with streaming support disabled in MVP.
- Encapsulate Claude access behind `services/anthropic_client.py` to enable swapping models/keys.
- Prompt template elements:
  - System prompt: role definition for resume-fit analyst.
  - Context inputs: normalized job description, extracted keywords, resume segments.
  - Output schema enforced via `ResponseSchema` + `StructuredOutputParser` to guarantee JSON fields like `matching_keywords`, `missing_keywords`, `improvement_suggestions`, `fit_score`.
- Include safety rails by constraining max tokens and using Anthropic harmless/helps parameters.

## Service Components

- **FastAPI App (`app/main.py`)**
  - `/healthz` GET: readiness/liveness probing.
  - `/analyze` POST: accepts resume/job data, orchestrates agent workflow, returns `AnalysisResult`.
  - Future `/feedback` POST to log user adjustments for learning loop.
- **Schemas (`app/schemas.py`)**
  - `AnalyzeRequest`: resume_text, job_description, optional metadata (role, seniority, location).
  - `AnalysisResult`: fit_score, summary, missing_keywords, recommended_keywords, improvement_suggestions, raw_claude_output.
- **Agent Pipeline (`app/agent/pipeline.py`)**
  - Steps: normalization → keyword extraction → prompt assembly → Claude invocation via LangChain chain → post-processing & scoring normalization.
- **Keyword Utilities (`app/services/keyword_service.py`)**
  - Uses TF-IDF or regex heuristics to derive keyword frequency & highlight missing terms.
- **Claude Client Wrapper (`app/services/claude_client.py`)**
  - Handles Anthropic client creation, retries, exponential backoff, telemetry hooks.
- **Storage Layer (optional for MVP)**
  - In-memory cache for deduping identical requests (`functools.lru_cache` or Redis later).
  - Future relational DB (PostgreSQL) with SQLModel for persisted analyses & feedback.
- **Observability**
  - Logging middleware capturing request IDs, latency, and Claude usage metrics.
  - Metrics endpoint `/metrics` configured via Prometheus instrumentation.

## Data Flow

1. Client sends POST `/analyze` with resume text (and optional structured sections) plus job description.
2. FastAPI validates payload, logs request metadata, and forwards to agent pipeline.
3. Resume/job text normalized (case-folding, stop-word trimming) and key sections parsed (summary, skills, experience).
4. Keyword service extracts critical terms from the job description and matches them against resume tokens.
5. LangChain prompt assembled with system message, bullet lists of matched/missing keywords, and instructions for scoring.
6. Claude API invoked; response parsed into structured objects with fallback validation.
7. Post-processing layer rescales score, deduplicates suggestions, and categorizes improvements by resume section.
8. Final JSON returned to client; optional persistence/logging executed asynchronously.

## Deployment & Environments

- **Local Development**: Uvicorn with hot reload (`uvicorn app.main:app --reload`).
- **Staging/Prod**: Containerized via Docker (python-slim base) with environment variables for secrets. Deploy to AWS ECS/Fargate or Azure Container Apps; use managed secrets store (AWS Secrets Manager) for Claude API key rotation.
- **CI/CD**: GitHub Actions pipeline running lint/test matrix, building Docker image, scanning vulnerabilities (Trivy), and pushing to registry.
- **Configuration Management**: `.env` + Pydantic `Settings` class to load environment-specific settings safely.

## Security & Compliance Considerations

- Enforce HTTPS, authenticate clients with JWT or API keys; rate-limit by IP/user using `slowapi`.
- Strip personal identifiers before logging; allow optional encryption-at-rest if persistence is enabled.
- Provide data deletion endpoint or TTL policy to satisfy privacy requirements.

## Future Enhancements

- Plug in resume parsers (PDF/DOCX) using `pdfplumber` or `python-docx`.
- Add embedding-based matching via `langchain.vectorstores` with Claude or embedding models (e.g., `text-embedding-3-large`).
- Provide UI (React/Tailwind) consuming the API and visualizing gaps.
- Implement feedback loop storing user adjustments to fine-tune prompts or train smaller models.


