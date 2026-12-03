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

    async def commit_version(
        self,
        scope: AccessScope,
        *,
        expected_parent_version: int,
        individuals: list[dict[str, Any]],
        genomic_edges: list[dict[str, Any]],
        variant_records: list[dict[str, Any]],
        phenotype_observations: list[dict[str, Any]],
        evidence_items: list[dict[str, Any]],
        ingestion_id: str | None = None,
    ) -> LedgerVersionRow:
        """Create immutable ledger version N+1 with optimistic locking."""
        family_id = _require_family_scope(scope, min_level=AccessLevel.WRITE)
        fam = await self.get_family(scope)
        if fam.current_version != expected_parent_version:
            raise ConflictError(
                f"Expected parent version {expected_parent_version}, current is {fam.current_version}",
                code=ErrorCode.E_CONFLICT,
            )

        new_version = expected_parent_version + 1
        now = self._clock.now()
        dek = await self.get_dek(scope)

        # Retire active rows prior to writing the new snapshot rows
        for model in (
            IndividualRow,
            GenomicEdgeRow,
            VariantRecordRow,
            PhenotypeObservationRow,
            EvidenceItemRow,
        ):
            await self._session.execute(
                update(model)
                .where(model.family_id == family_id, model.retired_version.is_(None))
                .values(retired_version=new_version)
            )

        for ind in individuals:
            ind_id = self._ids.new("individual")
            self._session.add(
                IndividualRow(
                    id=ind_id,
                    family_id=family_id,
                    pedigree_id=str(ind["pedigree_id"]),
                    sex=str(ind.get("sex", "UNKNOWN")),
                    karyotype=str(ind.get("karyotype", "46,XX")),
                    affected_status=str(ind.get("affected_status", "UNKNOWN")),
                    birth_year=ind.get("birth_year"),
                    death_year=ind.get("death_year"),
                    is_proband=bool(ind.get("is_proband", False)),
                    is_ghost=bool(ind.get("is_ghost", False)),
                    twin_group_id=ind.get("twin_group_id"),
                    twin_zygosity=ind.get("twin_zygosity"),
                    meta_enc=encrypt_field(
                        json.dumps(ind.get("metadata", {})),
                        dek,
                        table="individuals",
                        column="meta_enc",
                        row_id=ind_id,
                    )
                    if ind.get("metadata")
                    else None,
                    first_version=new_version,
                    retired_version=None,
                    created_at=now,
                )
            )

        for edge in genomic_edges:
            self._session.add(
                GenomicEdgeRow(
                    id=self._ids.new("edge"),
                    family_id=family_id,
                    edge_type=str(edge["edge_type"]),
                    parent_id=str(edge["parent_id"]),
                    child_id=str(edge["child_id"]),
                    certainty=str(edge.get("certainty", "STATED")),
                    verification_method=edge.get("verification_method"),
                    first_version=new_version,
                    retired_version=None,
                    created_at=now,
                )
            )

        for var in variant_records:
            self._session.add(
                VariantRecordRow(
                    id=self._ids.new("variant"),
                    family_id=family_id,
                    individual_id=str(var["individual_id"]),
                    locus_id=str(var.get("locus_id", var.get("gene_symbol", "UNKNOWN"))),
                    chromosome=str(var.get("chromosome", "1")),
                    pos_start=int(var.get("pos_start", 0)),
                    pos_end=int(var.get("pos_end", 0)),
                    hgvs_c=var.get("hgvs_c"),
                    hgvs_p=var.get("hgvs_p"),
                    hgvs_g=var.get("hgvs_g"),
                    gene_symbol=str(var.get("gene_symbol", "UNKNOWN")),
                    transcript=var.get("transcript"),
                    zygosity=str(var.get("zygosity", "UNKNOWN")),
                    vaf=var.get("vaf"),
                    epistemic_state=str(var.get("epistemic_state", "STRICT_UNKNOWN")),
                    unknown_subtype=var.get("unknown_subtype"),
                    assay_scope_json=json.dumps(var.get("assay_scope", {}), sort_keys=True),
                    evidence_tier=str(var.get("evidence_tier", "T1")),
                    evidence_id=var.get("evidence_id"),
                    lifted=bool(var.get("lifted", False)),
                    homology_risk=bool(var.get("homology_risk", False)),
                    first_version=new_version,
                    retired_version=None,
                    created_at=now,
                )
            )

        for phe in phenotype_observations:
            self._session.add(
                PhenotypeObservationRow(
                    id=self._ids.new("phenotype"),
                    family_id=family_id,
                    individual_id=str(phe["individual_id"]),
                    hpo_id=str(phe["hpo_id"]),
                    hpo_label=str(phe.get("hpo_label", phe["hpo_id"])),
                    onset_age=phe.get("onset_age"),
                    epistemic_state=str(phe.get("epistemic_state", "VERIFIED_PRESENT")),
                    evidence_tier=str(phe.get("evidence_tier", "T2")),
                    evidence_id=phe.get("evidence_id"),
                    first_version=new_version,
                    retired_version=None,
                    created_at=now,
                )
            )

        for ev in evidence_items:
            self._session.add(
                EvidenceItemRow(
                    id=self._ids.new("evidence"),
                    family_id=family_id,
                    tier=str(ev.get("tier", "T1")),
                    lab_id=str(ev.get("lab_id", "UNKNOWN")),
                    clia_id=ev.get("clia_id"),
                    assay_type=str(ev.get("assay_type", "UNKNOWN")),
                    assay_scope_json=json.dumps(ev.get("assay_scope", {}), sort_keys=True),
                    report_date=ev.get("report_date"),
                    first_version=new_version,
                    retired_version=None,
                    created_at=now,
                )
            )

        normalised_payload: dict[str, Any] = {
            "family_id": family_id,
            "version": new_version,
            "individuals": sorted(individuals, key=lambda x: str(x["pedigree_id"])),
            "genomic_edges": sorted(
                genomic_edges,
                key=lambda x: (str(x["edge_type"]), str(x["parent_id"]), str(x["child_id"])),
            ),
            "variant_records": sorted(
                variant_records,
                key=lambda x: (str(x["individual_id"]), str(x.get("locus_id", "")), str(x.get("hgvs_c", ""))),
            ),
            "phenotype_observations": sorted(
                phenotype_observations,
                key=lambda x: (str(x["individual_id"]), str(x["hpo_id"])),
            ),
            "evidence_items": sorted(evidence_items, key=lambda x: str(x.get("id", ""))),
        }
        digest = blake2b_hex(normalised_payload)
        payload_enc = encrypt_field(
            json.dumps(normalised_payload, sort_keys=True),
            dek,
            table="ledger_versions",
            column="payload_enc",
            row_id=f"{family_id}:{new_version}",
        )

        ver_row = LedgerVersionRow(
            family_id=family_id,
            version=new_version,
            parent_version=expected_parent_version,
            content_hash=digest,
            committed_by=scope.principal_id,
            ingestion_id=ingestion_id,
            payload_enc=payload_enc,
            schema_version=1,
            created_at=now,
        )
        self._session.add(ver_row)
        fam.current_version = new_version
        await self._session.flush()
        return ver_row

    async def get_ledger_view(self, scope: AccessScope, *, version: int | None = None) -> dict[str, Any]:
        """Return temporal snapshot view at `version` (or current) enforcing role views."""
        family_id = _require_family_scope(scope)
        fam = await self.get_family(scope)
        target_ver = fam.current_version if version is None else version
        if target_ver <= 0:
            return {
                "family_id": family_id,
                "version": 0,
                "is_synthetic": fam.is_synthetic,
                "individuals": [],
                "genomic_edges": [],
                "variant_records": [],
                "phenotype_observations": [],
                "evidence_items": [],
            }

        res = await self._session.execute(
            select(LedgerVersionRow).where(
                LedgerVersionRow.family_id == family_id,
                LedgerVersionRow.version == target_ver,
            )
        )
        ver_row = res.scalar_one_or_none()
        if ver_row is None:
            raise ScopeError("Ledger version not found")

        dek = await self.get_dek(scope)
        raw = decrypt_field(
            ver_row.payload_enc,
            dek,
            table="ledger_versions",
            column="payload_enc",
            row_id=f"{family_id}:{target_ver}",
        )
        data: dict[str, Any] = json.loads(raw)
        data["content_hash"] = ver_row.content_hash
        data["is_synthetic"] = fam.is_synthetic

        if scope.released_view_only:
            data["evidence_items"] = []
            for var in data.get("variant_records", []):
                var.pop("vaf", None)
        return data

    async def verify_version_hash(self, scope: AccessScope, *, version: int) -> bool:
        """Recompute blake2b over decrypted version payload and compare to stored hash."""
        family_id = _require_family_scope(scope)
        res = await self._session.execute(
            select(LedgerVersionRow).where(
                LedgerVersionRow.family_id == family_id,
                LedgerVersionRow.version == version,
            )
        )
        ver_row = res.scalar_one_or_none()
        if ver_row is None:
            raise ScopeError("Ledger version not found")
        dek = await self.get_dek(scope)
        raw = decrypt_field(
            ver_row.payload_enc,
            dek,
            table="ledger_versions",
            column="payload_enc",
            row_id=f"{family_id}:{version}",
        )
        payload = json.loads(raw)
        return blake2b_hex(payload) == ver_row.content_hash

    async def list_versions(self, scope: AccessScope) -> list[LedgerVersionRow]:
        """List immutable version history for a family."""
        family_id = _require_family_scope(scope)
        await self.get_family(scope)
        res = await self._session.execute(
            select(LedgerVersionRow)
            .where(LedgerVersionRow.family_id == family_id)
            .order_by(LedgerVersionRow.version.desc())
        )
        return list(res.scalars().all())

    async def set_legal_hold(self, scope: AccessScope, *, hold: bool) -> FamilyRow:
        """Set or clear legal hold flag on a family."""
        _require_family_scope(scope, min_level=AccessLevel.ADMIN)
        fam = await self.get_family(scope)
        fam.legal_hold = hold
        await self._session.flush()
        return fam

    async def delete_family(self, scope: AccessScope) -> None:
        """Delete family ledger/chat/graph/insight data unless under legal hold (Part 5.6).

        Audit records in `audit_log` are retained (hashes and IDs only).
        """
        family_id = _require_family_scope(scope, min_level=AccessLevel.ADMIN)
        fam = await self.get_family(scope)
        if fam.legal_hold:
            raise ConflictError("Family record is under legal hold and cannot be purged")

        for tbl in (
            ClaimEvidenceRow,
            ClaimRow,
            AnswerRow,
            SessionEntityRow,
            MessageRow,
            RunRow,
            ConversationRow,
            IngestionIssueRow,
            IngestionRow,
            GraphEdgeRow,
            GraphNodeRow,
            InsightRow,
            AdapterRow,
            IndividualRow,
            GenomicEdgeRow,
            VariantRecordRow,
            PhenotypeObservationRow,
            EvidenceItemRow,
            FamilyKeyRow,
            FamilyAccessRow,
        ):
            await self._session.execute(delete(tbl).where(tbl.family_id == family_id))

        await self._session.execute(delete(FamilyRow).where(FamilyRow.id == family_id))
        await self._session.flush()
