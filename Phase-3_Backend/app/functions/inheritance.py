"""Category E (F047-F060): Tier 1 biological reasoning wrappers
(chromosome gate, ploidy, lattice, peeling, recurrence).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import JsonValue

from app.clients.models import (
    ChromosomeClass,
    CrossSpec,
    LatticeRequest,
    Locus,
    PeelRequest,
    PersonRef,
    PloidyResult,
    RecurrenceRequest,
    TrioRecord,
)
from app.functions._common import FnContext, FnError, check_role, dict_of, json_out, ledger_dict, param_float

CS = frozenset({"CLINICIAN", "STUDENT"})
CRS = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT"})


def _primary_locus(inputs: Mapping[str, JsonValue], params: Mapping[str, JsonValue]) -> Locus:
    lv = ledger_dict(inputs)
    vr = list(lv.get("variant_records", []))
    ent = dict_of(inputs, "entities")
    genes = ent.get("genes") or []
    gene = str(params.get("gene") or (vr[0].get("gene_symbol") if vr else (genes[0] if genes else "BRCA1"))).upper()
    chrom = str(params.get("chromosome") or (vr[0].get("chromosome") if vr else "1")).upper().removeprefix("CHR")
    if gene in ("F8", "DMD", "MECP2", "GLA", "OTC", "IL2RG") and chrom == "1":
        chrom = "X"
    if gene.startswith("MT-") and chrom == "1":
        chrom = "MT"
    gm = None
    return Locus(
        gene=gene,
        chromosome=chrom,
        is_imprinted=bool(params.get("is_imprinted", False)),
        repeat_gene=bool(gm and gm.is_repeat_gene),
    )


async def f047_chromosome_class_gate(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    loc = _primary_locus(inputs, params)
    gm = ctx.knowledge().gene_moi(loc.gene)
    if gm and gm.is_imprinted:
        loc = loc.model_copy(update={"is_imprinted": True})
    try:
        res = await ctx.bie().chromosome_class(loc)
    except Exception as exc:
        raise FnError("E_TIER1", f"Chromosome gate failed: {type(exc).__name__}") from exc
    return {"chromosome_class": {**res.model_dump(mode="json"), "locus": loc.model_dump(mode="json")}}


async def f048_ploidy_resolver(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    cc_raw = dict_of(inputs, "chromosome_class")
    loc = Locus.model_validate(cc_raw.get("locus") or {"gene": "BRCA1", "chromosome": "1"})
    by_person: dict[str, JsonValue] = {}
    for ind in lv.get("individuals", []):
        pref = PersonRef(
            individual_id=str(ind["id"]),
            pedigree_id=str(ind.get("pedigree_id", ind["id"])),
            sex=str(ind.get("sex", "UNKNOWN")),
            karyotype=str(ind.get("karyotype", "46,XX")),
        )
        pl = await ctx.bie().ploidy(pref, loc, pref.karyotype)
        by_person[pref.individual_id] = pl.model_dump(mode="json")
    return {"ploidy": {"locus": loc.model_dump(mode="json"), "by_person": by_person}}


async def f049_mendelian_probability_calculator(
    ctx: FnContext, params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    cross = CrossSpec(
        inheritance_pattern=str(params.get("moi") or "AD"),
        mother_status=str(params.get("mother") or "CARRIER"),
        father_status=str(params.get("father") or "UNAFFECTED"),
        offspring_sex=str(params.get("sex") or "UNKNOWN"),
        age=param_float(params, "age"),
        cumulative_penetrance=param_float(params, "penetrance"),
    )
    res = await ctx.bie().mendelian(cross)
    return {"mendelian_probs": res.model_dump(mode="json")}


async def f050_moi_falsification_lattice(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    pg_raw = dict_of(inputs, "pedigree_graph")
    graph = await ctx.bie().build_pedigree(lv)
    cc_raw = dict_of(inputs, "chromosome_class")
    cc = ChromosomeClass(
        locus_class=cc_raw.get("locus_class", "AUTOSOME"),
        allowed_mois=tuple(cc_raw.get("allowed_mois", ["AD", "AR"])),
        excluded_mois=tuple(cc_raw.get("excluded_mois", [])),
    )
    pl_raw = dict_of(inputs, "ploidy")
    loc = Locus.model_validate(pl_raw.get("locus") or cc_raw.get("locus") or {"gene": "BRCA1", "chromosome": "1"})
    ploidy_map = {
        k: PloidyResult.model_validate(v) for k, v in (pl_raw.get("by_person") or {}).items() if isinstance(v, dict)
    }
    gm = ctx.knowledge().gene_moi(loc.gene)
    req = LatticeRequest(
        graph=graph,
        locus=loc,
        variant_records=tuple(lv.get("variant_records", [])),
        chromosome_class=cc,
        ploidy_by_person=ploidy_map,
        gene_prior_moi=gm.moi_priors if gm else (),
    )
    res = await ctx.bie().lattice(req)
    _ = pg_raw
    return {"lattice": res.model_dump(mode="json")}


