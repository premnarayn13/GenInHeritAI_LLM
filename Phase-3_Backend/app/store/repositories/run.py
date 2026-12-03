"""Run, event store, step telemetry, answer, and claim provenance repository."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.encryption import decrypt_field, encrypt_field
from app.core.errors import ConflictError, ErrorCode, ScopeError, ValidationError
from app.core.hashing import blake2b_hex
from app.core.ids import IdProvider
from app.core.security import AccessScope
from app.store.models import (
    AnswerRow,
    ClaimEvidenceRow,
    ClaimRow,
    IdempotencyKeyRow,
    RunEventRow,
    RunRow,
    RunStepRow,
)

_ACTIVE_RUN_STATES = ("queued", "planning", "awaiting_clarification", "running")


def _scope_fam(scope: AccessScope) -> str:
    if not scope.family_id:
        raise ScopeError("Family scope required")
    return scope.family_id


class RunRepository:
    """Family-scoped data access for runs, persist-then-stream events, answers, and claims."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def create_run(
        self,
        scope: AccessScope,
        *,
        conversation_id: str,
        ledger_version: int,
        idempotency_key: str,
        request_payload: dict[str, Any],
    ) -> tuple[RunRow, bool]:
        """Create a run enforcing idempotency (422 mismatch) and single active run per conversation (409)."""
        fam_id = _scope_fam(scope)
        req_hash = blake2b_hex(request_payload)

        existing_idem = await self._session.execute(
            select(IdempotencyKeyRow).where(
                IdempotencyKeyRow.principal_id == scope.principal_id,
                IdempotencyKeyRow.key == idempotency_key,
            )
        )
        idem = existing_idem.scalar_one_or_none()
        if idem is not None:
            if idem.request_hash != req_hash:
                raise ValidationError(
                    "Idempotency-Key reused with a different request payload",
                    code=ErrorCode.E_IDEMPOTENCY,
                )
            existing_run = await self.get_run(scope, run_id=idem.run_id)
            return existing_run, True

        active_res = await self._session.execute(
            select(RunRow).where(
                RunRow.conversation_id == conversation_id,
                RunRow.status.in_(_ACTIVE_RUN_STATES),
            )
        )
        active = active_res.scalar_one_or_none()
        if active is not None:
            raise ConflictError(
                f"Conversation already has an active run: {active.id}",
                code=ErrorCode.E_CONFLICT,
                extra={"active_run_id": active.id},
            )

        now = self._clock.now()
        run_id = self._ids.new("run")
        run = RunRow(
            id=run_id,
            conversation_id=conversation_id,
            family_id=fam_id,
            principal_id=scope.principal_id,
            role=scope.role,
            intent="UNKNOWN",
            intent_confidence=0.0,
            status="queued",
            plan_hash=None,
            plan_json=None,
            ledger_version=ledger_version,
            idempotency_key=idempotency_key,
            clarification_count=0,
            error_code=None,
            started_at=None,
            ended_at=None,
            created_at=now,
        )
        idem_row = IdempotencyKeyRow(
            id=self._ids.new("event"),
            principal_id=scope.principal_id,
            key=idempotency_key,
            request_hash=req_hash,
            run_id=run_id,
            created_at=now,
        )
        self._session.add(run)
        await self._session.flush()
        self._session.add(idem_row)
        await self._session.flush()
        return run, False

    async def get_run(self, scope: AccessScope, *, run_id: str) -> RunRow:
        fam_id = _scope_fam(scope)
        stmt = select(RunRow).where(RunRow.id == run_id, RunRow.family_id == fam_id)
        if scope.role != "ADMIN":
            stmt = stmt.where(RunRow.principal_id == scope.principal_id)
        res = await self._session.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Run not found")
        return row

    async def update_run_state(
        self,
        scope: AccessScope,
        *,
        run_id: str,
        status: str,
        intent: str | None = None,
        intent_confidence: float | None = None,
        plan_hash: str | None = None,
        plan_json: str | None = None,
        error_code: str | None = None,
        clarification_count: int | None = None,
    ) -> RunRow:
        run = await self.get_run(scope, run_id=run_id)
        run.status = status
        now = self._clock.now()
        if status == "planning" and run.started_at is None:
            run.started_at = now
        if status in ("completed", "completed_degraded", "failed", "cancelled"):
            run.ended_at = now
        if intent is not None:
            run.intent = intent
        if intent_confidence is not None:
            run.intent_confidence = intent_confidence
        if plan_hash is not None:
            run.plan_hash = plan_hash
        if plan_json is not None:
            run.plan_json = plan_json
        if error_code is not None:
            run.error_code = error_code
        if clarification_count is not None:
            run.clarification_count = clarification_count
        await self._session.flush()
        return run

