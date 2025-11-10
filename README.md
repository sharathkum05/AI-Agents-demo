## Resume Fit Analyzer

FastAPI-based AI agent that compares resumes against job descriptions, highlighting missing keywords, offering improvement suggestions, and scoring overall fit.

### Features

- `/api/analyze` endpoint that accepts resume text and job descriptions.
- Keyword extraction using TF-IDF heuristics with LangChain + Claude integration.
- Graceful fallback analysis when Claude API key is absent.
- Structured responses ready for UI consumption.
- Prometheus metrics and optional rate limiting.

### Tech Stack

- Python 3.11, FastAPI, LangChain, Anthropic Claude
- scikit-learn for keyword frequency heuristics
- structlog, Prometheus instrumentation, slowapi rate limiting
- Poetry for dependency management

### Getting Started

1. **Install dependencies**
   ```bash
   poetry install
   ```
2. **Set environment variables**
   Copy `config/example.env` to `.env` and update values:
   ```
   ANTHROPIC_API_KEY=your_key_here
   ANTHROPIC_MODEL=claude-3-haiku-20240307
   ENABLE_RATE_LIMITING=false
   ```
3. **Run locally**
   ```bash
   poetry run uvicorn app.main:app --reload
   ```
4. **Call the API**
   ```bash
   curl -X POST http://localhost:8000/api/analyze \
     -H "Content-Type: application/json" \
     -d '{"resume_text": "...", "job_description": "..."}'
   ```

### Testing

```bash
poetry run pytest
```

### Project Structure

- `app/config.py` – Pydantic settings and configuration.
- `app/main.py` – FastAPI application factory.
- `app/agent/pipeline.py` – Resume analysis workflow with Claude integration.
- `app/services/` – Keyword extraction and Claude client helpers.
- `app/api/routes.py` – API endpoints.
- `docs/architecture.md` – High-level system design.

## AI Agents Demo

This repository will host experiments, prototypes, and documentation for building AI agents.

### Getting Started

- Install dependencies as they are introduced (details will be added alongside code).
- Follow updates in this README for setup and usage instructions.

### Contributing

Feel free to open issues or pull requests with improvements or ideas.


