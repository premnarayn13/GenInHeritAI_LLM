"""Run orchestration lifecycle: understand, clarify, plan, execute DAG, visualise, compose, stream & export."""

from __future__ import annotations

import asyncio
import json
import time
from typing import Any, Literal, cast

from pydantic import JsonValue
from sqlalchemy import select

from app.clients.models import AnonymousPayload
from app.clients.protocols import NarratorClient
from app.core.errors import AppError, ConflictError, ErrorCode, ScopeError, ValidationError
from app.core.logging import get_logger
from app.core.metrics import PLAN_SIZE, RUN_DURATION_SECONDS, RUNS_TOTAL
from app.core.security import AccessLevel, AccessScope, Principal, authorize, sanitize_user_text
from app.fhir.mappers import DECISION_SUPPORT_DISCLAIMER, export_format_bytes
from app.intelligence.detectors import extract_planner_flags, run_all_detectors
from app.intelligence.graph import build_property_graph
from app.orchestrator.contracts import EventType, Role
from app.orchestrator.domain import Intent
from app.orchestrator.entities import (
    SessionEntityState,
    extract_entities,
    resolve_followup,
    update_salience,
)
from app.orchestrator.executor import Blackboard, Executor, RunContext
from app.orchestrator.narration import (
    apply_role_policy_filter,
    attach_citations,
    generate_verified_narrative,
)
from app.services.container import AppContainer
from app.store.models import ConversationRow, FamilyAccessRow, FamilyRow, MessageRow, RunRow
from app.store.repositories import (
    AuditRepository,
    ConversationRepository,
    LedgerRepository,
    RunRepository,
)
from app.viz.selector import VisualSelectionDataShapes, select_visuals

_logger = get_logger("run_service")

_ALLOWED_OPTIONS = frozenset({"deep_mode", "want_export", "want_visual", "format"})


def _ledger_repo(container: AppContainer, session: Any) -> LedgerRepository:
    return LedgerRepository(
        session,
        container.clock,
        container.ids,
        container.settings.master_key_bytes(),
        container.settings.master_data_key_id,
    )


async def _emit(
    container: AppContainer,
    scope: AccessScope,
    run_id: str,
    event_type: EventType | str,
    data: dict[str, Any],
) -> int:
    """Persist-then-publish event into DB and notify SSE listeners (Part 6.5)."""
    etype = event_type.value if isinstance(event_type, EventType) else str(event_type)
    async with container.event_lock_for(run_id), container.db.session() as session:
        row = await RunRepository(session, container.clock, container.ids).append_event(
            scope,
            run_id=run_id,
            event_type=etype,
            data=data,
        )
        await session.commit()
        seq = row.seq
    await container.notify(run_id)
    return seq


class _ServiceEventSink:
    """Bridges kernel Executor EventSink into persisted DB + Condition notifications."""

    def __init__(self, container: AppContainer, scope: AccessScope, run_id: str) -> None:
        self._container = container
        self._scope = scope
        self._run_id = run_id

    async def emit(self, type: EventType, data: dict[str, JsonValue]) -> None:
        etype = type.value
        clean_data: dict[str, Any] = dict(data)
        # Redact inputs/outputs from step events (Part 14.4)
        for forbidden_k in ("inputs", "outputs"):
            clean_data.pop(forbidden_k, None)
        async with self._container.event_lock_for(self._run_id), self._container.db.session() as session:
            repo = RunRepository(session, self._container.clock, self._container.ids)
            await repo.append_event(self._scope, run_id=self._run_id, event_type=etype, data=clean_data)
            if etype in ("step.completed", "step.failed", "step.skipped"):
                raw_dur = clean_data.get("duration_ms", 0)
                dur_ms = int(raw_dur) if isinstance(raw_dur, (int, float)) else 0
                await repo.record_step(
                    self._scope,
                    run_id=self._run_id,
                    node_id=str(clean_data.get("node_id", clean_data.get("function_id", ""))),
                    function_id=str(clean_data.get("function_id", "")),
                    status=etype.split(".", 1)[1],
                    duration_ms=dur_ms,
                    cached=bool(clean_data.get("cached", False)),
                    error_code=str(clean_data["error_code"]) if clean_data.get("error_code") else None,
                )
            await session.commit()
        await self._container.notify(self._run_id)


class _NarratorClientBridge:
    """Adapts `NarratorClient` (`AnonymousPayload, role`) to `NarratorClientLookup`."""

    def __init__(self, inner: NarratorClient, role: str) -> None:
        self._inner = inner
        self._role = role

    async def narrate(self, payload: Any) -> str:
        anon = AnonymousPayload(
            intent=str(getattr(payload, "intent", "T01")),
            role=self._role,
            headline_hint=str(getattr(payload, "headline", "")),
            claims=tuple(
                c.model_dump() if hasattr(c, "model_dump") else dict(c) for c in getattr(payload, "slot_claims", ())
            ),
            hypotheses=tuple(dict(h) for h in getattr(payload, "hypotheses", ())),
            unknowns=tuple({"resolution": r} for r in getattr(payload, "unknown_resolutions", ())),
            caveats=(),
            numbers=tuple(str(x) for x in getattr(payload, "allowed_numbers", ())),
        )
        return await self._inner.narrate(anon, self._role)


async def create_and_start_run(
    container: AppContainer,
    principal: Principal,
    conversation_id: str,
    *,
    question: str,
    idempotency_key: str,
    options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate, enforce admission/idempotency/scope, persist queued run, and spawn background task."""
    if not container.accepting_runs:
        raise AppError(ErrorCode.E_INTERRUPTED, "Server shutting down; not accepting new runs")

    opts = dict(options or {})
    unknown_opts = set(opts) - _ALLOWED_OPTIONS
    if unknown_opts:
        raise ValidationError(f"Unsupported run option keys: {sorted(unknown_opts)}")

    clean_q = sanitize_user_text(question, max_length=2000)

    if container.queued_count >= container.settings.run_queue_size:
        raise AppError(ErrorCode.E_RATE, "Run queue is full", retry_after=5)
    if container.active_user_runs.get(principal.user_id, 0) >= container.settings.max_runs_per_user:
        raise AppError(ErrorCode.E_RATE, "Per-user active run limit reached", retry_after=5)

    async with container.db.session() as session:
        c_res = await session.execute(select(ConversationRow).where(ConversationRow.id == conversation_id))
        crow = c_res.scalar_one_or_none()
        if crow is None:
            raise ScopeError("Conversation not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == crow.family_id))
        fam = fam_res.scalar_one()
        acc_res = await session.execute(
            select(FamilyAccessRow).where(
                FamilyAccessRow.family_id == fam.id,
                FamilyAccessRow.user_id == principal.user_id,
            )
        )
        acc = acc_res.scalar_one_or_none()
        released_view = True if principal.role == "ADMIN" else bool(acc and acc.released_view)

        scope = authorize(
            principal,
            family_id=crow.family_id,
            required_level=AccessLevel.READ,
            is_synthetic_family=fam.is_synthetic,
        )
        conv_repo = ConversationRepository(session, container.clock, container.ids)
        await conv_repo.get_conversation(scope, conversation_id=conversation_id)

        run_repo = RunRepository(session, container.clock, container.ids)
        run, replayed = await run_repo.create_run(
            scope,
            conversation_id=conversation_id,
            ledger_version=fam.current_version,
            idempotency_key=idempotency_key,
            request_payload={"conversation_id": conversation_id, "question": clean_q, "options": opts},
        )
        if replayed:
            await session.commit()
            return {
                "run_id": run.id,
                "status": run.status,
                "status_url": f"/v1/runs/{run.id}",
                "events_url": f"/v1/runs/{run.id}/events",
                "replayed": True,
            }

        dek = await _ledger_repo(container, session).get_dek(scope)
        await conv_repo.append_message(
            scope,
            conversation_id=conversation_id,
            author="user",
            plaintext=clean_q,
            dek=dek,
            entities={},
            run_id=run.id,
        )
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "family_id": fam.id,
                "action": "run.created",
                "target_id": run.id,
                "ledger_version": fam.current_version,
                "outcome": "queued",
            }
        )
        await session.commit()

    container.queued_count += 1
    container.active_user_runs[principal.user_id] = container.active_user_runs.get(principal.user_id, 0) + 1
    task = asyncio.create_task(
        _run_background_worker(
            container,
            scope,
            principal,
            run.id,
            conversation_id,
            clean_q,
            opts,
            fam.is_synthetic,
            released_view,
        ),
        name=f"run-{run.id}",
    )
    container.active_run_tasks[run.id] = task
    return {
        "run_id": run.id,
        "status": "queued",
        "status_url": f"/v1/runs/{run.id}",
        "events_url": f"/v1/runs/{run.id}/events",
        "replayed": False,
    }


async def _run_background_worker(
    container: AppContainer,
    scope: AccessScope,
    principal: Principal,
    run_id: str,
    conversation_id: str,
    question: str,
    options: dict[str, Any],
    is_synthetic: bool,
    released_view: bool,
) -> None:
    try:
        async with container.run_semaphore:
            container.queued_count = max(0, container.queued_count - 1)
            await _execute_run_lifecycle(
                container,
                scope,
                principal,
                run_id,
                conversation_id,
                question,
                options,
                is_synthetic,
                released_view,
            )
    finally:
        cur = container.active_user_runs.get(principal.user_id, 1) - 1
        if cur <= 0:
            container.active_user_runs.pop(principal.user_id, None)
        else:
            container.active_user_runs[principal.user_id] = cur
        container.active_run_tasks.pop(run_id, None)


