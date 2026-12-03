"""Ingestion repository with SHA-256 idempotency and family scope (Part 12)."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.encryption import encrypt_field
from app.core.errors import ScopeError
from app.core.ids import IdProvider
from app.core.security import AccessScope
from app.store.models import IngestionIssueRow, IngestionRow


def _scope_fam(scope: AccessScope) -> str:
    if not scope.family_id:
        raise ScopeError("Family scope required")
    return scope.family_id


class IngestionRepository:
    """Repository for staged ingestions and structured validation issues."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def create_or_get_idempotent(
        self,
        scope: AccessScope,
        *,
        fmt: str,
        sha256: str,
        bytes_size: int,
        raw_payload: str,
        dek: bytes,
    ) -> tuple[IngestionRow, bool]:
        fam_id = _scope_fam(scope)
        existing_res = await self._session.execute(
            select(IngestionRow).where(IngestionRow.family_id == fam_id, IngestionRow.sha256 == sha256)
        )
        existing = existing_res.scalar_one_or_none()
        if existing is not None:
            return existing, True

        ing_id = self._ids.new("ingestion")
        enc = encrypt_field(raw_payload, dek, table="ingestions", column="payload_enc", row_id=ing_id)
        row = IngestionRow(
            id=ing_id,
            family_id=fam_id,
            status="uploaded",
            format=fmt,
            sha256=sha256,
            bytes_size=bytes_size,
            uploaded_by=scope.principal_id,
            summary_json="{}",
            payload_enc=enc,
            resulting_version=None,
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row, False

    async def get_ingestion(self, scope: AccessScope, *, ingestion_id: str) -> IngestionRow:
        fam_id = _scope_fam(scope)
        res = await self._session.execute(
            select(IngestionRow).where(IngestionRow.id == ingestion_id, IngestionRow.family_id == fam_id)
        )
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Ingestion not found")
        return row

    async def update_status_and_issues(
        self,
        scope: AccessScope,
        *,
        ingestion_id: str,
        status: str,
        summary: dict[str, Any],
        issues: list[dict[str, str]],
        resulting_version: int | None = None,
    ) -> IngestionRow:
        fam_id = _scope_fam(scope)
        row = await self.get_ingestion(scope, ingestion_id=ingestion_id)
        row.status = status
        row.summary_json = json.dumps(summary, sort_keys=True)
        if resulting_version is not None:
            row.resulting_version = resulting_version
        now = self._clock.now()
        for issue in issues:
            self._session.add(
                IngestionIssueRow(
                    id=self._ids.new("event"),
                    ingestion_id=ingestion_id,
                    family_id=fam_id,
                    severity=issue["severity"],
                    code=issue["code"],
                    json_path=issue.get("json_path", "$"),
                    message=issue["message"],
                    created_at=now,
                )
            )
        await self._session.flush()
        return row

    async def list_issues(self, scope: AccessScope, *, ingestion_id: str) -> list[IngestionIssueRow]:
        fam_id = _scope_fam(scope)
        await self.get_ingestion(scope, ingestion_id=ingestion_id)
        res = await self._session.execute(
            select(IngestionIssueRow)
            .where(IngestionIssueRow.ingestion_id == ingestion_id, IngestionIssueRow.family_id == fam_id)
            .order_by(IngestionIssueRow.created_at)
        )
        return list(res.scalars().all())
