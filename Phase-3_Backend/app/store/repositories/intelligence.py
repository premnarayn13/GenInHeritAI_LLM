"""Graph nodes, graph edges, and insights repository with AccessScope."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.errors import ScopeError
from app.core.ids import IdProvider
from app.core.security import AccessScope
from app.store.models import GraphEdgeRow, GraphNodeRow, InsightRow


def _scope_fam(scope: AccessScope) -> str:
    if not scope.family_id:
        raise ScopeError("Family scope required")
    return scope.family_id


class IntelligenceRepository:
    """Family-scoped storage for property graphs and versioned insights."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def save_graph(
        self,
        scope: AccessScope,
        *,
        ledger_version: int,
        nodes: list[dict[str, Any]],
        edges: list[dict[str, Any]],
    ) -> None:
        fam_id = _scope_fam(scope)
        await self._session.execute(
            delete(GraphEdgeRow).where(
                GraphEdgeRow.family_id == fam_id,
                GraphEdgeRow.ledger_version == ledger_version,
            )
        )
        await self._session.execute(
            delete(GraphNodeRow).where(
                GraphNodeRow.family_id == fam_id,
                GraphNodeRow.ledger_version == ledger_version,
            )
        )
        now = self._clock.now()
        for n in nodes:
            self._session.add(
                GraphNodeRow(
                    id=self._ids.new("event"),
                    family_id=fam_id,
                    ledger_version=ledger_version,
                    node_id=str(n["node_id"]),
                    node_type=str(n["node_type"]),
                    attrs_json=json.dumps(n.get("attrs", {}), sort_keys=True),
                    created_at=now,
                )
            )
        for e in edges:
            self._session.add(
                GraphEdgeRow(
                    id=self._ids.new("edge"),
                    family_id=fam_id,
                    ledger_version=ledger_version,
                    src=str(e["src"]),
                    dst=str(e["dst"]),
                    edge_type=str(e["edge_type"]),
                    attrs_json=json.dumps(e.get("attrs", {}), sort_keys=True),
                    evidence_ref=e.get("evidence_ref"),
                    created_at=now,
                )
            )
        await self._session.flush()

    async def load_graph(
        self,
        scope: AccessScope,
        *,
        ledger_version: int,
    ) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
        fam_id = _scope_fam(scope)
        n_res = await self._session.execute(
            select(GraphNodeRow).where(
                GraphNodeRow.family_id == fam_id,
                GraphNodeRow.ledger_version == ledger_version,
            )
        )
        e_res = await self._session.execute(
            select(GraphEdgeRow).where(
                GraphEdgeRow.family_id == fam_id,
                GraphEdgeRow.ledger_version == ledger_version,
            )
        )
        nodes = [
            {"node_id": r.node_id, "node_type": r.node_type, "attrs": json.loads(r.attrs_json)}
            for r in n_res.scalars().all()
        ]
        edges = [
            {
                "src": r.src,
                "dst": r.dst,
                "edge_type": r.edge_type,
                "attrs": json.loads(r.attrs_json),
                "evidence_ref": r.evidence_ref,
            }
            for r in e_res.scalars().all()
        ]
        return nodes, edges

    async def save_insights(
        self,
        scope: AccessScope,
        *,
        ledger_version: int,
        insights: list[dict[str, Any]],
    ) -> list[InsightRow]:
        fam_id = _scope_fam(scope)
        await self._session.execute(
            update(InsightRow)
            .where(InsightRow.family_id == fam_id, InsightRow.ledger_version < ledger_version)
            .values(status="stale")
        )
        await self._session.execute(
            delete(InsightRow).where(InsightRow.family_id == fam_id, InsightRow.ledger_version == ledger_version)
        )
        now = self._clock.now()
        created: list[InsightRow] = []
        for ins in insights:
            row = InsightRow(
                id=str(ins.get("id") or self._ids.new("insight")),
                family_id=fam_id,
                ledger_version=ledger_version,
                type=str(ins["type"]),
                strength=float(ins["strength"]),
                entities_json=json.dumps(ins.get("entities", []), sort_keys=True),
                evidence_json=json.dumps(ins.get("evidence", []), sort_keys=True),
                caveats_json=json.dumps(ins.get("caveats", []), sort_keys=True),
                status=str(ins.get("status", "active")),
                detector_version=str(ins.get("detector_version", "1.0")),
                created_at=now,
            )
            self._session.add(row)
            created.append(row)
        await self._session.flush()
        return created

    async def list_insights(
        self,
        scope: AccessScope,
        *,
        status: str | None = None,
        insight_type: str | None = None,
    ) -> list[InsightRow]:
        fam_id = _scope_fam(scope)
        stmt = select(InsightRow).where(InsightRow.family_id == fam_id)
        if status is not None:
            stmt = stmt.where(InsightRow.status == status)
        if insight_type is not None:
            stmt = stmt.where(InsightRow.type == insight_type)
        res = await self._session.execute(stmt.order_by(InsightRow.ledger_version.desc(), InsightRow.type))
        return list(res.scalars().all())
