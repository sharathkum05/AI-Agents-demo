from __future__ import annotations

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.routing import APIRouter
from prometheus_fastapi_instrumentator import Instrumentator
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app import __version__
from app.api.routes import router as api_router
from app.config import Settings, get_settings
from app.dependencies import get_rate_limiter
from app.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    configure_logging()

    settings = settings or get_settings()
    app = FastAPI(
        title="Resume Fit Analyzer",
        version=__version__,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    _configure_cors(app)
    _configure_routes(app, settings)
    _configure_metrics(app)
    _configure_rate_limiter(app)

    return app


def _configure_cors(app: FastAPI) -> None:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def _configure_routes(app: FastAPI, settings: Settings) -> None:
    api_prefix = settings.api_prefix.rstrip("/")
    api = APIRouter()
    api.include_router(api_router, prefix="")
    app.include_router(api, prefix=api_prefix)


def _configure_metrics(app: FastAPI) -> None:
    Instrumentator().instrument(app).expose(app, include_in_schema=False)


def _configure_rate_limiter(app: FastAPI) -> None:
    limiter = get_rate_limiter()
    if not limiter:
        logging.info("Rate limiting disabled.")
        return

    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    app.add_middleware(SlowAPIMiddleware)


app = create_app()


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:  # noqa: D401
    """Handle uncaught exceptions."""
    logging.exception("Unhandled error: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error."},
    )


