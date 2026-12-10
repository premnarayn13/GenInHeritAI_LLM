"""Category H (F076-F083): Structured search, generation/gene aggregates, and k>=5 cohort analytics."""

from __future__ import annotations

from collections.abc import Mapping

from pydantic import JsonValue

from app.functions._common import FnContext, check_role, dict_of, json_out, ledger_dict
from app.viz.pooling import pool_and_suppress

CRS = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT"})
R_ONLY = frozenset({"RESEARCHER"})
C_ONLY = frozenset({"CLINICIAN"})


async def f076_family_search(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    ent = dict_of(inputs, "entities")
    gene_f = str(params.get("gene") or "").upper()
    state_f = str(params.get("epistemic_state") or "").upper()
    genes = ({gene_f} if gene_f else set()) | {str(g).upper() for g in ent.get("genes", []) if isinstance(g, str)}
    matches = []
    for vr in lv.get("variant_records", []):
        if genes and str(vr.get("gene_symbol", "")).upper() not in genes:
            continue
        if state_f and str(vr.get("epistemic_state", "")).upper() != state_f:
            continue
        rec = dict(vr)
        if ctx.role == "RESEARCHER":
            rec.pop("individual_id", None)
        matches.append(rec)
    return json_out({"family_search_results": {"match_count": len(matches), "records": matches}})


async def f077_aggregate_carriers_by_generation(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    parents_of: dict[str, list[str]] = {}
    for e in lv.get("genomic_edges", []):
        if e.get("edge_type") in ("NUCLEAR_MOTHER", "NUCLEAR_FATHER"):
            parents_of.setdefault(str(e["child_id"]), []).append(str(e["parent_id"]))

    def _gen(iid: str, seen: set[str] | None = None) -> int:
        s = seen or set()
        if iid in s or not parents_of.get(iid):
            return 1
        return 1 + max(_gen(p, s | {iid}) for p in parents_of[iid])

    carriers = {
        str(v["individual_id"]) for v in lv.get("variant_records", []) if v.get("epistemic_state") == "VERIFIED_PRESENT"
    }
    counts: dict[str, int] = {}
    for ind in lv.get("individuals", []):
        iid = str(ind["id"])
        g_key = f"Gen{_gen(iid)}"
        counts[g_key] = counts.get(g_key, 0) + (1 if iid in carriers else 0)
    if ctx.role == "RESEARCHER":
        pooled = pool_and_suppress(counts)
        return {"carrier_aggregates": {"suppressed": True, "table": pooled.model_dump(mode="json")}}
    return json_out({"carrier_aggregates": {"suppressed": False, "counts_by_generation": counts}})


async def f078_aggregate_variants_by_gene(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    counts: dict[str, int] = {}
    for vr in lv.get("variant_records", []):
        if vr.get("epistemic_state") == "VERIFIED_PRESENT":
            g = str(vr.get("gene_symbol", "UNKNOWN")).upper()
            counts[g] = counts.get(g, 0) + 1
    if ctx.role == "RESEARCHER":
        pooled = pool_and_suppress(counts)
        return {"gene_aggregates": {"suppressed": True, "table": pooled.model_dump(mode="json")}}
    return json_out({"gene_aggregates": {"suppressed": False, "counts_by_gene": counts}})


async def f079_cohort_filter(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, R_ONLY)
    fam = dict_of(inputs, "family_context")
    lv = ledger_dict(inputs)
    n_inds = len(lv.get("individuals", []))
    return {
        "cohort_handle": {
            "cohort_id": str(params.get("cohort_id") or fam.get("cohort_id") or "consented_default"),
            "deidentified": True,
            "min_cell_k": 5,
            "is_synthetic": bool(fam.get("is_synthetic", False)),
            "member_count_suppressed": "<5" if 0 < n_inds < 5 else str(n_inds),
        }
    }


async def f080_cohort_statistics(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, R_ONLY)
    lv = ledger_dict(inputs)
    counts: dict[str, int] = {}
    for vr in lv.get("variant_records", []):
        g = str(vr.get("gene_symbol", "UNKNOWN")).upper()
        counts[g] = counts.get(g, 0) + 1
    pooled = pool_and_suppress(counts)
    return {"cohort_stats": {"pooled": pooled.model_dump(mode="json"), "handle": dict_of(inputs, "cohort_handle")}}


async def f081_compare_families_deidentified(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, R_ONLY)
    lv = ledger_dict(inputs)
    affected = sum(1 for i in lv.get("individuals", []) if i.get("affected_status") == "AFFECTED")
    unaffected = sum(1 for i in lv.get("individuals", []) if i.get("affected_status") == "UNAFFECTED")
    pooled = pool_and_suppress({"affected": affected, "unaffected": unaffected})
    return {"cohort_comparison": {"deidentified": True, "summary": pooled.model_dump(mode="json")}}


async def f082_literature_reference_lookup(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    ent = dict_of(inputs, "entities")
    genes = ent.get("genes") or []
    topic = str(params.get("topic") or (genes[0] if isinstance(genes, list) and genes else "BRCA1"))
    refs = ctx.knowledge().lookup_references(topic)
    return {"literature_refs": {"topic": topic, "references": refs, "snapshot_id": ctx.knowledge().snapshot_id}}


async def f083_gene_panel_recommender(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, C_ONLY)
    lv = ledger_dict(inputs)
    hpos = [str(p["hpo_id"]) for p in lv.get("phenotype_observations", []) if p.get("hpo_id")]
    panels = ctx.knowledge().gene_panels(hpos)
    return json_out({"gene_panels": {"hpo_inputs": hpos, "recommended_panels": panels}})
