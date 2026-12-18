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


async def get_ingestion_status(
    container: AppContainer,
    principal: Principal,
    ingestion_id: str,
) -> dict[str, Any]:
    async with container.db.session() as session:
        res = await session.execute(select(IngestionRow).where(IngestionRow.id == ingestion_id))
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Ingestion not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == row.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal,
            family_id=row.family_id,
            required_level=AccessLevel.WRITE,
            allowed_roles=frozenset({"CLINICIAN", "ADMIN"}),
            is_synthetic_family=fam.is_synthetic,
        )
        ing_repo = IngestionRepository(session, container.clock, container.ids)
        issues = await ing_repo.list_issues(scope, ingestion_id=ingestion_id)
        summary = json.loads(row.summary_json)
        return {
            "ingestion_id": row.id,
            "family_id": row.family_id,
            "status": row.status,
            "format": row.format,
            "sha256": row.sha256,
            "resulting_version": row.resulting_version,
            "issues": [
                {"code": i.code, "severity": i.severity, "path": i.json_path, "message": i.message} for i in issues
            ],
            "diff": summary.get("diff", {}),
            "stage_history": summary.get("stage_history", []),
        }


async def commit_ingestion(
    container: AppContainer,
    principal: Principal,
    ingestion_id: str,
    *,
    expected_parent_version: int,
) -> dict[str, Any]:
    if principal.role not in ("CLINICIAN", "ADMIN"):
        raise PolicyError("Only clinician or admin roles may commit ledger versions")

    async with container.db.session() as session:
        res = await session.execute(select(IngestionRow).where(IngestionRow.id == ingestion_id))
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Ingestion not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == row.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal,
            family_id=row.family_id,
            required_level=AccessLevel.WRITE,
            allowed_roles=frozenset({"CLINICIAN", "ADMIN"}),
            is_synthetic_family=fam.is_synthetic,
        )
        if row.status == "committed":
            raise ConflictError("Ingestion already committed", code=ErrorCode.E_CONFLICT)
        if row.status not in ("needs_review", "needs_data"):
            raise ValidationError(f"Ingestion in state {row.status!r} cannot be committed")

        summary = json.loads(row.summary_json)
        norm = summary.get("normalized_ledger")
        if not isinstance(norm, dict):
            if row.payload_enc is None:
                raise ValidationError("Missing encrypted ingestion payload")
            led_repo = _ledger_repo(container, session)
            dek = await led_repo.get_dek(scope)
            raw_text = decrypt_field(row.payload_enc, dek, table="ingestions", column="payload_enc", row_id=row.id)
            parsed = run_ingestion_pipeline(raw_text.encode("utf-8"), fmt=IngestionFormat(row.format))
            norm = parsed.normalized_ledger or {}

        inds = [{**ind, "pedigree_id": str(ind.get("pedigree_id") or ind["id"])} for ind in norm.get("individuals", [])]
        led_repo = _ledger_repo(container, session)
        ver_row = await led_repo.commit_version(
            scope,
            expected_parent_version=expected_parent_version,
            individuals=inds,
            genomic_edges=list(norm.get("genomic_edges", [])),
            variant_records=list(norm.get("variant_records", [])),
            phenotype_observations=list(norm.get("phenotype_observations", [])),
            evidence_items=list(norm.get("evidence_items", [])),
            ingestion_id=ingestion_id,
        )

        ing_repo = IngestionRepository(session, container.clock, container.ids)
        await ing_repo.update_status_and_issues(
            scope,
            ingestion_id=ingestion_id,
            status="committed",
            summary=summary,
            issues=[],
            resulting_version=ver_row.version,
        )
        jobs = JobRepository(session, container.clock, container.ids)
        await jobs.enqueue(
            kind="insight_recompute",
            payload={"family_id": row.family_id, "version": ver_row.version},
            dedupe_key=f"ins:{row.family_id}:{ver_row.version}",
        )
        await jobs.enqueue(
            kind="cache_invalidate",
            payload={"family_id": row.family_id, "version": ver_row.version},
            dedupe_key=f"inv:{row.family_id}:{ver_row.version}",
        )
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "family_id": row.family_id,
                "action": "ingestion.committed",
                "target_id": ingestion_id,
                "ledger_version": ver_row.version,
                "outcome": "committed",
            }
        )
        await session.commit()
        await container.notify(f"ing:{ingestion_id}")
        return {
            "ingestion_id": ingestion_id,
            "family_id": row.family_id,
            "status": "committed",
            "version": ver_row.version,
            "content_hash": ver_row.content_hash,
        }


async def reject_ingestion(
    container: AppContainer,
    principal: Principal,
    ingestion_id: str,
) -> dict[str, Any]:
    if principal.role not in ("CLINICIAN", "ADMIN"):
        raise PolicyError("Only clinician or admin roles may reject ingestions")
    async with container.db.session() as session:
        res = await session.execute(select(IngestionRow).where(IngestionRow.id == ingestion_id))
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Ingestion not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == row.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal,
            family_id=row.family_id,
            required_level=AccessLevel.WRITE,
            allowed_roles=frozenset({"CLINICIAN", "ADMIN"}),
            is_synthetic_family=fam.is_synthetic,
        )
        ing_repo = IngestionRepository(session, container.clock, container.ids)
        summary = json.loads(row.summary_json)
        await ing_repo.update_status_and_issues(
            scope, ingestion_id=ingestion_id, status="rejected", summary=summary, issues=[]
        )
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "family_id": row.family_id,
                "action": "ingestion.rejected",
                "target_id": ingestion_id,
                "outcome": "rejected",
            }
        )
        await session.commit()
        await container.notify(f"ing:{ingestion_id}")
        return {"ingestion_id": ingestion_id, "status": "rejected"}
