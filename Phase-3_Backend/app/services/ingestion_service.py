"""Ingestion upload, 8-stage validation, review, optimistic commit, and reject service (Part 12)."""

from __future__ import annotations

import hashlib
import json
from typing import Any, Literal

from sqlalchemy import select

from app.core.encryption import decrypt_field
from app.core.errors import ConflictError, ErrorCode, PolicyError, ScopeError, ValidationError
from app.core.security import AccessLevel, Principal, authorize
from app.ingestion.parsers import IngestionFormat
from app.ingestion.pipeline import run_ingestion_pipeline
from app.services.container import AppContainer
from app.store.models import FamilyRow, IngestionRow
from app.store.repositories import AuditRepository, IngestionRepository, JobRepository, LedgerRepository


async def _load_family(container: AppContainer, family_id: str) -> FamilyRow:
    async with container.db.session() as session:
        res = await session.execute(select(FamilyRow).where(FamilyRow.id == family_id))
        fam = res.scalar_one_or_none()
        if fam is None:
            raise ScopeError("Family not found")
        return fam


def _ledger_repo(container: AppContainer, session: Any) -> LedgerRepository:
    return LedgerRepository(
        session,
        container.clock,
        container.ids,
        container.settings.master_key_bytes(),
        container.settings.master_data_key_id,
    )


async def upload_and_stage_ingestion(
    container: AppContainer,
    principal: Principal,
    family_id: str,
    *,
    raw_bytes: bytes,
    fmt: IngestionFormat,
    csv_table_type: Literal["individuals", "variants", "phenotypes"] = "individuals",
) -> dict[str, Any]:
    """Persist encrypted upload idempotently and run the 8-stage validator."""
    if principal.role not in ("CLINICIAN", "ADMIN"):
        raise PolicyError("Only clinician or admin roles may upload family ingestions")
    fam = await _load_family(container, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.WRITE,
        allowed_roles=frozenset({"CLINICIAN", "ADMIN"}),
        is_synthetic_family=fam.is_synthetic,
    )
    sha = hashlib.sha256(raw_bytes).hexdigest()
    raw_text = raw_bytes.decode("utf-8", errors="replace")

    async with container.db.session() as session:
        led_repo = _ledger_repo(container, session)
        ing_repo = IngestionRepository(session, container.clock, container.ids)
        dek = await led_repo.get_dek(scope)
        row, existed = await ing_repo.create_or_get_idempotent(
            scope,
            fmt=fmt.value,
            sha256=sha,
            bytes_size=len(raw_bytes),
            raw_payload=raw_text,
            dek=dek,
        )
        if existed:
            issues = await ing_repo.list_issues(scope, ingestion_id=row.id)
            await session.commit()
            return {
                "ingestion_id": row.id,
                "family_id": row.family_id,
                "status": row.status,
                "idempotent_replay": True,
                "issues": [
                    {"code": i.code, "severity": i.severity, "path": i.json_path, "message": i.message} for i in issues
                ],
                "summary": json.loads(row.summary_json),
            }

        cur_view = await led_repo.get_ledger_view(scope) if fam.current_version > 0 else None
        result = run_ingestion_pipeline(
            raw_bytes,
            fmt=fmt,
            csv_table_type=csv_table_type,
            current_ledger=cur_view,
        )
        summary = {
            "stage_history": result.stage_history,
            "diff": result.diff,
            "notes": result.notes,
            "normalized_ledger": result.normalized_ledger,
        }
        issue_dicts = [
            {"severity": i.severity, "code": i.code, "json_path": i.path, "message": i.message} for i in result.issues
        ]
        await ing_repo.update_status_and_issues(
            scope,
            ingestion_id=row.id,
            status=result.status,
            summary=summary,
            issues=issue_dicts,
        )
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "family_id": family_id,
                "action": "ingestion.staged",
                "target_id": row.id,
                "outcome": result.status,
            }
        )
        await session.commit()

        await container.notify(f"ing:{row.id}")
        return {
            "ingestion_id": row.id,
            "family_id": family_id,
            "status": result.status,
            "idempotent_replay": False,
            "issues": issue_dicts,
            "summary": summary,
        }


