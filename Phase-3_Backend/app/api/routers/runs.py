"""Run lifecycle, SSE streaming with Last-Event-ID replay, clarification, cancel, export, and provenance routes."""

from __future__ import annotations

import asyncio
import json
import time
from collections.abc import AsyncIterator
from typing import Any

from fastapi import APIRouter, Header, Query, Request, status
from fastapi.responses import Response, StreamingResponse
from sqlalchemy import select

from app.api.deps import ContainerDep, PrincipalDep
from app.api.schemas import ClarifyRunRequest, CreateRunRequest, CreateRunResponse, ExportRunRequest
from app.core.errors import ErrorCode, ScopeError, ValidationError
from app.core.metrics import SSE_CONNECTIONS
from app.core.security import AccessLevel, authorize
from app.orchestrator.canon import canonical_json
from app.services import run_service
from app.store.models import FamilyRow, RunRow
from app.store.repositories import RunRepository

router = APIRouter(tags=["runs"])

_TERMINAL_EVENTS = frozenset({"run.completed", "run.failed", "run.cancelled"})


@router.post(
    "/conversations/{conversation_id}/runs",
    status_code=status.HTTP_202_ACCEPTED,
    response_model=CreateRunResponse,
)
async def create_run(
    conversation_id: str,
    body: CreateRunRequest,
    principal: PrincipalDep,
    container: ContainerDep,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> CreateRunResponse:
    if not idempotency_key or not idempotency_key.strip():
        raise ValidationError(
            "Idempotency-Key header is required",
            code=ErrorCode.E_IDEMPOTENCY,
        )
    res = await run_service.create_and_start_run(
        container,
        principal,
        conversation_id,
        question=body.question,
        idempotency_key=idempotency_key.strip(),
        options=body.options.model_dump(),
    )
    return CreateRunResponse(**res)


@router.get("/runs/{run_id}")
async def get_run(
    run_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await run_service.get_run_status(container, principal, run_id)


@router.get("/runs/{run_id}/events")
async def stream_run_events(
    run_id: str,
    request: Request,
    principal: PrincipalDep,
    container: ContainerDep,
    after_seq: int = Query(default=0, ge=0),
    last_event_id: str | None = Header(default=None, alias="Last-Event-ID"),
) -> StreamingResponse:
    """Persist-first SSE endpoint with Last-Event-ID replay, Condition wakeups, 250ms poll fallback & heartbeat."""
    start_seq = after_seq
    if last_event_id and last_event_id.isdigit():
        start_seq = max(start_seq, int(last_event_id))

    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.id == run_id))
        r = res.scalar_one_or_none()
        if r is None:
            raise ScopeError("Run not found")
        fam = (await session.execute(select(FamilyRow).where(FamilyRow.id == r.family_id))).scalar_one()
        scope = authorize(
            principal, family_id=r.family_id, required_level=AccessLevel.READ, is_synthetic_family=fam.is_synthetic
        )
        await RunRepository(session, container.clock, container.ids).get_run(scope, run_id=run_id)

    async def _event_stream() -> AsyncIterator[str]:
        SSE_CONNECTIONS.inc()
        cursor = start_seq
        t_start = time.monotonic()
        last_hb = t_start
        max_age = float(container.settings.sse_max_age_seconds)
        hb_interval = float(container.settings.sse_heartbeat_seconds)
        poll_s = container.settings.sse_poll_interval_ms / 1000.0
        cond = container.condition_for(run_id)

        try:
            while (time.monotonic() - t_start) < max_age:
                if await request.is_disconnected():
                    return  # Client disconnect NEVER cancels the run (Part 6.5)

                async with container.db.session() as session:
                    events = await RunRepository(session, container.clock, container.ids).list_events_since(
                        scope, run_id=run_id, after_seq=cursor
                    )
                    cur_run = await RunRepository(session, container.clock, container.ids).get_run(scope, run_id=run_id)

                saw_terminal = False
                for ev in events:
                    payload = canonical_json(json.loads(ev.data_json)).decode("utf-8")
                    yield f"id: {ev.seq}\nevent: {ev.type}\ndata: {payload}\n\n"
                    cursor = ev.seq
                    if ev.type in _TERMINAL_EVENTS or (
                        ev.type == "clarification.requested" and cur_run.status == "awaiting_clarification"
                    ):
                        saw_terminal = True

                if saw_terminal or (
                    not events
                    and cur_run.status
                    in ("completed", "completed_degraded", "failed", "cancelled", "awaiting_clarification")
                ):
                    return

                now = time.monotonic()
                if (now - last_hb) >= hb_interval:
                    hb = canonical_json({"seq": cursor}).decode("utf-8")
                    yield f"event: heartbeat\ndata: {hb}\n\n"
                    last_hb = now

                try:
                    async with cond:
                        await asyncio.wait_for(cond.wait(), timeout=poll_s)
                except TimeoutError:
                    pass
        finally:
            SSE_CONNECTIONS.dec()

    return StreamingResponse(
        _event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/runs/{run_id}/answer")
async def get_run_answer(
    run_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await run_service.get_run_answer(container, principal, run_id)


@router.post("/runs/{run_id}/clarify")
async def clarify_run(
    run_id: str,
    body: ClarifyRunRequest,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await run_service.clarify_run(container, principal, run_id, choice=body.choice)


@router.post("/runs/{run_id}/cancel")
async def cancel_run(
    run_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await run_service.cancel_run(container, principal, run_id)


@router.post("/runs/{run_id}/exports")
async def export_run(
    run_id: str,
    body: ExportRunRequest,
    principal: PrincipalDep,
    container: ContainerDep,
) -> Response:
    raw, media_type = await run_service.export_run(container, principal, run_id, fmt=body.format)
    return Response(content=raw, media_type=media_type)


@router.get("/claims/{claim_id}/provenance")
async def get_claim_provenance(
    claim_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await run_service.get_claim_provenance(container, principal, claim_id)
