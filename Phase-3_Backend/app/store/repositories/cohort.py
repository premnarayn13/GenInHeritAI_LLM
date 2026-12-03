"""Cohort repository: cross-family aggregates with mandatory k >= 5 suppression (Part 5.3, 11.6)."""

from __future__ import annotations

import json
from collections import Counter
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.errors import PolicyError, ScopeError
from app.core.ids import IdProvider
from app.core.security import AccessScope
from app.store.models import CohortRow, VariantRecordRow


def apply_small_cell_suppression(counts: dict[str, int], *, min_k: int = 5) -> dict[str, Any]:
    """Suppress bins with count < min_k and apply complementary suppression if only one bin is suppressed."""
    total = sum(counts.values())
    suppressed_keys = [k for k, v in counts.items() if 0 < v < min_k]

    # Complementary suppression: if exactly 1 non-zero cell is suppressed and total >= min_k,
    # a caller could subtract all remaining cells from total to recover it. Suppress the smallest
    # remaining non-zero cell too so subtraction cannot recover the suppressed cell.
    if len(suppressed_keys) == 1:
        candidates = sorted(
            ((v, k) for k, v in counts.items() if k != suppressed_keys[0] and v > 0),
        )
        if candidates:
            suppressed_keys.append(candidates[0][1])

    suppressed_set = set(suppressed_keys)
    bins: list[dict[str, Any]] = []
    for k in sorted(counts):
        if k in suppressed_set:
            bins.append({"key": k, "value": f"<{min_k}", "suppressed": True})
        else:
            bins.append({"key": k, "value": counts[k], "suppressed": False})

    safe_total: int | str = f"<{min_k}" if 0 < total < min_k else total
    return {"bins": bins, "total": safe_total, "k_threshold": min_k}


class CohortRepository:
    """Returns k >= 5 suppressed aggregates across consented cohort families; never returns individual rows."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def create_cohort(
        self,
        scope: AccessScope,
        *,
        name: str,
        family_ids: list[str],
        description: str = "",
    ) -> CohortRow:
        if scope.role not in {"CLINICIAN", "RESEARCHER", "ADMIN"}:
            raise PolicyError("Role not permitted to create cohorts")
        row = CohortRow(
            id=self._ids.new("cohort"),
            name=name,
            description=description,
            family_ids_json=json.dumps(sorted(set(family_ids))),
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def aggregate_variants_by_gene(
        self,
        scope: AccessScope,
        *,
        cohort_id: str | None = None,
    ) -> dict[str, Any]:
        target_cohort = cohort_id or scope.cohort_id
        if not target_cohort:
            raise ScopeError("Cohort scope required")
        res = await self._session.execute(select(CohortRow).where(CohortRow.id == target_cohort))
        cohort = res.scalar_one_or_none()
        if cohort is None:
            raise ScopeError("Cohort not found")

        fam_ids: list[str] = json.loads(cohort.family_ids_json)
        if not fam_ids:
            return apply_small_cell_suppression({})

        v_res = await self._session.execute(
            select(VariantRecordRow.gene_symbol, VariantRecordRow.epistemic_state).where(
                VariantRecordRow.family_id.in_(fam_ids),
                VariantRecordRow.retired_version.is_(None),
                VariantRecordRow.epistemic_state == "VERIFIED_PRESENT",
            )
        )
        counts = Counter(str(gene) for gene, _ in v_res.all())
        return apply_small_cell_suppression(dict(counts), min_k=5)
