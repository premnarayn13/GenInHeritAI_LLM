"""Category B (F013-F024): Family-scoped ledger reads, provenance, epistemic checks, conflicts, and MVC."""

from __future__ import annotations

from collections.abc import Mapping

from pydantic import JsonValue

from app.functions._common import FnContext, FnError, check_role, dict_of, json_out, ledger_dict
from app.ingestion.validators import MvcPolicy, detect_conflicts, evaluate_mvc_gate

CS = frozenset({"CLINICIAN", "STUDENT"})
CSP = frozenset({"CLINICIAN", "STUDENT", "PATIENT_MEDIATED"})
CRSP = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT", "PATIENT_MEDIATED"})
C_ONLY = frozenset({"CLINICIAN"})


async def f013_load_family_ledger(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    return {
        "loaded_ledger": {
            "family_id": str(lv.get("family_id", "")),
            "version": int(lv.get("version", 1)),
            "individual_count": len(lv.get("individuals", [])),
            "variant_count": len(lv.get("variant_records", [])),
        }
    }


async def f014_get_individual_record(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    """Role-aware individual record lookup (Part 9.1 #5: RESEARCHER receives de-identified aggregate only)."""
    check_role(ctx, CRSP)
    lv = ledger_dict(inputs)
    if ctx.role == "RESEARCHER":
        return {"individual_records": [{"cohort_member_count": len(lv.get("individuals", [])), "deidentified": True}]}
    ent = dict_of(inputs, "entities")
    raw_inds = ent.get("individuals", [])
    targets = {str(p) for p in raw_inds} if isinstance(raw_inds, list) else set()
    if isinstance(params.get("person_id"), str):
        targets.add(str(params["person_id"]))
    recs = []
    for ind in lv.get("individuals", []):
        iid = str(ind.get("id", ""))
        ped_id = str(ind.get("pedigree_id", ""))
        if not targets or iid in targets or ped_id in targets:
            if ctx.role == "PATIENT_MEDIATED":
                recs.append(
                    {
                        "label": ped_id or iid,
                        "affected_status": str(ind.get("affected_status", "UNKNOWN")),
                        "released_view": True,
                    }
                )
            else:
                recs.append(dict(ind))
    return json_out({"individual_records": recs})


async def f015_get_variant_records(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    gene = str(params.get("gene") or "").upper()
    ent = dict_of(inputs, "entities")
    genes = {str(g).upper() for g in ent.get("genes", [])} if isinstance(ent.get("genes"), list) else set()
    if gene:
        genes.add(gene)
    matched = [
        dict(v) for v in lv.get("variant_records", []) if not genes or str(v.get("gene_symbol", "")).upper() in genes
    ]
    return json_out({"variant_records_view": matched})


async def f016_get_phenotype_ledger(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lv = ledger_dict(inputs)
    ent = dict_of(inputs, "entities")
    raw_inds = ent.get("individuals", [])
    targets = {str(p) for p in raw_inds} if isinstance(raw_inds, list) else set()
    obs = [
        dict(p)
        for p in lv.get("phenotype_observations", [])
        if not targets or str(p.get("individual_id", "")) in targets
    ]
    return json_out({"phenotype_records_view": obs})


async def f017_get_provenance_chain(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    lv = ledger_dict(inputs)
    evs = list(lv.get("evidence_items", []))
    if ctx.role in ("RESEARCHER", "PATIENT_MEDIATED"):
        return {
            "provenance_chain": [
                {
                    "id": str(e.get("id", "")),
                    "tier": str(e.get("tier", "T1")),
                    "assay_type": str(e.get("assay_type", "")),
                }
                for e in evs
            ]
        }
    return {"provenance_chain": [dict(e) for e in evs]}


async def f018_list_untested_individuals(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lv = ledger_dict(inputs)
    tested_known: set[str] = set()
    subtypes: dict[str, str] = {}
    for vr in lv.get("variant_records", []):
        iid = str(vr.get("individual_id", ""))
        st = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))
        if st in ("VERIFIED_PRESENT", "VERIFIED_ABSENT"):
            tested_known.add(iid)
        elif iid:
            subtypes[iid] = str(vr.get("unknown_subtype") or "NOT_TESTED")
    untested = [
        {
            "individual_id": str(i.get("id", "")),
            "pedigree_id": str(i.get("pedigree_id", i.get("id", ""))),
            "unknown_subtype": subtypes.get(str(i.get("id", "")), "NOT_TESTED"),
        }
        for i in lv.get("individuals", [])
        if not i.get("is_ghost") and str(i.get("id", "")) not in tested_known
    ]
    return json_out({"untested_individuals": untested})


async def f019_list_ghost_nodes(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    ghosts = [
        {"individual_id": str(i["id"]), "zero_inferential_weight": True}
        for i in lv.get("individuals", [])
        if i.get("is_ghost")
    ]
    return json_out({"ghost_nodes": ghosts})


async def f020_get_epistemic_state(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    lv = ledger_dict(inputs)
    if ctx.role == "RESEARCHER":
        counts: dict[str, int] = {}
        for vr in lv.get("variant_records", []):
            st = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))
            counts[st] = counts.get(st, 0) + 1
        return json_out({"epistemic_states": {"summary_counts": counts}})
    states = [
        {
            "individual_id": str(v.get("individual_id", "")),
            "gene_symbol": str(v.get("gene_symbol", "")),
            "epistemic_state": str(v.get("epistemic_state", "STRICT_UNKNOWN")),
            "unknown_subtype": v.get("unknown_subtype"),
        }
        for v in lv.get("variant_records", [])
    ]
    return json_out({"epistemic_states": {"records": states}})


async def f021_get_assay_scope(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    scopes = [
        {
            "evidence_id": str(e.get("id", "")),
            "assay_type": str(e.get("assay_type", "UNKNOWN")),
            "scope": e.get("assay_scope", {"min_vaf": 0.05, "cnv_capable": False}),
        }
        for e in lv.get("evidence_items", [])
    ]
    return json_out({"assay_scopes": scopes})


async def f022_get_conflicts(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    updated, issues, notes = detect_conflicts(list(lv.get("variant_records", [])))
    explicit = [v for v in updated if v.get("epistemic_state") == "CONFLICTING"]
    return json_out(
        {
            "conflicts": {
                "true_conflicts": explicit,
                "conflict_count": len(explicit),
                "issue_codes": [i.code for i in issues],
                "notation_resolved": notes,
            }
        }
    )


async def f023_get_family_version_history(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, C_ONLY)
    lv = ledger_dict(inputs)
    return {
        "version_history": [
            {
                "version": int(lv.get("version", 1)),
                "family_id": str(lv.get("family_id", "")),
                "content_hash": str(dict_of(inputs, "family_context").get("content_hash", "")),
            }
        ]
    }


async def f024_verify_mvc_admissibility(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    if not lv.get("individuals"):
        raise FnError("E_DATA", "No individuals in family ledger")
    issues = evaluate_mvc_gate(
        list(lv.get("individuals", [])),
        list(lv.get("evidence_items", [])),
        list(lv.get("variant_records", [])),
        MvcPolicy(
            require_hgvs=bool(params.get("require_hgvs", True)),
            require_zygosity=bool(params.get("require_zygosity", True)),
            require_provenance=bool(params.get("require_provenance", True)),
        ),
    )
    missing = [i.message for i in issues]
    return json_out({"mvc_status": {"passed": not missing, "missing": missing, "needs_data": bool(missing)}})
