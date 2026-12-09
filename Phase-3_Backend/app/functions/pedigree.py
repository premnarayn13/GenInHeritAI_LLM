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


async def f032_verify_parentage_genomewide(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, C_ONLY)
    lv = ledger_dict(inputs)
    vars_list = list(lv.get("variant_records", []))
    by_ind: dict[str, dict[str, str]] = {}
    for v in vars_list:
        by_ind.setdefault(str(v["individual_id"]), {})[str(v.get("locus_id", v.get("gene_symbol", "")))] = str(
            v.get("epistemic_state", "STRICT_UNKNOWN")
        )
    mothers: dict[str, str] = {}
    fathers: dict[str, str] = {}
    for e in lv.get("genomic_edges", []):
        if e.get("edge_type") == "NUCLEAR_MOTHER":
            mothers[str(e["child_id"])] = str(e["parent_id"])
        elif e.get("edge_type") == "NUCLEAR_FATHER":
            fathers[str(e["child_id"])] = str(e["parent_id"])

    trios: list[dict[str, JsonValue]] = []
    for ind in lv.get("individuals", []):
        cid = str(ind["id"])
        m, f = mothers.get(cid), fathers.get(cid)
        if not (m and f):
            continue
        disc = sum(
            1
            for loc, st in by_ind.get(cid, {}).items()
            if st == "VERIFIED_PRESENT"
            and by_ind.get(m, {}).get(loc) == "VERIFIED_ABSENT"
            and by_ind.get(f, {}).get(loc) == "VERIFIED_ABSENT"
        )
        trios.append(
            {
                "child_id": cid,
                "mother_id": m,
                "father_id": f,
                "mendelian_errors": disc,
                "status": "FLAGGED" if disc else "VERIFIED",
            }
        )
    return json_out({"parentage_status": {"trios": trios}})


async def f033_resolve_twin_zygosity(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    groups: dict[str, list[str]] = {}
    zyg_by_grp: dict[str, str] = {}
    for ind in lv.get("individuals", []):
        tg = ind.get("twin_group_id")
        if tg:
            groups.setdefault(str(tg), []).append(str(ind["id"]))
            zyg_by_grp[str(tg)] = str(ind.get("twin_zygosity") or "UNKNOWN")
    resolved = [
        {
            "twin_group_id": tg,
            "members": sorted(mems),
            "zygosity": zyg_by_grp[tg],
            "independence_weight": 0.5 if zyg_by_grp[tg] == "MZ" else 1.0,
        }
        for tg, mems in sorted(groups.items())
    ]
    return json_out({"twin_zygosity": {"groups": resolved}})


async def f034_extract_local_subpedigree(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    max_nodes = min(24, param_int(params, "k", 24))
    inds = list(lv.get("individuals", []))
    proband_ids = [str(i["id"]) for i in inds if i.get("is_proband")]
    focus = proband_ids[0] if proband_ids else (str(inds[0]["id"]) if inds else "")
    kept_ids = [str(i["id"]) for i in inds[:max_nodes]]
    if focus and focus not in kept_ids:
        kept_ids = [focus, *kept_ids[: max_nodes - 1]]
    return json_out(
        {
            "local_subpedigree": {
                "focus_id": focus,
                "individual_ids": kept_ids,
                "bounded_count": len(kept_ids),
                "max_allowed": 24,
            }
        }
    )
