"""Category D (F035-F046): Variant canonicalisation, liftover, homology guard, knowledge & ACMG points."""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from pydantic import JsonValue

from app.clients.models import CanonicalVariant
from app.functions._common import FnContext, check_role, dict_of, json_out, ledger_dict

CRS = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT"})
CS = frozenset({"CLINICIAN", "STUDENT"})

_HOMOLOGY_GENES = frozenset({"PMS2", "STRC", "CYP21A2", "SMN1", "SMN2", "GBA", "HBA1", "HBA2", "SDHA"})


def _primary_variant(inputs: Mapping[str, JsonValue], params: Mapping[str, JsonValue]) -> dict[str, Any]:
    lv = ledger_dict(inputs)
    vr_list = list(lv.get("variant_records", []))
    raw = params.get("raw")
    if isinstance(raw, str) and raw:
        return {
            "gene_symbol": str(params.get("gene") or "BRCA1"),
            "hgvs_c": raw,
            "build": str(params.get("build") or "GRCh38"),
        }
    if vr_list:
        return dict(vr_list[0])
    ent = dict_of(inputs, "entities")
    genes = ent.get("genes") or []
    vars_ent = ent.get("variants") or []
    return {
        "gene_symbol": str(genes[0]) if isinstance(genes, list) and genes else "UNKNOWN",
        "hgvs_c": str(vars_ent[0]) if isinstance(vars_ent, list) and vars_ent else "",
        "build": "GRCh38",
    }


async def f035_normalize_variant(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    v = _primary_variant(inputs, params)
    raw_str = f"{v.get('gene_symbol', '')}:{v.get('hgvs_c') or v.get('hgvs_g') or 'c.1A>G'}"
    cv = await ctx.bie().canonicalize_variant(raw_str, build=str(v.get("build", "GRCh38")))
    return {"normalized_variant": cv.model_dump(mode="json")}


async def f036_liftover_build(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    v = _primary_variant(inputs, params)
    src_build = str(params.get("build") or v.get("build") or "GRCh38")
    raw_str = f"{v.get('gene_symbol', '')}:{v.get('hgvs_c') or v.get('hgvs_g') or 'c.1A>G'}"
    cv = await ctx.bie().canonicalize_variant(raw_str, build=src_build)
    lifted = cv.lifted or src_build in ("GRCh37", "hg19")
    return {"lifted_coordinates": {**cv.model_dump(mode="json"), "target_build": "GRCh38", "lifted": lifted}}


async def f037_map_transcript_mane(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    norm = dict_of(inputs, "normalized_variant")
    if not norm:
        v = _primary_variant(inputs, params)
        cv = await ctx.bie().canonicalize_variant(f"{v.get('gene_symbol', '')}:{v.get('hgvs_c') or 'c.1A>G'}")
        norm = cv.model_dump(mode="json")
    return {
        "mane_transcript": {
            "gene": str(norm.get("gene", "UNKNOWN")),
            "transcript": str(norm.get("transcript", "MANE_SELECT")),
            "hgvs_c": str(norm.get("hgvs_c", "")),
            "hgvs_p": str(norm.get("hgvs_p", "")),
        }
    }


async def f038_homology_guard(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    v = _primary_variant(inputs, params)
    gene = str(v.get("gene_symbol", "")).upper()
    gm = ctx.knowledge().gene_moi(gene)
    risk = gene in _HOMOLOGY_GENES or bool(gm and gm.homology_risk)
    partner = gm.homology_partner if gm else None
    return {
        "homology_report": {
            "gene": gene,
            "homology_risk": risk,
            "homology_partner": partner,
            "caveat": f"Pseudogene/paralog risk ({partner or 'segmental duplication'})" if risk else "",
        }
    }


def _make_cv(inputs: Mapping[str, JsonValue], params: Mapping[str, JsonValue]) -> CanonicalVariant:
    norm = dict_of(inputs, "normalized_variant")
    if norm and "gene" in norm and "chromosome" in norm:
        return CanonicalVariant.model_validate(norm)
    v = _primary_variant(inputs, params)
    return CanonicalVariant(
        gene=str(v.get("gene_symbol", "UNKNOWN")),
        chromosome=str(v.get("chromosome", "1")),
        hgvs_c=str(v.get("hgvs_c") or ""),
        hgvs_g=str(v.get("hgvs_g") or ""),
    )


async def f039_clinvar_lookup(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    cv = _make_cv(inputs, params)
    res = ctx.knowledge().clinvar(cv)
    return {"clinvar_summary": res.model_dump(mode="json") if res else {"found": False, "variant_key": cv.hgvs_c}}


async def f040_gnomad_frequency(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    cv = _make_cv(inputs, params)
    res = ctx.knowledge().gnomad(cv)
    return {"gnomad_freq": res.model_dump(mode="json") if res else {"found": False, "af_global": None}}


async def f041_gene_disease_moi_lookup(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    v = _primary_variant(inputs, params)
    gene = str(params.get("gene") or v.get("gene_symbol", "UNKNOWN")).upper()
    gm = ctx.knowledge().gene_moi(gene)
    return {"gene_moi": gm.model_dump(mode="json") if gm else {"symbol": gene, "found": False, "moi_priors": []}}


async def f042_hpo_gene_match(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    hpo_ids = [str(p["hpo_id"]) for p in lv.get("phenotype_observations", []) if p.get("hpo_id")]
    ent = dict_of(inputs, "entities")
    if isinstance(ent.get("phenotypes"), list):
        hpo_ids.extend(str(p) for p in ent["phenotypes"] if isinstance(p, str))
    resolved = []
    for hpo in dict.fromkeys(hpo_ids):
        term = ctx.knowledge().hpo_term(hpo)
        resolved.append(term.model_dump(mode="json") if term else {"hpo_id": hpo, "label": hpo})
    panels = ctx.knowledge().gene_panels(list(dict.fromkeys(hpo_ids)))
    score = round(min(1.0, len(resolved) * 0.25), 4) if resolved else 0.0
    return {"hpo_gene_match": {"matched_terms": resolved, "score": score, "candidate_panels": panels}}


async def f043_acmg_points_checklist(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    """Sum evidence criteria points without issuing a clinical Benign/Pathogenic classification."""
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    vars_list = list(lv.get("variant_records", []))
    carriers = sum(1 for v in vars_list if v.get("epistemic_state") == "VERIFIED_PRESENT")
    points = 0
    criteria: list[str] = []
    if carriers >= 2:
        points += 2
        criteria.append("PP1_cosegregation(+2)")
    if not vars_list:
        criteria.append("STRICT_UNKNOWN_insufficient")
    return json_out(
        {
            "acmg_points": {
                "total_points": points,
                "criteria": criteria,
                "label": "ENGINE_EVIDENCE_ESTIMATE",
            }
        }
    )


async def f044_segregation_evidence(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    inds = {str(i["id"]): i for i in lv.get("individuals", []) if "id" in i}
    concordant = 0
    for vr in lv.get("variant_records", []):
        iid = str(vr.get("individual_id", ""))
        st = str(vr.get("epistemic_state", ""))
        aff = str(inds.get(iid, {}).get("affected_status", "UNKNOWN"))
        if (st == "VERIFIED_PRESENT" and aff == "AFFECTED") or (st == "VERIFIED_ABSENT" and aff == "UNAFFECTED"):
            concordant += 1
    meioses = max(0, concordant - 1)
    lod = round(meioses * math.log10(2.0), 4)
    lr = round(2.0**meioses, 4)
    return {"segregation_lr": {"informative_meioses": meioses, "lod": lod, "likelihood_ratio": lr}}


async def f045_repeat_expansion_interpreter(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    v = _primary_variant(inputs, params)
    gene = str(params.get("gene") or v.get("gene_symbol", "HTT")).upper()
    gm = ctx.knowledge().gene_moi(gene)
    raw_len = params.get("repeat_count")
    repeat_count = int(raw_len) if isinstance(raw_len, int) else None
    category = "UNKNOWN"
    if repeat_count is not None and gm and gm.repeat_thresholds:
        raw_full = gm.repeat_thresholds.get("full_min", 40)
        raw_pre = gm.repeat_thresholds.get("premutation_min", 36)
        full_min = int(raw_full) if isinstance(raw_full, int) else 40
        pre_min = int(raw_pre) if isinstance(raw_pre, int) else 36
        if repeat_count >= full_min:
            category = "FULL_PENETRANCE_EXPANSION"
        elif repeat_count >= pre_min:
            category = "INTERMEDIATE_OR_PREMUTATION"
        else:
            category = "NORMAL_RANGE"
    return {
        "repeat_interpretation": {
            "gene": gene,
            "is_repeat_gene": bool(gm and gm.is_repeat_gene),
            "repeat_count": repeat_count,
            "category": category,
            "parent_of_origin_note": "Assess paternal/maternal repeat instability risk"
            if gm and gm.is_repeat_gene
            else "",
        }
    }


async def f046_nmd_predictor(
    ctx: FnContext, params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    dist_raw = params.get("dist_to_last_ej_nt")
    dist = int(dist_raw) if isinstance(dist_raw, int) else 80
    is_last_exon = bool(params.get("in_last_exon", False))
    nmd_likely = (not is_last_exon) and dist >= 55
    return {
        "nmd_prediction": {
            "rule": "50-55nt_last_exon_junction_rule",
            "dist_to_last_ej_nt": dist,
            "in_last_exon": is_last_exon,
            "nmd_likely": nmd_likely,
            "status": "NMD_LIKELY" if nmd_likely else "NMD_ESCAPE",
        }
    }
