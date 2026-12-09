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


async def f051_genotype_peeling(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    graph = await ctx.bie().build_pedigree(lv)
    from app.clients.models import LatticeResult

    lat_raw = dict_of(inputs, "lattice")
    lat = LatticeResult.model_validate(lat_raw)
    req = PeelRequest(
        graph=graph,
        lattice=lat,
        variant_records=tuple(lv.get("variant_records", [])),
    )
    peel = await ctx.bie().peel(req)
    return {"posteriors": peel.model_dump(mode="json")}


async def f052_obligate_carrier_finder(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    graph = await ctx.bie().build_pedigree(lv)
    from app.clients.models import LatticeResult

    lat = LatticeResult.model_validate(dict_of(inputs, "lattice"))
    peel = await ctx.bie().peel(
        PeelRequest(graph=graph, lattice=lat, variant_records=tuple(lv.get("variant_records", [])))
    )
    return {
        "obligate_sets": {
            "obligate_carriers": list(peel.obligate_carriers),
            "obligate_non_carriers": list(peel.obligate_non_carriers),
        }
    }


async def f053_penetrance_age_conditioner(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    post = dict_of(inputs, "posteriors")
    raw_age = params.get("age", 35.0)
    age = float(raw_age) if isinstance(raw_age, (int, float)) else 35.0
    curve = ctx.knowledge().penetrance(str(params.get("gene") or "BRCA1"), str(params.get("disease") or ""))
    cum_pen = 0.5
    if curve and curve.age_points:
        cum_pen = curve.cumulative_penetrance[-1]
        for pt, val in zip(curve.age_points, curve.cumulative_penetrance, strict=True):
            if age <= pt:
                cum_pen = val
                break
    adjusted: list[dict[str, JsonValue]] = []
    for item in post.get("posteriors", []):
        if isinstance(item, dict):
            prior_carrier = float(item.get("exact", 0.5))
            # Bayes conditioning for asymptomatic at age `age`: P(G|unaffected at age) = p*(1-pen)/(p*(1-pen)+(1-p))
            denom = prior_carrier * (1.0 - cum_pen) + (1.0 - prior_carrier)
            adj = (prior_carrier * (1.0 - cum_pen)) / denom if denom > 0 else prior_carrier
            adjusted.append({**item, "age_conditioned_exact": round(adj, 6), "penetrance_at_age": cum_pen})
    return json_out({"penetrance_adjusted": {"age": age, "penetrance_at_age": cum_pen, "posteriors": adjusted}})


async def f054_de_novo_gate_check(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    vars_by_ind = {str(v["individual_id"]): v for v in lv.get("variant_records", []) if "individual_id" in v}
    mothers: dict[str, str] = {}
    fathers: dict[str, str] = {}
    for e in lv.get("genomic_edges", []):
        if e.get("edge_type") == "NUCLEAR_MOTHER":
            mothers[str(e["child_id"])] = str(e["parent_id"])
        elif e.get("edge_type") == "NUCLEAR_FATHER":
            fathers[str(e["child_id"])] = str(e["parent_id"])

    target = next((str(i["id"]) for i in lv.get("individuals", []) if i.get("is_proband")), "")
    if not target and lv.get("individuals"):
        target = str(lv["individuals"][0]["id"])
    m_id, f_id = mothers.get(target), fathers.get(target)
    child_v = vars_by_ind.get(target, {})
    trio = TrioRecord(
        child_id=target or "proband",
        mother_id=m_id,
        father_id=f_id,
        child_zygosity=str(child_v.get("zygosity", "HET")),
        mother_state=str(vars_by_ind.get(m_id or "", {}).get("epistemic_state", "STRICT_UNKNOWN")),
        father_state=str(vars_by_ind.get(f_id or "", {}).get("epistemic_state", "STRICT_UNKNOWN")),
    )
    res = await ctx.bie().de_novo_gates(trio)
    return {"de_novo_gates": res.model_dump(mode="json")}


async def f055_mosaicism_assessor(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    vaf_raw = params.get("vaf")
    vaf = float(vaf_raw) if isinstance(vaf_raw, (int, float)) else 0.5
    somatic = vaf < 0.35
    return {
        "mosaicism_assessment": {
            "vaf": vaf,
            "somatic_mosaic_candidate": somatic,
            "germline_mosaic_recurrence_floor": 0.01,
            "note": "Low-VAF mosaicism or parental germline mosaicism considered",
        }
    }


async def f056_upd_imprinting_assessor(
    ctx: FnContext, params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    po = str(params.get("parent_of_origin") or "UNKNOWN")
    return {
        "upd_imprinting": {
            "parent_of_origin": po,
            "imprinting_hypotheses": ["MATERNAL_UPD", "PATERNAL_UPD", "IMPRINTING_DEFECT"],
            "note": "Evaluate methylation and SNP-array isodisomy if apparent single-parent transmission",
        }
    }


async def f057_mitochondrial_heteroplasmy_module(
    ctx: FnContext, params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    het_raw = params.get("heteroplasmy")
    het = float(het_raw) if isinstance(het_raw, (int, float)) else 0.5
    return {
        "mt_heteroplasmy": {
            "heteroplasmy": het,
            "transmission_mode": "MATERNAL_ONLY",
            "paternal_transmission_risk": 0.0,
            "maternal_offspring_bottleneck_note": (
                "Maternal bottleneck leads to wide variable heteroplasmy in offspring"
            ),
        }
    }


async def f058_compound_het_phase_resolver(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    mothers: dict[str, str] = {}
    fathers: dict[str, str] = {}
    for e in lv.get("genomic_edges", []):
        if e.get("edge_type") == "NUCLEAR_MOTHER":
            mothers[str(e["child_id"])] = str(e["parent_id"])
        elif e.get("edge_type") == "NUCLEAR_FATHER":
            fathers[str(e["child_id"])] = str(e["parent_id"])
    proband = next((str(i["id"]) for i in lv.get("individuals", []) if i.get("is_proband")), "")
    by_ind: dict[str, list[dict[str, Any]]] = {}
    for v in lv.get("variant_records", []):
        by_ind.setdefault(str(v.get("individual_id", "")), []).append(v)

    proband_vars = by_ind.get(proband, [])
    m_present = {
        v.get("hgvs_c")
        for v in by_ind.get(mothers.get(proband, ""), [])
        if v.get("epistemic_state") == "VERIFIED_PRESENT"
    }
    f_present = {
        v.get("hgvs_c")
        for v in by_ind.get(fathers.get(proband, ""), [])
        if v.get("epistemic_state") == "VERIFIED_PRESENT"
    }
    v_names = {v.get("hgvs_c") for v in proband_vars if v.get("epistemic_state") == "VERIFIED_PRESENT"}
    status = (
        "CONFIRMED_TRANS"
        if len(v_names) >= 2
        and (v_names & m_present)
        and (v_names & f_present)
        and (v_names & m_present) != (v_names & f_present)
        else "PHASE_UNKNOWN"
    )
    return {"compound_het_phase": {"phase_status": status, "variant_count": len(v_names)}}


async def f059_cnv_apparent_homozygosity_check(
    ctx: FnContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    return {
        "apparent_homozygosity": {
            "differential_ranking": ["MATERNAL_OR_PATERNAL_DELETION_CNV", "UNIPARENTAL_ISODISOMY", "NON_PATERNITY"],
            "requires_cnv_capable_assay": True,
        }
    }


async def f060_recurrence_risk_calculator(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    from app.clients.models import LatticeResult, PeelResult

    post_raw = dict_of(inputs, "posteriors")
    lat_raw = dict_of(inputs, "lattice")
    peel = PeelResult.model_validate(post_raw)
    lat = LatticeResult.model_validate(lat_raw)
    pl_raw = dict_of(inputs, "ploidy")
    cc_raw = dict_of(inputs, "chromosome_class")
    couple_param = params.get("couple")
    couple = (
        (str(couple_param[0]), str(couple_param[1]))
        if isinstance(couple_param, list) and len(couple_param) == 2
        else ("P1", "P2")
    )
    req = RecurrenceRequest(
        couple=couple,
        lattice=lat,
        posteriors=peel,
        ploidy_class=str(cc_raw.get("locus_class") or pl_raw.get("locus_class") or "AUTOSOME"),
    )
    res = await ctx.bie().recurrence(req)
    return {"recurrence": res.model_dump(mode="json")}
