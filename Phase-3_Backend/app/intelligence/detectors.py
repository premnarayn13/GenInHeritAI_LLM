"""16 Deterministic relationship pattern detectors P01-P16 (Part 7.3-7.4).

Every detector is a pure function: `(graph, knowledge, params) -> list[DetectedInsight]`.
Never invents patterns from insufficient data; emits `insufficient_data` or empty hits cleanly.
"""

from __future__ import annotations

from collections import Counter, deque
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, JsonValue
from scipy.stats import binomtest, mannwhitneyu

from app.intelligence.graph import KnowledgeLookup, PropertyGraph

DETECTOR_VERSION = "1.0"


class DetectedInsight(BaseModel):
    model_config = ConfigDict(frozen=True)

    type: str  # P01..P16
    title: str
    strength: float
    status: str = "active"  # active | insufficient_data
    entities: tuple[str, ...] = ()
    evidence_ids: tuple[str, ...] = ()
    caveats: tuple[str, ...] = ()
    details: dict[str, JsonValue] = Field(default_factory=dict)
    detector_version: str = DETECTOR_VERSION


def _individuals(graph: PropertyGraph) -> dict[str, dict[str, Any]]:
    return {
        n.node_id: dict(n.attrs)
        for n in graph.nodes
        if n.node_type == "Individual" and not n.attrs.get("is_ghost", False)
    }


def _parent_edges(graph: PropertyGraph) -> list[tuple[str, str, str]]:
    return [
        (e.src, e.dst, str(e.attrs.get("subtype", "")))
        for e in graph.edges
        if e.edge_type == "PARENT_OF" and not e.attrs.get("non_genomic", False)
    ]


def _carrier_set(graph: PropertyGraph) -> set[str]:
    return {e.src for e in graph.edges if e.edge_type == "CARRIES" and e.attrs.get("state") == "VERIFIED_PRESENT"}


def _absent_set(graph: PropertyGraph) -> set[str]:
    return {e.src for e in graph.edges if e.edge_type == "CARRIES" and e.attrs.get("state") == "VERIFIED_ABSENT"}


def detect_p01_vertical_transmission(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    carriers = _carrier_set(graph)
    affected = {iid for iid, a in inds.items() if a.get("affected_status") == "AFFECTED"} | carriers
    hits: list[tuple[str, str]] = []
    for p, c, _ in _parent_edges(graph):
        if p in affected and c in affected:
            hits.append((p, c))
    if not hits:
        return [
            DetectedInsight(
                type="P01",
                title="Vertical transmission",
                strength=0.0,
                status="insufficient_data",
                details={"transmissions": 0},
            )
        ]
    return [
        DetectedInsight(
            type="P01",
            title=f"Vertical transmission across {len(hits)} parent-child edge(s)",
            strength=float(len(hits)),
            entities=tuple(sorted({x for pair in hits for x in pair})),
            evidence_ids=tuple(f"{p}->{c}" for p, c in hits),
            details={"transmissions": len(hits)},
        )
    ]


def detect_p02_skipped_generation(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    carriers = _carrier_set(graph)
    children_of: dict[str, list[str]] = {}
    parents_of: dict[str, list[str]] = {}
    for p, c, _ in _parent_edges(graph):
        children_of.setdefault(p, []).append(c)
        parents_of.setdefault(c, []).append(p)

    # Person is skipped obligate bridge if unaffected and connects an ancestor carrier and descendant carrier
    affected = {iid for iid, a in inds.items() if a.get("affected_status") == "AFFECTED"}
    obligate_signals = affected | carriers
    skipped: list[str] = []
    for iid, attrs in inds.items():
        if attrs.get("affected_status") == "UNAFFECTED":
            has_parent_sig = any(p in obligate_signals for p in parents_of.get(iid, []))
            has_child_sig = any(c in obligate_signals for c in children_of.get(iid, []))
            if has_parent_sig and has_child_sig:
                skipped.append(iid)

    if not skipped:
        return []
    return [
        DetectedInsight(
            type="P02",
            title=f"Skipped generation candidate(s): {', '.join(skipped)}",
            strength=float(len(skipped)),
            entities=tuple(sorted(skipped)),
            evidence_ids=tuple(sorted(skipped)),
            caveats=("Reduced or age-dependent penetrance may explain unaffected obligate intermediate",),
            details={"skipped_individuals": skipped},
        )
    ]


