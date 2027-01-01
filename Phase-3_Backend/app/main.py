"""FastAPI application factory with clean lifespan, middleware, routers, and graceful shutdown."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.middleware import RequestAndSecurityMiddleware, register_exception_handlers
from app.api.routers import admin, auth, conversations, families, health, ingestions, runs
from app.clients.inprocess_bie import InProcessBieClient
from app.core.config import Env, Settings, get_settings
from app.core.logging import configure_logging
from app.services.container import AppContainer, build_container
from app.services.job_worker import mark_active_runs_aborted, reconcile_interrupted_runs


def create_app(
    settings: Settings | None = None,
    *,
    container: AppContainer | None = None,
) -> FastAPI:
    """Create configured GenInherit FastAPI ASGI application."""
    cfg = settings or get_settings()
    configure_logging(level=cfg.log_level, json_logs=cfg.json_logs)
    ctn = container or build_container(cfg)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.container = ctn
        if cfg.env in (Env.DEV, Env.TEST) and "sqlite" in cfg.database_url.lower():
            await ctn.db.create_schema()
        await reconcile_interrupted_runs(ctn)
        if isinstance(ctn.bie, InProcessBieClient):
            await ctn.bie.warmup()
        try:
            yield
        finally:
            await mark_active_runs_aborted(ctn)
            await ctn.shutdown()

    app = FastAPI(
        title="GenInherit Decision Support API",
        version=cfg.version,
        lifespan=lifespan,
    )
    app.state.container = ctn

    if cfg.cors_allowed_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=list(cfg.cors_allowed_origins),
            allow_credentials=("*" not in cfg.cors_allowed_origins),
            allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
            allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "Last-Event-ID", "X-Request-ID"],
        )

    app.add_middleware(
        RequestAndSecurityMiddleware,
        max_json_bytes=cfg.max_json_body_bytes,
        max_upload_bytes=cfg.max_upload_bytes,
    )
    register_exception_handlers(app)

    v1 = APIRouter(prefix="/v1")
    v1.include_router(auth.router)
    v1.include_router(families.router)
    v1.include_router(ingestions.router)
    v1.include_router(conversations.router)
    v1.include_router(runs.router)
    v1.include_router(admin.router)

    app.include_router(v1)
    app.include_router(health.router)
    return app
