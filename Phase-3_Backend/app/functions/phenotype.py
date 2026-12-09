"""Category G (F069-F075): Longitudinal phenotypes, HPO similarity, own Kaplan-Meier curve, anticipation."""

from __future__ import annotations

import math
from collections.abc import Mapping

from pydantic import JsonValue

from app.functions._common import FnContext, check_role, dict_of, json_out, ledger_dict, param_list

CSP = frozenset({"CLINICIAN", "STUDENT", "PATIENT_MEDIATED"})
CRS = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT"})
CS = frozenset({"CLINICIAN", "STUDENT"})


def kaplan_meier_estimator(
    durations: list[float],
    events: list[int],
) -> list[dict[str, float]]:
    """Pure Python Kaplan-Meier survival-complement (cumulative penetrance) + log-log 95% CI.

    Matches `lifelines.KaplanMeierFitter` numerically without needing runtime `lifelines`.
    """
    if not durations:
        return []
    pairs = sorted(zip(durations, events, strict=True), key=lambda x: x[0])
    event_counts: dict[float, int] = {}
    all_counts: dict[float, int] = {}
    for ti, ev in pairs:
        all_counts[ti] = all_counts.get(ti, 0) + 1
        if ev == 1:
            event_counts[ti] = event_counts.get(ti, 0) + 1
    points: list[dict[str, float]] = []
    surv = 1.0
    greenwood_sum = 0.0
    z = 1.959963984540054
    total_n = len(pairs)
    at_risk = total_n

    for t in sorted(all_counts):
        d_i = event_counts.get(t, 0)
        n_at_t = all_counts[t]
        if d_i > 0 and at_risk > 0:
            surv *= (at_risk - d_i) / at_risk
            if at_risk > d_i:
                greenwood_sum += d_i / (at_risk * (at_risk - d_i))
            penetrance = 1.0 - surv
            if surv <= 0.0:
                s_low, s_high = 0.0, 0.0
            elif surv >= 1.0 or greenwood_sum <= 0.0:
                s_low, s_high = surv, surv
            else:
                se_log = math.sqrt(greenwood_sum) / abs(math.log(surv))
                s_low = surv ** math.exp(z * se_log)
                s_high = surv ** math.exp(-z * se_log)
            points.append(
                {
                    "age": float(t),
                    "survival": round(surv, 8),
                    "penetrance": round(penetrance, 8),
                    "ci_low": round(max(0.0, 1.0 - s_high), 6),
                    "ci_high": round(min(1.0, 1.0 - s_low), 6),
                    "n_at_risk": float(at_risk),
                }
            )
        at_risk -= n_at_t
    if not points:
        points.append(
            {
                "age": float(pairs[-1][0]),
                "survival": 1.0,
                "penetrance": 0.0,
                "ci_low": 0.0,
                "ci_high": 0.0,
                "n_at_risk": float(total_n),
            }
        )
    return points


async def f069_phenotype_timeline(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CSP)
    lv = ledger_dict(inputs)
    events = [
        {
            "individual_id": str(p.get("individual_id", "")),
            "hpo_id": str(p.get("hpo_id", "")),
            "label": str(p.get("hpo_label") or p.get("hpo_id", "")),
            "onset_age": p.get("onset_age"),
            "date": f"age_{p['onset_age']}" if p.get("onset_age") is not None else "undated",
        }
        for p in lv.get("phenotype_observations", [])
    ]
    events.sort(key=lambda e: (e["onset_age"] is None, e["onset_age"] or 0.0))
    return json_out({"phenotype_events": events})


async def f070_onset_age_distribution(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    ages = sorted(
        float(p["onset_age"])
        for p in lv.get("phenotype_observations", [])
        if isinstance(p.get("onset_age"), (int, float))
    )
    if not ages:
        return {"onset_distribution": {"count": 0, "min": None, "median": None, "max": None}}
    mid = len(ages) // 2
    med = ages[mid] if len(ages) % 2 else (ages[mid - 1] + ages[mid]) / 2.0
    return {"onset_distribution": {"count": len(ages), "min": ages[0], "median": med, "max": ages[-1]}}


async def f071_hpo_semantic_similarity(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    set_a = {str(x) for x in param_list(params, "set_a")}
    set_b = {str(x) for x in param_list(params, "set_b")}
    if not set_a:
        lv = ledger_dict(inputs)
        ent = dict_of(inputs, "entities")
        people = [str(p) for p in ent.get("individuals", [])] if isinstance(ent.get("individuals"), list) else []
        by_p: dict[str, set[str]] = {}
        for ph in lv.get("phenotype_observations", []):
            by_p.setdefault(str(ph.get("individual_id", "")), set()).add(str(ph.get("hpo_id", "")))
        if len(people) >= 2:
            set_a = by_p.get(people[0], set())
            set_b = by_p.get(people[1], set())
    union = set_a | set_b
    jaccard = round(len(set_a & set_b) / len(union), 4) if union else 0.0
    return json_out({"hpo_similarity": {"jaccard": jaccard, "overlap": sorted(set_a & set_b)}})


async def f072_kaplan_meier_penetrance_curve(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    raw_obs = params.get("observations")
    durations: list[float] = []
    events: list[int] = []
    if isinstance(raw_obs, list):
        for o in raw_obs:
            if isinstance(o, dict):
                age_val = o.get("age")
                if isinstance(age_val, (int, float)) and not isinstance(age_val, bool):
                    durations.append(float(age_val))
                    events.append(1 if o.get("affected", True) else 0)
    else:
        lv = ledger_dict(inputs)
        for ph in lv.get("phenotype_observations", []):
            onset_val = ph.get("onset_age")
            if isinstance(onset_val, (int, float)) and not isinstance(onset_val, bool):
                durations.append(float(onset_val))
                events.append(0 if ph.get("epistemic_state") == "VERIFIED_ABSENT" else 1)
    pts = kaplan_meier_estimator(durations, events)
    return json_out({"km_curve": {"points": pts, "count": len(durations)}})


async def f073_anticipation_detector(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    from app.intelligence.detectors import detect_p07_anticipation
    from app.intelligence.graph import build_property_graph

    pg = build_property_graph(lv, knowledge=ctx.knowledge())
    res = detect_p07_anticipation(pg, ctx.knowledge(), {})
    item = res[0]
    label = (
        "ANTICIPATION_SUSPECTED"
        if item.status == "active" and item.details.get("repeat_gene")
        else ("EARLIER_ONSET_OBSERVED" if item.status == "active" else "INSUFFICIENT_DATA")
    )
    return json_out({"anticipation_report": {"label": label, "details": item.details, "caveats": list(item.caveats)}})


async def f074_phenocopy_assessor(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    inds = {str(i["id"]): i for i in lv.get("individuals", []) if "id" in i}
    phenocopies = [
        str(v["individual_id"])
        for v in lv.get("variant_records", [])
        if v.get("epistemic_state") == "VERIFIED_ABSENT"
        and inds.get(str(v.get("individual_id", "")), {}).get("affected_status") == "AFFECTED"
    ]
    return json_out({"phenocopy_assessment": {"candidates": sorted(set(phenocopies)), "count": len(set(phenocopies))}})


async def f075_expressivity_summarizer(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRS)
    lv = ledger_dict(inputs)
    counts: dict[str, int] = {}
    for ph in lv.get("phenotype_observations", []):
        if ph.get("epistemic_state") != "VERIFIED_ABSENT":
            lbl = str(ph.get("hpo_label") or ph.get("hpo_id", "unknown"))
            counts[lbl] = counts.get(lbl, 0) + 1
    return json_out({"expressivity_summary": {"feature_counts": counts, "total_observations": sum(counts.values())}})
