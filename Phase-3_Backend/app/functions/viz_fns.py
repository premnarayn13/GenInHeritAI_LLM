"""Category J (F090-F098): Visual chart selector & declarative spec builders (Part 11)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import JsonValue

from app.functions._common import FnContext, check_role, dict_of, ledger_dict
from app.viz.builders import (
    build_hypothesis_ranking_spec,
    build_kinship_heatmap_spec,
    build_penetrance_curve_spec,
    build_pooled_bar_spec,
    build_reasoning_flow_spec,
    build_risk_bar_spec,
    build_sankey_spec,
    build_segregation_heatmap_spec,
    build_timeline_spec,
)
from app.viz.pedigree_layout import layout_pedigree
from app.viz.selector import VisualSelectionDataShapes, select_visual_tags

CRSP = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT", "PATIENT_MEDIATED"})
CRS = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT"})
CS = frozenset({"CLINICIAN", "STUDENT"})
CSP = frozenset({"CLINICIAN", "STUDENT", "PATIENT_MEDIATED"})


async def f090_select_chart_type(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    lv = ledger_dict(inputs)
    intent_str = str(dict_of(inputs, "intent").get("label") or "T01")
    hyps = dict_of(inputs, "lattice").get("hypotheses") or []
    non_imp = sum(1 for h in hyps if isinstance(h, dict) and h.get("status") != "IMPOSSIBLE")
    phenos = list(lv.get("phenotype_observations", []))
    vars_l = list(lv.get("variant_records", []))
    shapes = VisualSelectionDataShapes(
        individual_count=len(lv.get("individuals", [])),
        non_impossible_hypotheses=non_imp,
        has_age_penetrance=bool(inputs.get("km_curve")),
        variant_or_phenotype_count=len(vars_l) + len(phenos),
        kinship_requested=bool(params.get("kinship_requested", False) or inputs.get("kinship_matrix")),
        max_dated_events_per_person=sum(1 for p in phenos if p.get("onset_age") is not None),
    )
    tags = select_visual_tags(
        intent=intent_str,
        role=ctx.role,
        data_shapes=shapes,
        user_requested_visual=bool(params.get("want_visual", False)),
    )
    return {"chart_plan": {"selected_tags": list(tags), "intent": intent_str, "role": ctx.role}}


async def f091_render_pedigree_dag(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    lv = ledger_dict(inputs)
    spec = layout_pedigree(lv, simplified=(ctx.role == "PATIENT_MEDIATED"))
    return {"visual_pedigree": spec.model_dump(mode="json", by_alias=True)}


async def f092_render_penetrance_curve(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    km = dict_of(inputs, "km_curve")
    pts = list(km.get("points") or [])
    subj = params.get("age")
    spec = build_penetrance_curve_spec(
        pts,
        subject_age=float(subj) if isinstance(subj, (int, float)) else None,
    )
    return {"visual_penetrance": spec.model_dump(mode="json")}


async def f093_render_recurrence_chart(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    rec = dict_of(inputs, "recurrence")
    if params.get("mode") == "sankey" and isinstance(params.get("flows"), list):
        spec = build_sankey_spec(list(params["flows"]))  # type: ignore[arg-type]
    elif inputs.get("carrier_aggregates") or inputs.get("gene_aggregates"):
        agg = dict_of(inputs, "gene_aggregates") or dict_of(inputs, "carrier_aggregates")
        raw_counts = agg.get("counts_by_gene") or agg.get("counts_by_generation") or {}
        items = [(str(k), int(v)) for k, v in raw_counts.items()] if isinstance(raw_counts, dict) else []
        spec = build_pooled_bar_spec(items)
    else:
        pt = float(rec.get("point_estimate", 0.25)) if rec else 0.25
        risk_items = [
            {
                "label": "Estimated Recurrence",
                "fraction": str(rec.get("fraction") or "1/4"),
                "point": pt,
                "low": float(rec.get("lower_bound", pt)),
                "high": float(rec.get("upper_bound", pt)),
            }
        ]
        spec = build_risk_bar_spec(risk_items)
    return {"visual_recurrence": spec.model_dump(mode="json")}


async def f094_render_segregation_heatmap(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    ind_ids = [str(i["id"]) for i in lv.get("individuals", []) if "id" in i]
    markers: list[str] = sorted({str(v.get("gene_symbol", "VAR")) for v in lv.get("variant_records", [])})
    state_by: dict[tuple[str, str], str] = {
        (str(v["individual_id"]), str(v.get("gene_symbol", "VAR"))): str(v.get("epistemic_state", "STRICT_UNKNOWN"))
        for v in lv.get("variant_records", [])
        if "individual_id" in v
    }
    mat = [[state_by.get((iid, m), "STRICT_UNKNOWN") for m in markers] for iid in ind_ids]
    spec = build_segregation_heatmap_spec(ind_ids, markers, mat)
    return {"visual_segregation": spec.model_dump(mode="json")}


async def f095_render_kinship_heatmap(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    km = dict_of(inputs, "kinship_matrix")
    mat_dict = km.get("matrix") or {}
    frac_dict = km.get("fractions") or {}
    labels = sorted(mat_dict) if isinstance(mat_dict, dict) else []
    num_mat = [[float(mat_dict[a].get(b, 0.0)) for b in labels] for a in labels]
    fr_mat = [[str(frac_dict.get(a, {}).get(b, "0")) for b in labels] for a in labels]
    spec = build_kinship_heatmap_spec(labels, num_mat, fr_mat)
    return {"visual_kinship": spec.model_dump(mode="json")}


async def f096_render_timeline(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    raw = inputs.get("phenotype_events")
    evs: list[dict[str, Any]] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                evs.append(
                    {
                        "date": str(item.get("date", "undated")),
                        "entity": str(item.get("individual_id", "person")),
                        "event": str(item.get("label") or item.get("hpo_id", "event")),
                    }
                )
    spec = build_timeline_spec(evs)
    return {"visual_timeline": spec.model_dump(mode="json")}


async def f097_render_hypothesis_lattice(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    hyps = list(dict_of(inputs, "lattice").get("hypotheses") or [])
    spec = build_hypothesis_ranking_spec(hyps)
    return {"visual_lattice": spec.model_dump(mode="json")}


async def f098_render_reasoning_flow(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lat = dict_of(inputs, "lattice")
    steps: list[dict[str, Any]] = [
        {"stage": "understand", "title": f"Intent {dict_of(inputs, 'intent').get('label', 'T01')}"},
        {"stage": "evidence", "title": f"Ledger v{ctx.ledger_version}"},
    ]
    if lat.get("top_hypothesis"):
        steps.append({"stage": "hypothesis", "title": f"Top candidate: {lat['top_hypothesis']}"})
    spec = build_reasoning_flow_spec(steps, simplified=(ctx.role == "PATIENT_MEDIATED"))
    return {"visual_flow": spec.model_dump(mode="json")}
