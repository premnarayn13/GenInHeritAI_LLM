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


