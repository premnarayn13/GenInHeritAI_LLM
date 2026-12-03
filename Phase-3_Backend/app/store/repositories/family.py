"""Family and temporal ledger repository with mandatory AccessScope enforcement (Part 5.3-5.6)."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.encryption import (
    decrypt_field,
    encrypt_field,
    generate_dek,
    unwrap_dek,
    wrap_dek,
)
from app.core.errors import ConflictError, ErrorCode, PolicyError, ScopeError
from app.core.hashing import blake2b_hex
from app.core.ids import IdProvider
from app.core.security import AccessLevel, AccessScope
from app.store.models import (
    AdapterRow,
    AnswerRow,
    ClaimEvidenceRow,
    ClaimRow,
    ConversationRow,
    EvidenceItemRow,
    FamilyAccessRow,
    FamilyKeyRow,
    FamilyRow,
    GenomicEdgeRow,
    GraphEdgeRow,
    GraphNodeRow,
    IndividualRow,
    IngestionIssueRow,
    IngestionRow,
    InsightRow,
    LedgerVersionRow,
    MessageRow,
    PhenotypeObservationRow,
    RunRow,
    SessionEntityRow,
    VariantRecordRow,
)


def _require_family_scope(scope: AccessScope, *, min_level: AccessLevel = AccessLevel.READ) -> str:
    if not scope.family_id:
        raise ScopeError("Family scope is required")
    order = {AccessLevel.READ: 1, AccessLevel.WRITE: 2, AccessLevel.ADMIN: 3}
    if order[scope.required_level] < order[min_level] and scope.role != "ADMIN":
        raise PolicyError("Insufficient access level in scope")
    return scope.family_id


class LedgerRepository:
    """Temporal, family-isolated repository for families and immutable ledger versions.

    Every public method accepts `scope: AccessScope` constructed by `security.authorize`.
    Never provides update_* or delete_* methods for `ledger_versions`.
    """

    def __init__(
        self,
        session: AsyncSession,
        clock: Clock,
        ids: IdProvider,
        master_key: bytes,
        master_key_id: str = "mk-1",
    ) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids
        self._master_key = master_key
        self._master_key_id = master_key_id

    async def create_family(
        self,
        scope: AccessScope,
        *,
        label: str,
        is_synthetic: bool = True,
        org_id: str = "org_default",
    ) -> FamilyRow:
        """Create a family record, wrap a fresh DEK, and grant creator admin access."""
        family_id = scope.family_id or self._ids.new("family")
        now = self._clock.now()
        fam = FamilyRow(
            id=family_id,
            label=label,
            is_synthetic=is_synthetic,
            org_id=org_id,
            current_version=0,
            legal_hold=False,
            created_at=now,
        )
        dek = generate_dek()
        wrapped = wrap_dek(dek, self._master_key, family_id=family_id)
        key_row = FamilyKeyRow(
            family_id=family_id,
            wrapped_data_key=wrapped,
            master_key_id=self._master_key_id,
            created_at=now,
        )
        access = FamilyAccessRow(
            user_id=scope.principal_id,
            family_id=family_id,
            access_level=AccessLevel.ADMIN.value,
            released_view=True,
            granted_by=scope.principal_id,
            expires_at=None,
            created_at=now,
        )
        self._session.add(fam)
        await self._session.flush()
        self._session.add_all([key_row, access])
        await self._session.flush()
        return fam

    async def get_family(self, scope: AccessScope) -> FamilyRow:
        """Return family row enforcing scope membership and role constraints."""
        family_id = _require_family_scope(scope)
        res = await self._session.execute(select(FamilyRow).where(FamilyRow.id == family_id))
        fam = res.scalar_one_or_none()
        if fam is None:
            raise ScopeError("Family not found")
        if scope.role == "STUDENT" and not fam.is_synthetic:
            raise PolicyError("Students may access synthetic families only")
        if scope.role == "RESEARCHER" and not fam.is_synthetic:
            raise PolicyError("Researchers cannot open identifiable real families directly")
        return fam

    async def list_accessible_families(self, scope: AccessScope) -> list[FamilyRow]:
        """List families accessible to `scope.principal_id`."""
        stmt = (
            select(FamilyRow)
            .join(FamilyAccessRow, FamilyAccessRow.family_id == FamilyRow.id)
            .where(FamilyAccessRow.user_id == scope.principal_id)
        )
        if scope.role == "STUDENT":
            stmt = stmt.where(FamilyRow.is_synthetic.is_(True))
        res = await self._session.execute(stmt.order_by(FamilyRow.created_at))
        return list(res.scalars().all())

    async def get_dek(self, scope: AccessScope) -> bytes:
        """Unwrap per-family DEK after verifying family access."""
        family_id = _require_family_scope(scope)
        res = await self._session.execute(select(FamilyKeyRow).where(FamilyKeyRow.family_id == family_id))
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Family encryption key not found")
        return unwrap_dek(row.wrapped_data_key, self._master_key, family_id=family_id)

