"""Deterministic NSGC pedigree layout (4-sweep barycenter, no native deps, Part 11.4)."""

from __future__ import annotations

from collections import deque
from typing import Any, Literal

from app.viz.specs import (
    AccessibleDataTable,
    PedigreeBounds,
    PedigreeCouple,
    PedigreeEdge,
    PedigreeLegendItem,
    PedigreeNode,
    PedigreeSibship,
    PedigreeSpec,
    PedigreeTwin,
    TableColumn,
    UiToken,
    VisualProvenance,
)

COL_WIDTH = 120
ROW_HEIGHT = 140
PADDING = 60

_BIOLOGICAL_PARENT_EDGE_TYPES = frozenset({"NUCLEAR_MOTHER", "NUCLEAR_FATHER"})
_SEX_NORM: dict[str, Literal["MALE", "FEMALE", "UNKNOWN", "INTERSEX"]] = {
    "MALE": "MALE",
    "FEMALE": "FEMALE",
    "INTERSEX": "INTERSEX",
}


def _symbol_for_sex(sex: str) -> str:
    return {"MALE": "square", "FEMALE": "circle", "INTERSEX": "diamond"}.get(sex, "diamond")


def _compute_generations(
    ind_ids: list[str],
    edges: list[tuple[str, str]],
) -> dict[str, int]:
    """Longest path from roots -> generation >= 1 (founders = 1, Part 11.4)."""
    parents: dict[str, list[str]] = {i: [] for i in ind_ids}
    children: dict[str, list[str]] = {i: [] for i in ind_ids}
    indeg: dict[str, int] = dict.fromkeys(ind_ids, 0)
    for p, c in edges:
        if p in parents and c in children and p != c:
            parents[c].append(p)
            children[p].append(c)
            indeg[c] += 1

    gen: dict[str, int] = dict.fromkeys(ind_ids, 1)
    q = deque(sorted(i for i in ind_ids if indeg[i] == 0))
    while q:
        u = q.popleft()
        for v in sorted(children[u]):
            if gen[v] <= gen[u]:
                gen[v] = gen[u] + 1
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)

    # Pull founder spouses down to their partner's generation if they only link downward through children
    spouse_of: dict[str, set[str]] = {i: set() for i in ind_ids}
    for c in ind_ids:
        ps = sorted(set(parents[c]))
        for idx, p1 in enumerate(ps):
            for p2 in ps[idx + 1 :]:
                spouse_of[p1].add(p2)
                spouse_of[p2].add(p1)

    changed = True
    for _ in range(len(ind_ids)):
        if not changed:
            break
        changed = False
        for u in ind_ids:
            if parents[u]:
                continue
            max_spouse = max((gen[s] for s in spouse_of[u]), default=1)
            min_child = min((gen[v] for v in children[u]), default=max_spouse + 1)
            target = min(max_spouse, min_child - 1)
            if target > gen[u]:
                gen[u] = target
                changed = True

    return gen


def _ancestors(node: str, parents: dict[str, list[str]]) -> set[str]:
    anc: set[str] = set()
    q = deque(parents.get(node, []))
    while q:
        cur = q.popleft()
        if cur not in anc:
            anc.add(cur)
            q.extend(parents.get(cur, []))
    return anc


def _order_generation_blocks(
    gen_members: list[str],
    spouse_pairs_in_gen: list[tuple[str, str]],
    sort_key_fn: Any,
    barycenter_fn: Any,
) -> list[str]:
    """Order members preserving contiguous couples (`partner_a` directly left of `partner_b`)."""
    # Build disjoint couple blocks: greedily pair each member once (sorted deterministically)
    used: set[str] = set()
    blocks: list[list[str]] = []
    for a, b in sorted(spouse_pairs_in_gen):
        if a in used or b in used:
            continue
        used.add(a)
        used.add(b)
        pair_sorted = sorted([a, b], key=sort_key_fn)
        blocks.append(pair_sorted)
    # Any remaining partner involved in multi-partner link stays adjacent to best existing block if single
    for u in sorted(gen_members, key=sort_key_fn):
        if u not in used:
            used.add(u)
            blocks.append([u])

    def _block_key(blk: list[str]) -> tuple[float, Any]:
        scores = [barycenter_fn(m) for m in blk]
        valid = [s for s in scores if s is not None]
        bary = sum(valid) / len(valid) if valid else 1e9
        min_key = min(sort_key_fn(m) for m in blk)
        return (bary, min_key)

    ordered_blocks = sorted(blocks, key=_block_key)
    return [m for blk in ordered_blocks for m in blk]


def layout_pedigree(
    ledger: dict[str, Any],
    *,
    simplified: bool = False,
    focus_ids: set[str] | None = None,
    visual_id: str = "pedigree-main",
    title: str = "Family Pedigree",
    provenance_functions: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
    role_visibility: list[str] | None = None,
) -> PedigreeSpec:
    """Compute a deterministic, crossing-reduced, non-overlapping NSGC PedigreeSpec."""
    raw_inds: list[dict[str, Any]] = list(ledger.get("individuals", []))
    # Canonical input ordering guarantees invariance under input permutation
    ind_map: dict[str, dict[str, Any]] = {}
    for ind in sorted(raw_inds, key=lambda x: str(x["id"])):
        iid = str(ind["id"])
        if focus_ids is None or iid in focus_ids:
            ind_map[iid] = ind

    ind_ids = sorted(ind_map)
    if not ind_ids:
        empty_table = AccessibleDataTable(columns=[], rows=[])
        return PedigreeSpec(
            id=visual_id,
            title=title,
            alt_text="Empty family pedigree with no recorded individuals.",
            data_table=empty_table,
            provenance=VisualProvenance(
                function_ids=provenance_functions or ["F030", "F091"],
                artifact_hashes=artifact_hashes or [],
            ),
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT", "PATIENT_MEDIATED"],
            nodes=[],
            edges=[],
            couples=[],
            sibships=[],
            twins=[],
            legend=[],
            bounds=PedigreeBounds(min_x=0, max_x=0, min_y=0, max_y=0, width=PADDING * 2, height=PADDING * 2),
        )

    raw_edges = sorted(
        ledger.get("genomic_edges", []),
        key=lambda e: (str(e["parent_id"]), str(e["child_id"]), str(e.get("edge_type", ""))),
    )
    bio_edges: list[tuple[str, str, str]] = []
    social_edges: list[tuple[str, str, str]] = []
    parents_of: dict[str, list[str]] = {i: [] for i in ind_ids}
    children_of: dict[str, list[str]] = {i: [] for i in ind_ids}
    mothers_of: dict[str, str] = {}
    fathers_of: dict[str, str] = {}

    for edge in raw_edges:
        p = str(edge["parent_id"])
        c = str(edge["child_id"])
        et = str(edge.get("edge_type", ""))
        if p not in ind_map or c not in ind_map or p == c:
            continue
        if et in _BIOLOGICAL_PARENT_EDGE_TYPES:
            bio_edges.append((p, c, et))
            if p not in parents_of[c]:
                parents_of[c].append(p)
            if c not in children_of[p]:
                children_of[p].append(c)
            if et == "NUCLEAR_MOTHER":
                mothers_of[c] = p
            elif et == "NUCLEAR_FATHER":
                fathers_of[c] = p
        else:
            social_edges.append((p, c, et))

    gen_map = _compute_generations(ind_ids, [(p, c) for p, c, _ in bio_edges])

    # Identify couples & sibships deterministically
    couple_set: set[tuple[str, str]] = set()
    sibship_groups: dict[tuple[str, ...], list[str]] = {}
    for c in ind_ids:
        ps = tuple(sorted(set(parents_of[c])))
        if ps:
            sibship_groups.setdefault(ps, []).append(c)
        if c in mothers_of and c in fathers_of:
            m, f = mothers_of[c], fathers_of[c]
            couple_set.add((min(m, f), max(m, f)))

    # Initial branch & birth year key per node for stable ordering
    def _branch(iid: str) -> str:
        cur = iid
        seen: set[str] = set()
        while parents_of[cur] and cur not in seen:
            seen.add(cur)
            cur = sorted(parents_of[cur])[0]
        return cur

    def _sort_key(iid: str) -> tuple[str, int, str, str]:
        by = ind_map[iid].get("birth_year")
        by_int = int(by) if isinstance(by, int) else 999999
        sib_key = "|".join(sorted(parents_of[iid]))
        return (_branch(iid), by_int, sib_key, iid)

    by_gen: dict[int, list[str]] = {}
    for iid in ind_ids:
        by_gen.setdefault(gen_map[iid], []).append(iid)
    gens = sorted(by_gen)

    # Initial stable ordering within each generation (keeping couples & twin/sib groups contiguous)
    pos_idx: dict[str, int] = {}
    for g in gens:
        gen_set = set(by_gen[g])
        couples_in_g = [(a, b) for (a, b) in sorted(couple_set) if a in gen_set and b in gen_set]
        ordered = _order_generation_blocks(by_gen[g], couples_in_g, _sort_key, lambda _x: None)
        by_gen[g] = ordered
        for idx, iid in enumerate(ordered):
            pos_idx[iid] = idx

    # 4 alternating barycenter sweeps (top-down, bottom-up, top-down, bottom-up)
    for sweep in range(4):
        gen_seq = gens[1:] if sweep % 2 == 0 else list(reversed(gens[:-1]))
        for g in gen_seq:
            gen_set = set(by_gen[g])
            couples_in_g = [(a, b) for (a, b) in sorted(couple_set) if a in gen_set and b in gen_set]

            def _bary(iid: str, *, use_parents: bool = (sweep % 2 == 0)) -> float | None:
                nbrs = parents_of[iid] if use_parents else children_of[iid]
                if not nbrs:
                    return float(pos_idx[iid])
                return sum(float(pos_idx[n]) for n in nbrs) / len(nbrs)

            ordered = _order_generation_blocks(by_gen[g], couples_in_g, _sort_key, _bary)
            by_gen[g] = ordered
            for idx, iid in enumerate(ordered):
                pos_idx[iid] = idx

    # Variant epistemic lookup for node badges
    carrier_by_ind: dict[str, set[str]] = {}
    for vr in ledger.get("variant_records", []):
        iid = str(vr.get("individual_id", ""))
        if iid in ind_map:
            carrier_by_ind.setdefault(iid, set()).add(str(vr.get("epistemic_state", "STRICT_UNKNOWN")))

    # Assign integer grid coordinates (unique `(x, y)` pairs:
    # `x = slot * COL_WIDTH`, `y = (gen - 1) * ROW_HEIGHT`).
    nodes: list[PedigreeNode] = []
    coords: dict[str, tuple[int, int]] = {}
    for g in gens:
        y = (g - 1) * ROW_HEIGHT
        for slot, iid in enumerate(by_gen[g]):
            x = slot * COL_WIDTH
            coords[iid] = (x, y)
            raw = ind_map[iid]
            raw_sex = str(raw.get("sex", "UNKNOWN")).upper()
            sex = _SEX_NORM.get(raw_sex, "UNKNOWN")
            affected = str(raw.get("affected_status", "UNKNOWN"))
            deceased = raw.get("death_year") is not None or bool(raw.get("deceased", False))
            proband = bool(raw.get("is_proband", False))
            ghost = bool(raw.get("is_ghost", False))
            states = carrier_by_ind.get(iid, set())
            if "CONFLICTING" in states:
                epi = "CONFLICTING"
            elif "VERIFIED_PRESENT" in states:
                epi = "VERIFIED_PRESENT"
            elif "VERIFIED_ABSENT" in states:
                epi = "VERIFIED_ABSENT"
            else:
                epi = "STRICT_UNKNOWN"

            badges: list[str] = [_symbol_for_sex(sex)]
            if affected == "AFFECTED":
                badges.append("filled")
            if epi == "VERIFIED_PRESENT":
                badges.append("central_dot")
            if epi == "STRICT_UNKNOWN":
                badges.append("hatched")
            if epi == "CONFLICTING":
                badges.append("double_border")
            if deceased:
                badges.append("slash")
            if proband:
                badges.append("arrow")
            if ghost:
                badges.append("dashed_outline")

            label = str(raw.get("pedigree_id") or iid)
            karyotype = "hidden" if simplified else str(raw.get("karyotype", "46,XX"))
            nodes.append(
                PedigreeNode(
                    id=iid,
                    label=label,
                    sex=sex,
                    karyotype=karyotype,
                    affected_state=affected,
                    epistemic_state=epi,
                    deceased=deceased,
                    proband=proband,
                    generation=g,
                    x=x,
                    y=y,
                    badges=sorted(badges),
                )
            )

    ped_edges: list[PedigreeEdge] = [
        PedigreeEdge(**{"type": et, "from": p, "to": c, "style": "solid"}) for p, c, et in bio_edges
    ] + [PedigreeEdge(**{"type": et, "from": p, "to": c, "style": "dashed"}) for p, c, et in social_edges]

    couples: list[PedigreeCouple] = []
    anc_cache = {i: _ancestors(i, parents_of) for i in ind_ids}
    for a, b in sorted(couple_set):
        shared = bool(anc_cache[a] & anc_cache[b])
        style: Literal["standard", "consanguineous"] = "consanguineous" if shared else "standard"
        couples.append(PedigreeCouple(partner_a=a, partner_b=b, consanguineous=shared, style=style))

    sibships: list[PedigreeSibship] = [
        PedigreeSibship(parent_ids=list(ps), child_ids=sorted(children, key=lambda c: pos_idx[c]))
        for ps, children in sorted(sibship_groups.items())
    ]

    twin_groups_raw: dict[str, list[dict[str, Any]]] = {}
    for iid in ind_ids:
        tg = ind_map[iid].get("twin_group_id")
        if tg:
            twin_groups_raw.setdefault(str(tg), []).append(ind_map[iid])
    twins: list[PedigreeTwin] = []
    for tgid, members in sorted(twin_groups_raw.items()):
        if len(members) >= 2:
            raw_zyg = str(members[0].get("twin_zygosity") or "unknown").lower()
            zyg: Literal["mz", "dz", "unknown"] = raw_zyg if raw_zyg in ("mz", "dz") else "unknown"  # type: ignore[assignment]
            twins.append(
                PedigreeTwin(
                    twin_group_id=tgid,
                    member_ids=sorted(str(m["id"]) for m in members),
                    zygosity=zyg,
                    bar=(zyg == "mz"),
                )
            )

    min_x = min(x for x, _ in coords.values())
    max_x = max(x for x, _ in coords.values())
    min_y = min(y for _, y in coords.values())
    max_y = max(y for _, y in coords.values())
    bounds = PedigreeBounds(
        min_x=min_x,
        max_x=max_x,
        min_y=min_y,
        max_y=max_y,
        width=(max_x - min_x) + PADDING * 2,
        height=(max_y - min_y) + PADDING * 2,
    )

    legend = (
        [
            PedigreeLegendItem(token=UiToken.STATE_VERIFIED_PRESENT.value, label="Affected or Confirmed Present"),
            PedigreeLegendItem(token=UiToken.STATE_UNKNOWN.value, label="Not Tested / Unknown"),
        ]
        if simplified
        else [
            PedigreeLegendItem(token=UiToken.STATE_VERIFIED_PRESENT.value, label="Verified Variant Present / Affected"),
            PedigreeLegendItem(token=UiToken.STATE_VERIFIED_ABSENT.value, label="Verified Negative"),
            PedigreeLegendItem(token=UiToken.STATE_UNKNOWN.value, label="STRICT_UNKNOWN (Not Tested / Insufficient)"),
            PedigreeLegendItem(token=UiToken.STATE_CONFLICTING.value, label="Conflicting Records"),
            PedigreeLegendItem(token=UiToken.GHOST.value, label="Ghost / Inferred Placeholder"),
        ]
    )

    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="id", label="Individual", type="string"),
            TableColumn(key="generation", label="Generation", type="number"),
            TableColumn(key="sex", label="Sex", type="string"),
            TableColumn(key="affected_state", label="Affected Status", type="string"),
            TableColumn(key="epistemic_state", label="Epistemic State", type="state"),
        ],
        rows=[[n.label, n.generation, n.sex, n.affected_state, n.epistemic_state] for n in nodes],
    )

    return PedigreeSpec(
        id=visual_id,
        title=title,
        subtitle=None if simplified else f"{len(nodes)} individuals across {max(gens)} generations",
        alt_text=f"Pedigree diagram displaying {len(nodes)} individuals across {max(gens)} generations.",
        data_table=data_table,
        provenance=VisualProvenance(
            function_ids=provenance_functions or ["F030", "F091"],
            artifact_hashes=artifact_hashes or [],
        ),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT", "PATIENT_MEDIATED"],
        nodes=nodes,
        edges=ped_edges,
        couples=couples,
        sibships=sibships,
        twins=twins,
        legend=legend,
        bounds=bounds,
    )
