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


