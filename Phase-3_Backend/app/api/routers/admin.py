"""Admin audit-chain verification and background job listing endpoints (Part 14.2)."""

from __future__ import annotations

import json
from typing import Any

from fastapi import APIRouter

from app.api.deps import AdminDep, ContainerDep
from app.store.repositories import AuditRepository, JobRepository

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/audit/verify")
async def verify_audit_chain(
    _admin: AdminDep,
    container: ContainerDep,
) -> dict[str, Any]:
    async with container.db.session() as session:
        ok, checked = await AuditRepository(session, container.clock).verify_all()
        return {"valid": ok, "entries_checked": checked}


@router.get("/jobs")
async def list_jobs(
    _admin: AdminDep,
    container: ContainerDep,
) -> list[dict[str, Any]]:
    async with container.db.session() as session:
        rows = await JobRepository(session, container.clock, container.ids).list_jobs(limit=100)
        return [
            {
                "id": r.id,
                "kind": r.kind,
                "family_id": str(json.loads(r.payload_json or "{}").get("family_id", "")),
                "status": r.status,
                "attempts": r.attempts,
                "last_error_code": r.last_error_code,
            }
            for r in rows
        ]
