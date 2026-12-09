"""Category C (F025-F034): Pedigree graph, R1-R9 integrity, kinship, inbreeding, layout, subpedigree."""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from typing import Any

from pydantic import JsonValue

from app.functions._common import FnContext, FnError, check_role, dict_of, json_out, ledger_dict, param_int
from app.ingestion.validators import (
    validate_r1_sex_karyotype,
    validate_r2_ages,
    validate_r3_acyclic,
    validate_r4_ids_and_refs,
    validate_r6_ploidy_zygosity,
    validate_r7_edge_types,
    validate_r8_provenance,
    validate_r9_twins,
)
from app.intelligence.graph import build_property_graph
from app.viz.pedigree_layout import layout_pedigree

CS = frozenset({"CLINICIAN", "STUDENT"})
CSP = frozenset({"CLINICIAN", "STUDENT", "PATIENT_MEDIATED"})
C_ONLY = frozenset({"CLINICIAN"})


def _to_bie_ledger(lv: dict[str, Any]) -> dict[str, Any]:
    """Ensure every individual has mother_id/father_id resolved from genomic_edges for BieClient."""
    edges_raw = list(lv.get("genomic_edges", []))
    mothers: dict[str, str] = {}
    fathers: dict[str, str] = {}
    for e in edges_raw:
        if e.get("edge_type") == "NUCLEAR_MOTHER":
            mothers[str(e["child_id"])] = str(e["parent_id"])
        elif e.get("edge_type") == "NUCLEAR_FATHER":
            fathers[str(e["child_id"])] = str(e["parent_id"])
    inds = []
    for ind in lv.get("individuals", []):
        iid = str(ind["id"])
        inds.append(
            {
                **ind,
                "mother_id": ind.get("mother_id") or mothers.get(iid),
                "father_id": ind.get("father_id") or fathers.get(iid),
            }
        )
    return {**lv, "individuals": inds}


async def f025_build_pedigree_graph(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lv = ledger_dict(inputs)
    pg = build_property_graph(lv, knowledge=ctx.knowledge())
    return {
        "pedigree_graph": {
            "family_id": pg.family_id,
            "ledger_version": pg.ledger_version,
            "node_count": len(pg.nodes),
            "edge_count": len(pg.edges),
            "nodes": [n.model_dump(mode="json") for n in pg.nodes],
            "edges": [e.model_dump(mode="json") for e in pg.edges],
        }
    }


async def f026_validate_pedigree_integrity(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    inds = list(lv.get("individuals", []))
    edges = list(lv.get("genomic_edges", []))
    evs = list(lv.get("evidence_items", []))
    vars_l = list(lv.get("variant_records", []))
    phenos = list(lv.get("phenotype_observations", []))
    issues = [
        *validate_r1_sex_karyotype(inds),
        *validate_r2_ages(inds, edges),
        *validate_r3_acyclic(inds, edges),
        *validate_r4_ids_and_refs(inds, edges, evs, vars_l, phenos),
        *validate_r6_ploidy_zygosity(inds, vars_l),
        *validate_r7_edge_types(edges),
        *validate_r8_provenance(evs, vars_l),
        *validate_r9_twins(inds),
    ]
    return {
        "pedigree_integrity": {
            "valid": not issues,
            "violation_count": len(issues),
            "issues": [i.model_dump(mode="json") for i in issues],
        }
    }


async def f027_compute_kinship_matrix(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    try:
        graph = await ctx.bie().build_pedigree(_to_bie_ledger(lv))
        km = await ctx.bie().kinship(graph)
    except Exception as exc:
        raise FnError("E_TIER1", f"BIE kinship failed: {type(exc).__name__}") from exc
    return {"kinship_matrix": km.model_dump(mode="json")}


async def f028_compute_inbreeding(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    graph = await ctx.bie().build_pedigree(_to_bie_ledger(lv))
    target = params.get("person_id")
    if isinstance(target, str) and target:
        if target not in {n.id for n in graph.nodes}:
            raise FnError("E_VALIDATION", "Unknown target individual for inbreeding")
        res = await ctx.bie().inbreeding(graph, target)
        return {
            "inbreeding": {
                "f_fractions": {res.person: res.fraction},
                "f_floats": {res.person: res.value},
            }
        }
    km = await ctx.bie().kinship(graph)
    return {
        "inbreeding": {
            "f_fractions": dict(km.inbreeding_fractions),
            "f_floats": dict(km.inbreeding),
        }
    }


async def f029_relationship_path_finder(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lv = ledger_dict(inputs)
    ent = dict_of(inputs, "entities")
    people = [str(p) for p in ent.get("individuals", [])] if isinstance(ent.get("individuals"), list) else []
    a = str(params.get("person_a") or (people[0] if len(people) >= 1 else ""))
    b = str(params.get("person_b") or (people[1] if len(people) >= 2 else ""))
    if not a or not b:
        return {"relationship_paths": {"paths": [], "degree": None, "r": 0.0}}

    adj: dict[str, list[str]] = {}
    for e in lv.get("genomic_edges", []):
        if e.get("edge_type") in ("NUCLEAR_MOTHER", "NUCLEAR_FATHER"):
            p, c = str(e["parent_id"]), str(e["child_id"])
            adj.setdefault(p, []).append(c)
            adj.setdefault(c, []).append(p)
    q = deque([(a, [a])])
    seen = {a}
    shortest: list[str] = []
    while q:
        cur, path = q.popleft()
        if cur == b:
            shortest = path
            break
        for nxt in adj.get(cur, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, [*path, nxt]))
    degree = max(0, len(shortest) - 1) if shortest else None
    r_val = round(0.5**degree, 6) if degree is not None else 0.0
    return json_out({"relationship_paths": {"paths": [shortest] if shortest else [], "degree": degree, "r": r_val}})


async def f030_generation_layout(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lv = ledger_dict(inputs)
    spec = layout_pedigree(lv, simplified=(ctx.role == "PATIENT_MEDIATED"))
    gens = {n.id: n.generation for n in spec.nodes}
    return json_out(
        {
            "generation_layout": {
                "generations": gens,
                "node_count": len(spec.nodes),
                "couple_count": len(spec.couples),
                "max_generation": max(gens.values(), default=1),
            }
        }
    )


async def f031_detect_consanguinity_loops(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    spec = layout_pedigree(lv)
    loops = [{"partner_a": c.partner_a, "partner_b": c.partner_b} for c in spec.couples if c.consanguineous]
    return json_out(
        {
            "consanguinity_loops": {"has_consanguinity": bool(loops), "loops": loops},
        }
    )


