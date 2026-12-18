"""Background job worker & startup/shutdown run reconciliation (Part 16.1)."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select

from app.core.errors import ErrorCode
from app.core.logging import get_logger
from app.core.security import AccessLevel, AccessScope
from app.intelligence.detectors import run_all_detectors
from app.intelligence.graph import build_property_graph
from app.orchestrator.contracts import EventType
from app.services.container import AppContainer
from app.store.models import FamilyRow, RunEventRow, RunRow
from app.store.repositories import AuditRepository, IntelligenceRepository, JobRepository, LedgerRepository

_logger = get_logger("job_worker")


async def reconcile_interrupted_runs(
    container: AppContainer,
    *,
    reason_code: str = ErrorCode.E_INTERRUPTED.value,
) -> int:
    """Reconcile any stranded `queued`/`planning`/`running` runs to `failed(E_INTERRUPTED)` (Part 16.1)."""
    count = 0
    now = container.clock.now()
    async with container.db.session() as session:
        res = await session.execute(select(RunRow).where(RunRow.status.in_(("queued", "planning", "running"))))
        for run in res.scalars().all():
            run.status = "failed"
            run.error_code = reason_code
            run.ended_at = now
            session.add(
                RunEventRow(
                    run_id=run.id,
                    seq=999999,
                    type=EventType.RUN_FAILED.value,
                    data_json=f'{{"error_code":"{reason_code}"}}',
                    created_at=now,
                )
            )
            count += 1
        await session.commit()
    if count:
        _logger.warning("reconciled_interrupted_runs", count=count, error_code=reason_code)
    return count


async def process_next_job(container: AppContainer, *, worker_id: str = "worker-1") -> dict[str, Any] | None:
    """Claim and idempotently execute one queued background job (`insight_recompute`, `cache_invalidate`, etc.)."""
    async with container.db.session() as session:
        jobs = JobRepository(session, container.clock, container.ids)
        job = await jobs.claim_next(worker_id=worker_id)
        if job is None:
            await session.commit()
            return None

        try:
            payload: dict[str, Any] = json.loads(job.payload_json or "{}")
            family_id = str(payload.get("family_id") or "")
            if job.kind == "insight_recompute" and family_id:
                fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == family_id))
                fam = fam_res.scalar_one_or_none()
                if fam is not None:
                    scope = AccessScope(
                        principal_id="system",
                        role="ADMIN",
                        family_id=fam.id,
                        required_level=AccessLevel.ADMIN,
                        is_synthetic_family=fam.is_synthetic,
                    )
                    led_repo = LedgerRepository(
                        session,
                        container.clock,
                        container.ids,
                        container.settings.master_key_bytes(),
                        container.settings.master_data_key_id,
                    )
                    snap = await led_repo.get_ledger_view(scope)
                    pg = build_property_graph(snap, knowledge=container.knowledge)
                    detected = run_all_detectors(pg, knowledge=container.knowledge)
                    intel_repo = IntelligenceRepository(session, container.clock, container.ids)
                    await intel_repo.save_graph(
                        scope,
                        ledger_version=int(snap.get("version", 1)),
                        nodes=[n.model_dump() for n in pg.nodes],
                        edges=[e.model_dump() for e in pg.edges],
                    )
                    await intel_repo.save_insights(
                        scope,
                        ledger_version=int(snap.get("version", 1)),
                        insights=[
                            {
                                "type": ins.type,
                                "strength": ins.strength,
                                "entities": list(ins.entities),
                                "evidence": list(ins.evidence_ids),
                                "caveats": list(ins.caveats),
                                "status": ins.status,
                                "detector_version": ins.detector_version,
                            }
                            for ins in detected
                        ],
                    )
            elif job.kind == "cache_invalidate":
                container.cache = type(container.cache)(max_entries=1024)
            elif job.kind == "audit_verify":
                ok, checked = await AuditRepository(session, container.clock).verify_all()
                if not ok:
                    _logger.critical("audit_chain_verification_failed", checked=checked)
            await jobs.mark_done(job_id=job.id)
            await session.commit()
            return {"job_id": job.id, "kind": job.kind, "status": "done"}
        except Exception as exc:  # noqa: BLE001 — worker boundary marks job failed cleanly
            status = await jobs.mark_failed(job_id=job.id, error_code=ErrorCode.E_INTERNAL.value)
            await session.commit()
            _logger.error("job_execution_failed", job_id=job.id, kind=job.kind, error_type=type(exc).__name__)
            return {"job_id": job.id, "kind": job.kind, "status": status}


async def mark_active_runs_aborted(container: AppContainer) -> int:
    """Ensure remaining non-terminal runs mark failed(E_INTERRUPTED) cleanly before DB shutdown."""
    return await reconcile_interrupted_runs(container, reason_code=ErrorCode.E_INTERRUPTED.value)
