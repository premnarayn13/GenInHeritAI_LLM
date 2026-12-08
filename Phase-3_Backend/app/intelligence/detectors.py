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


def _to_float(val: JsonValue) -> float | None:
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return float(val)
    return None


def detect_p07_anticipation(
    graph: PropertyGraph, knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    onsets: dict[str, float] = {}
    for e in graph.edges:
        if e.edge_type == "HAS_PHENOTYPE":
            age = _to_float(e.attrs.get("onset_age"))
            if age is not None:
                onsets[e.src] = age

    pairs: list[tuple[str, str, float]] = []
    for p, c, _ in _parent_edges(graph):
        if p in onsets and c in onsets and onsets[c] < onsets[p]:
            pairs.append((p, c, round(onsets[p] - onsets[c], 2)))

    if len(pairs) < 3:
        return [
            DetectedInsight(
                type="P07",
                title="Anticipation signal",
                strength=0.0,
                status="insufficient_data",
                details={"earlier_onset_pairs": len(pairs)},
            )
        ]
    repeat_flag = False
    if knowledge is not None:
        for n in graph.nodes:
            if n.node_type == "Variant":
                gm = knowledge.gene_moi(str(n.attrs.get("gene", "")))
                if gm and gm.is_repeat_gene:
                    repeat_flag = True
    mean_shift = sum(d for _, _, d in pairs) / len(pairs)
    pairs_json: list[JsonValue] = [{"parent": p, "child": c, "delta_years": d} for p, c, d in pairs]
    return [
        DetectedInsight(
            type="P07",
            title=f"Earlier onset across {len(pairs)} parent-child pairs (mean -{mean_shift:.1f} yrs)",
            strength=round(mean_shift, 2),
            caveats=("Screen for ascertainment bias; label ANTICIPATION_SUSPECTED only for known repeat genes",),
            details={"pairs": pairs_json, "repeat_gene": repeat_flag, "mean_shift_years": round(mean_shift, 2)},
        )
    ]


def detect_p08_branch_clustering(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    affected = {iid for iid, a in inds.items() if a.get("affected_status") == "AFFECTED"}
    if len(affected) < 3:
        return [DetectedInsight(type="P08", title="Branch clustering", strength=0.0, status="insufficient_data")]

    children_of: dict[str, list[str]] = {}
    has_parent: set[str] = set()
    for p, c, _ in _parent_edges(graph):
        children_of.setdefault(p, []).append(c)
        has_parent.add(c)
    founders = sorted(set(inds) - has_parent)
    best_founder = ""
    best_prop = 0.0
    for f in founders:
        desc: set[str] = set()
        q = deque([f])
        while q:
            cur = q.popleft()
            if cur not in desc:
                desc.add(cur)
                q.extend(children_of.get(cur, []))
        prop = len(desc & affected) / len(affected)
        if prop > best_prop:
            best_prop = prop
            best_founder = f
    if best_prop >= 0.75:
        return [
            DetectedInsight(
                type="P08",
                title=f"Phenotype clustered under founder branch {best_founder}",
                strength=round(best_prop, 4),
                entities=(best_founder,),
                details={"branch_founder": best_founder, "proportion": round(best_prop, 4)},
            )
        ]
    return []


def detect_p09_cosegregation(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    carriers = _carrier_set(graph)
    absent = _absent_set(graph)
    concordant = sum(
        1
        for iid, attrs in inds.items()
        if (iid in carriers and attrs.get("affected_status") == "AFFECTED")
        or (iid in absent and attrs.get("affected_status") == "UNAFFECTED")
    )
    if concordant < 3:
        return [
            DetectedInsight(
                type="P09",
                title="Co-segregation",
                strength=0.0,
                status="insufficient_data",
                details={"concordant": concordant},
            )
        ]
    # Approximate LOD under complete linkage vs unlinked theta=0.5 (each meiosis adds log10(2) ~ 0.301)
    lod = round(max(0, concordant - 1) * 0.301, 4)
    return [
        DetectedInsight(
            type="P09",
            title=f"Variant-phenotype co-segregation ({concordant} concordant relatives, approx LOD={lod})",
            strength=lod,
            details={"concordant_count": concordant, "lod": lod},
        )
    ]


def detect_p10_shared_variants(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    carriers_by_var: dict[str, list[str]] = {}
    for e in graph.edges:
        if e.edge_type == "CARRIES" and e.attrs.get("state") == "VERIFIED_PRESENT":
            carriers_by_var.setdefault(e.dst, []).append(e.src)
    shared = {v: sorted(set(ps)) for v, ps in carriers_by_var.items() if len(set(ps)) >= 2}
    if not shared:
        return []
    return [
        DetectedInsight(
            type="P10",
            title=f"Shared normalised variant in {sum(len(v) for v in shared.values())} relatives",
            strength=float(sum(len(v) for v in shared.values())),
            evidence_ids=tuple(sorted(shared)),
            details={"shared_variants": shared},
        )
    ]


def detect_p11_discordance(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    carriers = _carrier_set(graph)
    absent = _absent_set(graph)
    discordant: list[str] = []
    for iid, attrs in inds.items():
        if iid in carriers and attrs.get("affected_status") == "UNAFFECTED":
            discordant.append(f"{iid}:unaffected_carrier")
        elif iid in absent and attrs.get("affected_status") == "AFFECTED":
            discordant.append(f"{iid}:affected_noncarrier_phenocopy_candidate")
    if not discordant:
        return []
    return [
        DetectedInsight(
            type="P11",
            title=f"Genotype-phenotype discordance in {len(discordant)} relative(s)",
            strength=float(len(discordant)),
            caveats=("Consider reduced penetrance, age-dependent expression, or phenocopy",),
            details={"discordant": discordant},
        )
    ]


def detect_p12_testing_gap(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    tested_known = _carrier_set(graph) | _absent_set(graph)
    untested = sorted(iid for iid in inds if iid not in tested_known)
    if not untested:
        return []
    return [
        DetectedInsight(
            type="P12",
            title=f"{len(untested)} untested (STRICT_UNKNOWN) relative(s) present",
            strength=float(len(untested)),
            entities=tuple(untested),
            details={"untested_individuals": untested},
        )
    ]


def detect_p13_conflict_propagation(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    contradictions = [(e.src, e.dst) for e in graph.edges if e.edge_type == "CONTRADICTS"]
    if not contradictions:
        return []
    # BFS reachability from conflicting records
    adj: dict[str, list[str]] = {}
    for e in graph.edges:
        adj.setdefault(e.dst, []).append(e.src)
        adj.setdefault(e.src, []).append(e.dst)
    seeds = {x for pair in contradictions for x in pair}
    visited = set(seeds)
    q = deque(seeds)
    while q:
        cur = q.popleft()
        for nxt in adj.get(cur, []):
            if nxt not in visited:
                visited.add(nxt)
                q.append(nxt)
    return [
        DetectedInsight(
            type="P13",
            title=f"Tier-1 conflict affects {len(visited)} connected graph node(s)",
            strength=float(len(contradictions)),
            evidence_ids=tuple(sorted(seeds)),
            details={"affected_nodes": sorted(visited)},
        )
    ]


def detect_p14_fragile_inference(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    fragile = [n.node_id for n in graph.nodes if n.node_type == "Individual" and n.attrs.get("is_ghost", False)] + [
        e.src for e in graph.edges if e.edge_type == "CARRIES" and e.attrs.get("state") == "STRICT_UNKNOWN"
    ]
    fragile_sorted = sorted(set(fragile))
    if not fragile_sorted:
        return []
    return [
        DetectedInsight(
            type="P14",
            title=f"Inference spans {len(fragile_sorted)} STRICT_UNKNOWN or ghost node(s)",
            strength=float(len(fragile_sorted)),
            entities=tuple(fragile_sorted),
            details={"fragile_nodes": fragile_sorted},
        )
    ]


def detect_p15_cohort_shift(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    inds = _individuals(graph)
    parents = {p for p, _, _ in _parent_edges(graph)}
    children = {c for _, c, _ in _parent_edges(graph)}
    older = []
    younger = []
    for e in graph.edges:
        if e.edge_type == "HAS_PHENOTYPE" and e.src in inds:
            age = _to_float(e.attrs.get("onset_age"))
            if age is None:
                continue
            if e.src in parents and e.src not in children:
                older.append(age)
            elif e.src in children:
                younger.append(age)
    if len(older) < 3 or len(younger) < 3:
        return [
            DetectedInsight(
                type="P15",
                title="Cohort onset shift",
                strength=0.0,
                status="insufficient_data",
                details={"older_n": len(older), "younger_n": len(younger)},
            )
        ]
    res = mannwhitneyu(older, younger, alternative="two-sided")
    return [
        DetectedInsight(
            type="P15",
            title=f"Inter-generational onset shift (U={float(res.statistic):.1f}, p={float(res.pvalue):.4f})",
            strength=round(1.0 - float(res.pvalue), 4),
            details={"statistic": float(res.statistic), "p_value": float(res.pvalue)},
        )
    ]


def detect_p16_mendelian_inconsistency(
    graph: PropertyGraph, _knowledge: KnowledgeLookup | None, _params: dict[str, Any]
) -> list[DetectedInsight]:
    absent = _absent_set(graph)
    carriers = _carrier_set(graph)
    mothers: dict[str, str] = {}
    fathers: dict[str, str] = {}
    for p, c, sub in _parent_edges(graph):
        if sub == "NUCLEAR_MOTHER":
            mothers[c] = p
        elif sub == "NUCLEAR_FATHER":
            fathers[c] = p
    inconsistent: list[str] = []
    for child_id in carriers:
        m, f = mothers.get(child_id), fathers.get(child_id)
        if m in absent and f in absent:
            inconsistent.append(child_id)
    if not inconsistent:
        return []
    return [
        DetectedInsight(
            type="P16",
            title=f"Mendelian genotype discrepancy for {len(inconsistent)} child(ren) with verified-absent parents",
            strength=float(len(inconsistent)),
            entities=tuple(sorted(inconsistent)),
            caveats=(
                "Verify parentage, screen parental mosaicism, and apply de novo gates G1-G5 before calling de novo",
            ),
            details={"individuals": inconsistent},
        )
    ]


ALL_DETECTORS = (
    detect_p01_vertical_transmission,
    detect_p02_skipped_generation,
    detect_p03_male_to_male,
    detect_p04_sex_bias,
    detect_p05_consanguinity_loop,
    detect_p06_maternal_line_only,
    detect_p07_anticipation,
    detect_p08_branch_clustering,
    detect_p09_cosegregation,
    detect_p10_shared_variants,
    detect_p11_discordance,
    detect_p12_testing_gap,
    detect_p13_conflict_propagation,
    detect_p14_fragile_inference,
    detect_p15_cohort_shift,
    detect_p16_mendelian_inconsistency,
)


def run_all_detectors(
    graph: PropertyGraph,
    knowledge: KnowledgeLookup | None = None,
    params: dict[str, Any] | None = None,
) -> list[DetectedInsight]:
    """Execute all 16 deterministic pattern detectors P01-P16."""
    p = params or {}
    out: list[DetectedInsight] = []
    for detector in ALL_DETECTORS:
        out.extend(detector(graph, knowledge, p))
    return out


def extract_planner_flags(insights: list[DetectedInsight], ledger: dict[str, Any]) -> dict[str, bool]:
    """Derive deterministic planner conditional flags from active insights and ledger records (Part 7.4, 8.4)."""
    active = {i.type for i in insights if i.status == "active"}
    vars_list: list[dict[str, Any]] = ledger.get("variant_records", [])
    inds_list: list[dict[str, Any]] = ledger.get("individuals", [])
    by_gene_counts = Counter(
        str(v.get("gene_symbol", "")) for v in vars_list if v.get("epistemic_state") == "VERIFIED_PRESENT"
    )
    chroms = {str(v.get("chromosome", "")).upper().removeprefix("CHR") for v in vars_list}
    return {
        "has_consanguinity": "P05" in active,
        "has_male_to_male": "P03" in active,
        "has_conflicts": "P13" in active or any(v.get("epistemic_state") == "CONFLICTING" for v in vars_list),
        "has_untested": "P12" in active or any(v.get("epistemic_state") == "STRICT_UNKNOWN" for v in vars_list),
        "has_ghost_nodes": any(bool(i.get("is_ghost", False)) for i in inds_list),
        "x_non_par": "X" in chroms,
        "mitochondrial": "MT" in chroms or "M" in chroms,
        "het_proband_parents_absent": "P16" in active,
        "two_het_recessive": any(c >= 2 for c in by_gene_counts.values()),
    }
