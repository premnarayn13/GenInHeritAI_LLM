"""Health liveness/readiness probes and Prometheus metrics endpoint (Part 14.2, 17)."""

from __future__ import annotations

from typing import Any

import httpx
from fastapi import APIRouter, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.api.deps import ContainerDep
from app.core.errors import AppError
from app.core.metrics import render_prometheus_metrics
from app.services.container import apply_model_health_snapshot

router = APIRouter(tags=["observability"])


@router.get("/v1/health/live")
async def health_live() -> dict[str, str]:
    return {"status": "alive"}


@router.get("/v1/health/ready")
async def health_ready(container: ContainerDep) -> dict[str, Any]:
    db_ok = False
    try:
        async with container.db.session() as session:
            await session.execute(text("SELECT 1"))
            db_ok = True
    except (SQLAlchemyError, OSError, TimeoutError):
        db_ok = False

    model_status = "healthy"
    try:
        mh = await container.model.health()
        if not mh.healthy:
            model_status = "degraded"
    except (AppError, httpx.HTTPError, OSError, TimeoutError, ValueError):
        model_status = "degraded"

    return apply_model_health_snapshot(
        container,
        {
            "status": "ready" if db_ok else "unavailable",
            "db": "ok" if db_ok else "error",
            "model_status": model_status,
        },
    )


@router.get("/metrics")
async def prometheus_metrics() -> Response:
    return Response(content=render_prometheus_metrics(), media_type="text/plain; version=0.0.4; charset=utf-8")
