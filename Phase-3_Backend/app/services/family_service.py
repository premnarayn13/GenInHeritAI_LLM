"""Family, Ledger, Pedigree, Insights, and Property Graph service."""

from __future__ import annotations

from typing import Any

from sqlalchemy import select

from app.core.errors import PolicyError, ScopeError
from app.core.security import AccessLevel, Principal, authorize
from app.intelligence.detectors import run_all_detectors
from app.intelligence.graph import build_property_graph, query_subgraph, shortest_evidence_path
from app.services.container import AppContainer
from app.store.models import FamilyAccessRow, FamilyRow
from app.store.repositories import IntelligenceRepository, LedgerRepository
from app.viz.pedigree_layout import layout_pedigree
from app.viz.pooling import pool_and_suppress


async def _load_family_and_release(
    container: AppContainer,
    principal: Principal,
    family_id: str,
) -> tuple[FamilyRow, bool]:
    async with container.db.session() as session:
        res = await session.execute(select(FamilyRow).where(FamilyRow.id == family_id))
        fam = res.scalar_one_or_none()
        if fam is None:
            raise ScopeError("Family not found")
        if principal.role == "ADMIN":
            return fam, True
        acc_res = await session.execute(
            select(FamilyAccessRow).where(
                FamilyAccessRow.family_id == family_id,
                FamilyAccessRow.user_id == principal.user_id,
            )
        )
        acc = acc_res.scalar_one_or_none()
        return fam, bool(acc.released_view) if acc is not None else False


def _ledger_repo(container: AppContainer, session: Any) -> LedgerRepository:
    return LedgerRepository(
        session,
        container.clock,
        container.ids,
        container.settings.master_key_bytes(),
        container.settings.master_data_key_id,
    )


async def list_accessible_families(container: AppContainer, principal: Principal) -> list[dict[str, Any]]:
    async with container.db.session() as session:
        if principal.role == "ADMIN":
            res = await session.execute(select(FamilyRow))
            return [
                {
                    "id": r.id,
                    "label": r.label,
                    "current_version": r.current_version,
                    "is_synthetic": r.is_synthetic,
                    "released_view": True,
                    "legal_hold": r.legal_hold,
                }
                for r in res.scalars().all()
            ]
        acc_rows = (
            (await session.execute(select(FamilyAccessRow).where(FamilyAccessRow.user_id == principal.user_id)))
            .scalars()
            .all()
        )
        rel_by_fam = {a.family_id: bool(a.released_view) for a in acc_rows}
        if not rel_by_fam:
            return []
        fam_rows = (await session.execute(select(FamilyRow).where(FamilyRow.id.in_(rel_by_fam)))).scalars().all()
        tuples = [(r, rel_by_fam[r.id]) for r in fam_rows if principal.role != "STUDENT" or r.is_synthetic]
        return [
            {
                "id": r.id,
                "label": "Cohort Family" if principal.role == "RESEARCHER" else r.label,
                "current_version": r.current_version,
                "is_synthetic": r.is_synthetic,
                "released_view": rel,
                "legal_hold": r.legal_hold,
            }
            for r, rel in tuples
        ]


async def get_family_summary(container: AppContainer, principal: Principal, family_id: str) -> dict[str, Any]:
    fam, released = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    async with container.db.session() as session:
        repo = _ledger_repo(container, session)
        row = await repo.get_family(scope)
        view = await repo.get_ledger_view(scope) if row.current_version > 0 else {}
        n_inds = len(view.get("individuals", []))
        return {
            "id": row.id,
            "label": "De-identified Cohort Family" if principal.role == "RESEARCHER" else row.label,
            "current_version": row.current_version,
            "is_synthetic": row.is_synthetic,
            "released_view": released,
            "legal_hold": row.legal_hold,
            "completeness": {
                "individual_count": "<5" if (principal.role == "RESEARCHER" and 0 < n_inds < 5) else n_inds,
                "has_variants": bool(view.get("variant_records")),
                "has_evidence": bool(view.get("evidence_items")),
            },
        }


async def get_role_filtered_ledger(
    container: AppContainer,
    principal: Principal,
    family_id: str,
    *,
    version: int | None = None,
) -> dict[str, Any]:
    fam, released = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    if principal.role == "PATIENT_MEDIATED" and not released:
        raise PolicyError("Care team has not released this family record yet")

    async with container.db.session() as session:
        view = await _ledger_repo(container, session).get_ledger_view(scope, version=version)

    if principal.role == "RESEARCHER":
        counts: dict[str, int] = {}
        for vr in view.get("variant_records", []):
            g = str(vr.get("gene_symbol", "UNKNOWN")).upper()
            counts[g] = counts.get(g, 0) + 1
        return {
            "family_id": family_id,
            "version": view.get("version", fam.current_version),
            "deidentified": True,
            "pooled_gene_counts": pool_and_suppress(counts).model_dump(mode="json"),
        }

    if principal.role == "PATIENT_MEDIATED":
        return {
            "family_id": family_id,
            "version": view.get("version", fam.current_version),
            "released_view": True,
            "individuals": [
                {
                    "label": str(i.get("pedigree_id") or i.get("id", "")),
                    "affected_status": str(i.get("affected_status", "UNKNOWN")),
                }
                for i in view.get("individuals", [])
            ],
            "genomic_edges": list(view.get("genomic_edges", [])),
        }

    return view


async def get_family_versions(container: AppContainer, principal: Principal, family_id: str) -> list[dict[str, Any]]:
    fam, _ = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    async with container.db.session() as session:
        rows = await _ledger_repo(container, session).list_versions(scope)
        return [
            {
                "version": r.version,
                "parent_version": r.parent_version,
                "content_hash": r.content_hash,
                "ingestion_id": r.ingestion_id,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]


async def get_family_pedigree(
    container: AppContainer,
    principal: Principal,
    family_id: str,
    *,
    version: int | None = None,
    focus: str | None = None,
) -> dict[str, Any]:
    if principal.role == "RESEARCHER":
        raise PolicyError("Researcher role cannot inspect individual-level pedigrees")
    fam, released = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    if principal.role == "PATIENT_MEDIATED" and not released:
        raise PolicyError("Care team has not released this pedigree view yet")

    async with container.db.session() as session:
        view = await _ledger_repo(container, session).get_ledger_view(scope, version=version)

    focus_ids = {focus} if focus else None
    spec = layout_pedigree(view, simplified=(principal.role == "PATIENT_MEDIATED"), focus_ids=focus_ids)
    return spec.model_dump(mode="json", by_alias=True)


async def get_family_insights(
    container: AppContainer,
    principal: Principal,
    family_id: str,
    *,
    insight_type: str | None = None,
    status: str | None = None,
) -> list[dict[str, Any]]:
    fam, _ = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    if principal.role in ("RESEARCHER", "PATIENT_MEDIATED"):
        return []
    async with container.db.session() as session:
        intel = IntelligenceRepository(session, container.clock, container.ids)
        rows = await intel.list_insights(scope, status=status, insight_type=insight_type)
        if not rows:
            view = await _ledger_repo(container, session).get_ledger_view(scope)
            pg = build_property_graph(view, knowledge=container.knowledge)
            detected = run_all_detectors(pg, knowledge=container.knowledge)
            return [
                {
                    "type": d.type,
                    "title": d.title,
                    "strength": d.strength,
                    "status": d.status,
                    "entities": list(d.entities),
                    "evidence_ids": list(d.evidence_ids),
                    "caveats": list(d.caveats),
                }
                for d in detected
                if (insight_type is None or d.type == insight_type) and (status is None or d.status == status)
            ]
        return [
            {
                "id": r.id,
                "type": r.type,
                "strength": r.strength,
                "status": r.status,
                "ledger_version": r.ledger_version,
                "detector_version": r.detector_version,
            }
            for r in rows
        ]


async def get_family_subgraph(
    container: AppContainer,
    principal: Principal,
    family_id: str,
    *,
    center: str | None = None,
    radius: int = 2,
) -> dict[str, Any]:
    if principal.role in ("RESEARCHER", "PATIENT_MEDIATED"):
        raise PolicyError("Role not permitted to inspect individual property graph")
    fam, _ = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    async with container.db.session() as session:
        view = await _ledger_repo(container, session).get_ledger_view(scope)
    pg = build_property_graph(view, knowledge=container.knowledge)
    sub = query_subgraph(pg, center=center, radius=radius)
    return sub.model_dump(mode="json")


async def explain_graph_path(
    container: AppContainer,
    principal: Principal,
    family_id: str,
    *,
    src: str,
    dst: str,
) -> list[dict[str, str]]:
    if principal.role in ("RESEARCHER", "PATIENT_MEDIATED"):
        raise PolicyError("Role not permitted to query evidence graph paths")
    fam, _ = await _load_family_and_release(container, principal, family_id)
    scope = authorize(
        principal,
        family_id=family_id,
        required_level=AccessLevel.READ,
        is_synthetic_family=fam.is_synthetic,
    )
    async with container.db.session() as session:
        view = await _ledger_repo(container, session).get_ledger_view(scope)
    pg = build_property_graph(view, knowledge=container.knowledge)
    return shortest_evidence_path(pg, src=src, dst=dst)
