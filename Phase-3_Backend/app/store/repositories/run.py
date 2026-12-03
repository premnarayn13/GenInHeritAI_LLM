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

    async def append_event(
        self,
        scope: AccessScope,
        *,
        run_id: str,
        event_type: str,
        data: dict[str, Any],
        seq: int | None = None,
    ) -> RunEventRow:
        await self.get_run(scope, run_id=run_id)
        if seq is None:
            res = await self._session.execute(
                select(func.coalesce(func.max(RunEventRow.seq), 0)).where(RunEventRow.run_id == run_id)
            )
            seq = int(res.scalar_one()) + 1
        row = RunEventRow(
            run_id=run_id,
            seq=seq,
            type=event_type,
            data_json=json.dumps(data, sort_keys=True),
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def list_events_since(
        self,
        scope: AccessScope,
        *,
        run_id: str,
        after_seq: int = 0,
    ) -> list[RunEventRow]:
        await self.get_run(scope, run_id=run_id)
        res = await self._session.execute(
            select(RunEventRow)
            .where(RunEventRow.run_id == run_id, RunEventRow.seq > after_seq)
            .order_by(RunEventRow.seq.asc())
        )
        return list(res.scalars().all())

    async def record_step(
        self,
        scope: AccessScope,
        *,
        run_id: str,
        node_id: str,
        function_id: str,
        status: str,
        duration_ms: int,
        cached: bool = False,
        error_code: str | None = None,
    ) -> None:
        await self.get_run(scope, run_id=run_id)
        row = RunStepRow(
            run_id=run_id,
            node_id=node_id,
            function_id=function_id,
            status=status,
            duration_ms=duration_ms,
            cached=cached,
            error_code=error_code,
            created_at=self._clock.now(),
        )
        await self._session.merge(row)
        await self._session.flush()

    async def save_answer(
        self,
        scope: AccessScope,
        *,
        run_id: str,
        bundle: dict[str, Any],
        core: dict[str, Any],
        claims: list[dict[str, Any]],
        dek: bytes,
    ) -> AnswerRow:
        fam_id = _scope_fam(scope)
        await self.get_run(scope, run_id=run_id)
        now = self._clock.now()
        bundle_json = json.dumps(bundle, sort_keys=True)
        core_json = json.dumps(core, sort_keys=True)
        ans = AnswerRow(
            run_id=run_id,
            family_id=fam_id,
            bundle_enc=encrypt_field(bundle_json, dek, table="answers", column="bundle_enc", row_id=run_id),
            core_enc=encrypt_field(core_json, dek, table="answers", column="core_enc", row_id=run_id),
            bundle_hash=blake2b_hex(bundle),
            created_at=now,
        )
        self._session.add(ans)
        await self._session.flush()
        ev_rows: list[ClaimEvidenceRow] = []
        for clm in claims:
            clm_id = str(clm.get("id") or self._ids.new("claim"))
            self._session.add(
                ClaimRow(
                    id=clm_id,
                    run_id=run_id,
                    family_id=fam_id,
                    kind=str(clm["kind"]),
                    text_enc=encrypt_field(str(clm["text"]), dek, table="claims", column="text_enc", row_id=clm_id),
                    confidence_value=float(clm.get("confidence", {}).get("value", 0.0)),
                    confidence_basis=str(clm.get("confidence", {}).get("basis", "")),
                    created_at=now,
                )
            )
            for ev_ref in clm.get("evidence_links", []):
                ev_rows.append(
                    ClaimEvidenceRow(
                        id=self._ids.new("evidence"),
                        claim_id=clm_id,
                        family_id=fam_id,
                        ref_type=str(ev_ref["ref_type"]),
                        ref_id=str(ev_ref["ref_id"]),
                        ledger_version=int(ev_ref.get("ledger_version", bundle.get("ledger_version", 1))),
                        created_at=now,
                    )
                )
        await self._session.flush()
        if ev_rows:
            self._session.add_all(ev_rows)
            await self._session.flush()
        return ans

    async def get_answer(self, scope: AccessScope, *, run_id: str, dek: bytes) -> dict[str, Any]:
        await self.get_run(scope, run_id=run_id)
        res = await self._session.execute(select(AnswerRow).where(AnswerRow.run_id == run_id))
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Answer not found")
        raw = decrypt_field(row.bundle_enc, dek, table="answers", column="bundle_enc", row_id=run_id)
        data: dict[str, Any] = json.loads(raw)
        return data

    async def get_claim_provenance(self, scope: AccessScope, *, claim_id: str, dek: bytes) -> dict[str, Any]:
        fam_id = _scope_fam(scope)
        res = await self._session.execute(select(ClaimRow).where(ClaimRow.id == claim_id, ClaimRow.family_id == fam_id))
        claim = res.scalar_one_or_none()
        if claim is None:
            raise ScopeError("Claim not found")
        run = await self.get_run(scope, run_id=claim.run_id)
        ev_res = await self._session.execute(select(ClaimEvidenceRow).where(ClaimEvidenceRow.claim_id == claim_id))
        evidence_rows = [
            {"ref_type": e.ref_type, "ref_id": e.ref_id, "ledger_version": e.ledger_version}
            for e in ev_res.scalars().all()
        ]
        text = decrypt_field(claim.text_enc, dek, table="claims", column="text_enc", row_id=claim.id)
        return {
            "claim_id": claim.id,
            "run_id": run.id,
            "kind": claim.kind,
            "text": text,
            "confidence_value": claim.confidence_value,
            "confidence_basis": claim.confidence_basis,
            "plan_hash": run.plan_hash,
            "ledger_version": run.ledger_version,
            "evidence": evidence_rows,
        }
