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


