"""Category I (F084-F089): Minimal discriminating tests, gaps, cascade plan, guidelines, scenarios."""

from __future__ import annotations

import copy
from collections.abc import Mapping

from pydantic import JsonValue

from app.clients.models import LatticeResult, MinimalTestRequest
from app.functions._common import FnContext, check_role, dict_of, json_out, ledger_dict

CS = frozenset({"CLINICIAN", "STUDENT"})
C_ONLY = frozenset({"CLINICIAN"})
CSP = frozenset({"CLINICIAN", "STUDENT", "PATIENT_MEDIATED"})


async def f084_minimal_discriminating_test(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lat = LatticeResult.model_validate(dict_of(inputs, "lattice"))
    raw_unk = inputs.get("untested_individuals")
    unknowns: tuple[dict[str, JsonValue], ...] = (
        tuple(u for u in raw_unk if isinstance(u, dict)) if isinstance(raw_unk, list) else ()
    )
    res = await ctx.bie().minimal_test(MinimalTestRequest(lattice=lat, unknowns=unknowns))
    return {"recommended_test": res.model_dump(mode="json")}


async def f085_test_gap_report(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    tested_known: set[str] = {
        str(v["individual_id"])
        for v in lv.get("variant_records", [])
        if v.get("epistemic_state") in ("VERIFIED_PRESENT", "VERIFIED_ABSENT")
    }
    gaps = [
        {
            "individual_id": str(i["id"]),
            "gap": "STRICT_UNKNOWN_UNTESTED",
            "affected_status": str(i.get("affected_status", "UNKNOWN")),
        }
        for i in lv.get("individuals", [])
        if not i.get("is_ghost") and str(i.get("id", "")) not in tested_known
    ]
    return json_out({"test_gap_report": {"gap_count": len(gaps), "gaps": gaps}})


async def f086_cascade_testing_plan(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, C_ONLY)
    lv = ledger_dict(inputs)
    obligate = dict_of(inputs, "obligate_sets")
    carriers = {
        str(v["individual_id"]) for v in lv.get("variant_records", []) if v.get("epistemic_state") == "VERIFIED_PRESENT"
    }
    carriers |= {str(x) for x in obligate.get("obligate_carriers", []) if isinstance(x, str)}

    ordered: list[dict[str, JsonValue]] = []
    for e in lv.get("genomic_edges", []):
        if e.get("edge_type") not in ("NUCLEAR_MOTHER", "NUCLEAR_FATHER"):
            continue
        p, c = str(e["parent_id"]), str(e["child_id"])
        if p in carriers and c not in carriers:
            ordered.append({"individual_id": c, "priority": 1, "rationale": f"First-degree offspring of carrier {p}"})
        elif c in carriers and p not in carriers:
            ordered.append({"individual_id": p, "priority": 1, "rationale": f"First-degree parent of carrier {c}"})
    return json_out({"cascade_plan": {"priority_targets": ordered}})


async def f087_surveillance_guideline_lookup(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, C_ONLY)
    ent = dict_of(inputs, "entities")
    genes = ent.get("genes") or []
    gene = str(params.get("gene") or (genes[0] if isinstance(genes, list) and genes else "BRCA1")).upper()
    guide = ctx.knowledge().surveillance_guidelines(gene)
    return {
        "surveillance_guidelines": {
            "gene": gene,
            "guideline": guide or {"summary": "Refer to current clinical specialty practice guidelines."},
            "snapshot_id": ctx.knowledge().snapshot_id,
        }
    }


async def f088_counselling_points_generator(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lat = dict_of(inputs, "lattice")
    top = str(lat.get("top_hypothesis") or "monogenic hypothesis evaluation")
    if ctx.role == "PATIENT_MEDIATED":
        points = [
            "Results are meant to guide discussion with your genetics care team.",
            "Relatives who have not been tested yet have unknown carrier status.",
            "Targeted testing of key family members may clarify inheritance.",
        ]
    elif ctx.role == "STUDENT":
        points = [
            f"Educational focus: compare pedigree constraints against {top}.",
            "Always distinguish verified absence from untested (STRICT_UNKNOWN).",
        ]
    else:
        points = [
            f"Top candidate hypothesis: {top}; discuss recurrence uncertainty bounds.",
            "Recommend pre-test genetic counselling prior to cascade testing.",
        ]
    return json_out({"counselling_points": {"role": ctx.role, "points": points}})


async def f089_scenario_engine(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    """Non-persistent what-if scenario copy supporting Pillar 1 operators (C1-C18)."""
    check_role(ctx, CS)
    lv = copy.deepcopy(ledger_dict(inputs))
    op = str(params.get("operator") or "SET_VARIANT_STATE")
    target = str(params.get("target_id") or "")
    new_state = str(params.get("new_state") or "VERIFIED_ABSENT")

    if target:
        updated = False
        for vr in lv.get("variant_records", []):
            if str(vr.get("individual_id")) == target:
                vr["epistemic_state"] = new_state
                updated = True
        if not updated:
            lv.setdefault("variant_records", []).append(
                {
                    "individual_id": target,
                    "gene_symbol": str(params.get("gene") or "BRCA1"),
                    "epistemic_state": new_state,
                    "zygosity": "WT" if new_state == "VERIFIED_ABSENT" else "HET",
                }
            )
    return {
        "scenario_result": {
            "non_persistent": True,
            "operator": op,
            "target_id": target,
            "simulated_ledger": lv,
        }
    }
