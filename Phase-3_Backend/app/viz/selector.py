"""Pure declarative visual selection engine implementing Part 11.2 rules."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict

from app.viz.builders import (
    VisualKindTag,
    build_hypothesis_ranking_spec,
    build_kinship_heatmap_spec,
    build_penetrance_curve_spec,
    build_pooled_bar_spec,
    build_reasoning_flow_spec,
    build_risk_bar_spec,
    build_sankey_spec,
    build_segregation_heatmap_spec,
    build_table_spec,
    build_timeline_spec,
)
from app.viz.pedigree_layout import layout_pedigree
from app.viz.specs import ChartSpec, TableColumn, VisualPlan

MAX_VISUALS_PER_ANSWER = 3

_PER_PERSON_VISUAL_TAGS: frozenset[VisualKindTag] = frozenset(
    {"pedigree", "segregation_heatmap", "kinship_heatmap", "timeline"}
)

_PRIORITY_BY_INTENT: dict[str, tuple[VisualKindTag, ...]] = {
    "T01": ("pedigree", "timeline", "comparison_table"),
    "T02": ("pedigree", "segregation_heatmap", "comparison_table"),
    "T03": ("hypothesis_ranking", "pedigree", "reasoning_flow"),
    "T04": ("hypothesis_ranking", "pedigree", "reasoning_flow"),
    "T05": ("penetrance_curve", "sankey", "risk_bar", "pedigree", "reasoning_flow"),
    "T06": ("kinship_heatmap", "pedigree", "reasoning_flow"),
    "T07": ("comparison_table", "pedigree"),
    "T08": ("pooled_bar", "timeline", "comparison_table"),
    "T09": ("comparison_table", "segregation_heatmap", "pedigree", "timeline"),
    "T10": ("pedigree", "comparison_table"),
    "T11": ("comparison_table", "reasoning_flow", "pedigree"),
    "T12": ("hypothesis_ranking", "pedigree", "reasoning_flow"),
}


class VisualSelectionDataShapes(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    individual_count: int = 0
    non_impossible_hypotheses: int = 0
    has_age_penetrance: bool = False
    multi_stage_transmission: bool = False
    variant_or_phenotype_count: int = 0
    kinship_requested: bool = False
    max_dated_events_per_person: int = 0
    risk_data_points: int = 0


def select_visual_tags(
    *,
    intent: str,
    role: str,
    data_shapes: VisualSelectionDataShapes,
    user_requested_visual: bool = False,
) -> list[VisualKindTag]:
    """Evaluate Part 11.2 table rules and return ordered candidate visual tags (<=3)."""
    selected: list[VisualKindTag] = []

    def _add(tag: VisualKindTag) -> None:
        if tag not in selected:
            selected.append(tag)

    # Row 1: Pedigree
    if intent in {"T01", "T02", "T03", "T04", "T05", "T09", "T10", "T12"} and data_shapes.individual_count >= 3:
        _add("pedigree")

    # Row 2: Hypothesis ranking
    if intent in {"T03", "T04", "T12"} and data_shapes.non_impossible_hypotheses >= 2:
        _add("hypothesis_ranking")

    # Row 3: Reasoning flow
    if intent in {"T03", "T04", "T12"} or role == "STUDENT":
        _add("reasoning_flow")

    # Row 4-6: T05 cumulative penetrance / sankey / risk bar
    if intent == "T05":
        if data_shapes.has_age_penetrance:
            _add("penetrance_curve")
        elif data_shapes.multi_stage_transmission:
            _add("sankey")
        else:
            _add("risk_bar")

    # Row 7: Segregation heatmap
    if intent in {"T02", "T09"} and data_shapes.individual_count >= 3 and data_shapes.variant_or_phenotype_count >= 2:
        _add("segregation_heatmap")

    # Row 8: Kinship heatmap
    if intent == "T06" and data_shapes.kinship_requested:
        _add("kinship_heatmap")

    # Row 9: Timeline
    if intent in {"T01", "T08", "T09"} and data_shapes.max_dated_events_per_person >= 3:
        _add("timeline")

    # Row 10: Grouped/stacked pooled bar
    if intent == "T08":
        _add("pooled_bar")

    # Row 11: Side-by-side comparison table
    if intent == "T09":
        _add("comparison_table")

    # Row 12: User explicitly requested a visual (F090 best-fit fallback)
    if user_requested_visual and not selected:
        if data_shapes.individual_count >= 3 and role != "RESEARCHER":
            _add("pedigree")
        else:
            _add("comparison_table")

    # Role restriction: RESEARCHER NEVER receives per-person visuals (Part 11.2)
    if role == "RESEARCHER":
        selected = [tag for tag in selected if tag not in _PER_PERSON_VISUAL_TAGS]
        if not selected:
            if intent == "T08":
                selected = ["pooled_bar"]
            elif intent == "T05" and data_shapes.has_age_penetrance:
                selected = ["penetrance_curve"]
            else:
                selected = ["comparison_table"]

    # Sort deterministically by intent priority so `visuals[0]` is primary, cap at 3
    prio = _PRIORITY_BY_INTENT.get(intent, ())
    prio_rank = {tag: idx for idx, tag in enumerate(prio)}
    selected.sort(key=lambda tag: prio_rank.get(tag, 99))
    return selected[:MAX_VISUALS_PER_ANSWER]


def select_visuals(
    *,
    intent: str,
    role: str,
    data_shapes: VisualSelectionDataShapes,
    entities: dict[str, Any] | None = None,
    preferences: dict[str, Any] | None = None,
    payload: dict[str, Any] | None = None,
    artifact_hashes: list[str] | None = None,
) -> VisualPlan:
    """Select and build validated declarative ChartSpecs (<=3, single primary, Part 11.1-11.6)."""
    _ = entities
    prefs = preferences or {}
    data = payload or {}
    user_requested = bool(prefs.get("want_visual", False))
    simplified = role == "PATIENT_MEDIATED"

    tags = select_visual_tags(
        intent=intent,
        role=role,
        data_shapes=data_shapes,
        user_requested_visual=user_requested,
    )
    if not tags:
        return VisualPlan(visuals=[], primary_id=None)

    raw_specs: list[ChartSpec] = []
    hashes = artifact_hashes or []

    for tag in tags:
        spec: ChartSpec
        if tag == "pedigree":
            ledger = dict(data.get("ledger") or {"individuals": [], "genomic_edges": []})
            spec = layout_pedigree(
                ledger,
                simplified=simplified,
                role_visibility=["CLINICIAN", "STUDENT", "PATIENT_MEDIATED"],
                artifact_hashes=hashes,
            )
        elif tag == "hypothesis_ranking":
            hyps = list(data.get("hypotheses") or [])
            spec = build_hypothesis_ranking_spec(hyps, artifact_hashes=hashes)
        elif tag == "reasoning_flow":
            steps = list(data.get("reasoning_steps") or [])
            spec = build_reasoning_flow_spec(steps, simplified=simplified, artifact_hashes=hashes)
        elif tag == "penetrance_curve":
            pts = list(data.get("penetrance_points") or [])
            subj_age = data.get("subject_age")
            spec = build_penetrance_curve_spec(
                pts,
                subject_age=float(subj_age) if isinstance(subj_age, (int, float)) else None,
                artifact_hashes=hashes,
            )
        elif tag == "sankey":
            flows = list(data.get("sankey_flows") or [])
            spec = build_sankey_spec(flows, artifact_hashes=hashes)
        elif tag == "risk_bar":
            risks = list(data.get("risk_items") or [])
            spec = build_risk_bar_spec(risks, artifact_hashes=hashes)
        elif tag == "segregation_heatmap":
            seg = dict(data.get("segregation") or {})
            spec = build_segregation_heatmap_spec(
                list(seg.get("individuals") or []),
                list(seg.get("markers") or []),
                list(seg.get("matrix") or []),
                artifact_hashes=hashes,
            )
        elif tag == "kinship_heatmap":
            km = dict(data.get("kinship") or {})
            spec = build_kinship_heatmap_spec(
                list(km.get("labels") or []),
                list(km.get("numeric") or []),
                list(km.get("fractions") or []),
                artifact_hashes=hashes,
            )
        elif tag == "timeline":
            evs = list(data.get("timeline_events") or [])
            spec = build_timeline_spec(evs, artifact_hashes=hashes)
        elif tag == "pooled_bar":
            cnts = [(str(k), int(v)) for k, v in (data.get("pooled_counts") or [])]
            spec = build_pooled_bar_spec(cnts, artifact_hashes=hashes)
        else:  # comparison_table
            cmp_cols_raw = list(data.get("table_columns") or [])
            cols = [
                TableColumn(**c) if isinstance(c, dict) else c
                for c in (cmp_cols_raw or [{"key": "item", "label": "Item", "type": "string"}])
            ]
            rows = list(data.get("table_rows") or [])
            spec = build_table_spec(
                visual_id="comparison-table",
                title=str(data.get("table_title") or "Structured Comparison Table"),
                columns=cols,
                rows=rows,
                function_ids=["F071"] if intent == "T09" else ["F090"],
                artifact_hashes=hashes,
            )
        raw_specs.append(spec)

    final_specs = [
        s.model_copy(update={"primary": idx == 0}) for idx, s in enumerate(raw_specs[:MAX_VISUALS_PER_ANSWER])
    ]
    return VisualPlan(visuals=final_specs, primary_id=final_specs[0].id if final_specs else None)
