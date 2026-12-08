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


def detect_p03_male_to_male(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    carriers = _carrier_set(graph)
    hits: list[str] = []
    for p, c, sub in _parent_edges(graph):
        if (
            sub == "NUCLEAR_FATHER"
            and p in inds
            and c in inds
            and inds[c].get("sex") == "MALE"
            and (inds[p].get("affected_status") == "AFFECTED" or p in carriers)
            and (inds[c].get("affected_status") == "AFFECTED" or c in carriers)
        ):
            hits.append(f"{p}->{c}")
    if not hits:
        return []
    return [
        DetectedInsight(
            type="P03",
            title="Male-to-male transmission observed",
            strength=float(len(hits)),
            evidence_ids=tuple(hits),
            caveats=("Excludes X-linked hypotheses unless non-paternity exists",),
            details={"excludes": ["XLR", "XLD"], "pairs": hits},
        )
    ]


def detect_p04_sex_bias(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    aff_m = sum(1 for a in inds.values() if a.get("affected_status") == "AFFECTED" and a.get("sex") == "MALE")
    aff_f = sum(1 for a in inds.values() if a.get("affected_status") == "AFFECTED" and a.get("sex") == "FEMALE")
    n = aff_m + aff_f
    if n < 4:
        return [
            DetectedInsight(
                type="P04",
                title="Sex bias",
                strength=0.0,
                status="insufficient_data",
                details={"affected_males": aff_m, "affected_females": aff_f},
            )
        ]
    pval = float(binomtest(aff_m, n=n, p=0.5).pvalue)
    return [
        DetectedInsight(
            type="P04",
            title=f"Sex distribution across affected individuals (M={aff_m}, F={aff_f}, p={pval:.4f})",
            strength=round(1.0 - pval, 4),
            details={"affected_males": aff_m, "affected_females": aff_f, "p_value": pval},
        )
    ]


def detect_p05_consanguinity_loop(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    parents_of: dict[str, list[str]] = {}
    for p, c, _ in _parent_edges(graph):
        parents_of.setdefault(c, []).append(p)

    def _ancestors(node: str) -> set[str]:
        anc: set[str] = set()
        q = deque(parents_of.get(node, []))
        while q:
            cur = q.popleft()
            if cur not in anc:
                anc.add(cur)
                q.extend(parents_of.get(cur, []))
        return anc

    loops: list[dict[str, JsonValue]] = []
    loop_ancestors: list[str] = []
    for e in graph.edges:
        if e.edge_type == "PARTNER_OF":
            shared = sorted(_ancestors(e.src) & _ancestors(e.dst))
            if shared:
                shared_json: list[JsonValue] = list(shared)
                loops.append({"partner_a": e.src, "partner_b": e.dst, "shared_ancestors": shared_json})
                loop_ancestors.extend(shared)
    if not loops:
        return []
    loops_json: list[JsonValue] = list(loops)
    return [
        DetectedInsight(
            type="P05",
            title=f"Consanguinity loop detected across {len(loops)} couple(s)",
            strength=float(len(loops)),
            evidence_ids=tuple(loop_ancestors),
            details={"loops": loops_json},
        )
    ]


def detect_p06_maternal_line_only(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    carriers = _carrier_set(graph)
    affected = {iid for iid, a in inds.items() if a.get("affected_status") == "AFFECTED"} | carriers
    if len(affected) < 3:
        return [
            DetectedInsight(
                type="P06",
                title="Maternal-line only",
                strength=0.0,
                status="insufficient_data",
                details={"affected_count": len(affected)},
            )
        ]
    father_transmissions = any(
        sub == "NUCLEAR_FATHER" and p in affected and c in affected for p, c, sub in _parent_edges(graph)
    )
    mother_transmissions = sum(
        1 for p, c, sub in _parent_edges(graph) if sub == "NUCLEAR_MOTHER" and p in affected and c in affected
    )
    if mother_transmissions >= 2 and not father_transmissions:
        return [
            DetectedInsight(
                type="P06",
                title="Maternal-line only transmission pattern",
                strength=float(mother_transmissions),
                details={"maternal_transmissions": mother_transmissions},
            )
        ]
    return []


