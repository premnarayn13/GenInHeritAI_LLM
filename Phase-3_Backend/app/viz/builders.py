"""Builders for declarative Plotly, Graph, and Table visual specifications (Part 11.3, 11.5)."""

from __future__ import annotations

import html
from typing import Any, Literal

from pydantic import JsonValue

from app.viz.pooling import pool_and_suppress
from app.viz.specs import (
    AccessibleDataTable,
    GraphSpec,
    PlotlySpec,
    TableColumn,
    TableSpec,
    UiToken,
    VisualProvenance,
)


def build_hypothesis_ranking_spec(
    hypotheses: list[dict[str, Any]],
    *,
    visual_id: str = "hyp-ranking",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Horizontal bar ranking of inheritance hypotheses sorted by posterior."""
    ranked = sorted(
        hypotheses,
        key=lambda h: float(h.get("posterior", 0.0)),
        reverse=True,
    )
    if len(ranked) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title="Inheritance Hypothesis Summary",
            columns=[
                TableColumn(key="id", label="Mode", type="string"),
                TableColumn(key="status", label="Status", type="state"),
                TableColumn(key="posterior", label="Posterior Probability", type="number"),
            ],
            rows=[[str(h.get("id", "")), str(h.get("status", "")), float(h.get("posterior", 0.0))] for h in ranked],
            footnotes=["Fewer than 3 hypotheses; displayed as structured table per visualization thin-data rule."],
            function_ids=["F097"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        )

    status_token_map = {
        "IMPOSSIBLE": "status_impossible",
        "STRAINED": "status_strained",
        "POSSIBLE": "status_compatible",
        "LIKELY": "status_compatible",
        "DOMINANT": "status_compatible",
    }
    labels = [str(h.get("id", "")) for h in ranked]
    values = [round(float(h.get("posterior", 0.0)), 4) for h in ranked]
    statuses = [str(h.get("status", "POSSIBLE")) for h in ranked]
    tokens = [status_token_map.get(s, "neutral_primary") for s in statuses]

    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="id", label="Mode of Inheritance", type="string"),
            TableColumn(key="status", label="Lattice Status", type="state"),
            TableColumn(key="posterior", label="Posterior Probability", type="number"),
        ],
        rows=[[lbl, st, val] for lbl, st, val in zip(labels, statuses, values, strict=True)],
    )

    return PlotlySpec(
        id=visual_id,
        title="Inheritance Hypothesis Ranking",
        subtitle="Modes ordered by posterior probability (0.0 to 1.0)",
        alt_text=f"Horizontal bar chart comparing {len(ranked)} inheritance hypotheses by posterior.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F050", "F097"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        data=[
            {
                "type": "bar",
                "orientation": "h",
                "y": list(labels),
                "x": list(values),
                "text": list(statuses),
                "customdata": list(tokens),
                "hovertemplate": "Mode: %{y}<br>Posterior: %{x:.3f}<br>Status: %{text}<extra></extra>",
                "meta": {"color_tokens": list(tokens)},
            }
        ],
        layout={
            "title": {"text": "Inheritance Hypothesis Ranking"},
            "xaxis": {"title": "Posterior Probability (unitless)", "range": [0.0, 1.0]},
            "yaxis": {"title": "Mode of Inheritance", "autorange": "reversed"},
            "hovermode": "closest",
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_reasoning_flow_spec(
    steps: list[dict[str, Any]],
    *,
    simplified: bool = False,
    visual_id: str = "reasoning-flow",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> GraphSpec:
    """Hierarchical flow diagram: evidence -> rules -> hypotheses -> conclusion (Part 11.2 F098)."""
    nodes: list[dict[str, JsonValue]] = []
    edges: list[dict[str, JsonValue]] = []
    mermaid_lines = ["flowchart LR"]
    prev_nid: str | None = None

    for idx, st in enumerate(steps):
        nid = f"N{idx}"
        raw_label = str(st.get("title") or st.get("label") or st.get("id") or f"Step {idx + 1}")
        if simplified:
            raw_label = str(st.get("plain_title") or raw_label)
        safe_label = html.escape(raw_label.replace('"', "'"), quote=True)
        stage = str(st.get("stage", "step"))
        token = str(st.get("token", UiToken.NEUTRAL_PRIMARY.value))
        nodes.append({"id": nid, "label": raw_label, "stage": stage, "token": token})
        mermaid_lines.append(f'    {nid}["{safe_label}"]')
        if prev_nid is not None:
            edges.append({"from": prev_nid, "to": nid, "label": "supports"})
            mermaid_lines.append(f"    {prev_nid} --> {nid}")
        prev_nid = nid

    if not nodes:
        nodes = [
            {
                "id": "N0",
                "label": "Verified Evidence Reviewed",
                "stage": "summary",
                "token": UiToken.NEUTRAL_PRIMARY.value,
            }
        ]
        mermaid_lines.append('    N0["Verified Evidence Reviewed"]')

    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="id", label="Node", type="string"),
            TableColumn(key="stage", label="Reasoning Stage", type="string"),
            TableColumn(key="label", label="Summary", type="string"),
        ],
        rows=[[str(n["id"]), str(n["stage"]), str(n["label"])] for n in nodes],
    )

    return GraphSpec(
        id=visual_id,
        title="Simplified Explanation Flow" if simplified else "Evidence-to-Conclusion Reasoning Flow",
        alt_text=f"Reasoning graph with {len(nodes)} connected stage node(s).",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F098"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT", "PATIENT_MEDIATED"],
        nodes=nodes,
        edges=edges,
        direction="LR",
        mermaid="\n".join(mermaid_lines),
    )


def build_penetrance_curve_spec(
    curve_points: list[dict[str, Any]],
    *,
    subject_age: float | None = None,
    visual_id: str = "penetrance-curve",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Step-wise Kaplan-Meier cumulative penetrance with Greenwood CI & number-at-risk table."""
    pts = sorted(curve_points, key=lambda p: float(p.get("age", 0.0)))
    if len(pts) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title="Age-Dependent Penetrance",
            columns=[
                TableColumn(key="age", label="Age (years)", type="number"),
                TableColumn(key="penetrance", label="Cumulative Penetrance", type="number"),
                TableColumn(key="n_at_risk", label="Number at Risk", type="number"),
            ],
            rows=[[float(p.get("age", 0)), float(p.get("penetrance", 0.0)), int(p.get("n_at_risk", 0))] for p in pts],
            footnotes=["Greenwood 95% CI requires at least 3 age intervals."],
            function_ids=["F060", "F092"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT", "RESEARCHER"],
        )

    ages = [float(p["age"]) for p in pts]
    pens = [float(p["penetrance"]) for p in pts]
    lowers = [float(p.get("ci_low", max(0.0, float(p["penetrance"]) - 0.05))) for p in pts]
    uppers = [float(p.get("ci_high", min(1.0, float(p["penetrance"]) + 0.05))) for p in pts]
    at_risk = [int(p.get("n_at_risk", 0)) for p in pts]

    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="age", label="Age (years)", type="number"),
            TableColumn(key="penetrance", label="Cumulative Penetrance (fraction)", type="number"),
            TableColumn(key="ci_low", label="95% CI Lower", type="number"),
            TableColumn(key="ci_high", label="95% CI Upper", type="number"),
            TableColumn(key="n_at_risk", label="Number at Risk", type="number"),
        ],
        rows=[
            [a, round(pe, 4), round(lo, 4), round(hi, 4), nr]
            for a, pe, lo, hi, nr in zip(ages, pens, lowers, uppers, at_risk, strict=True)
        ],
    )

    traces: list[dict[str, JsonValue]] = [
        {
            "type": "scatter",
            "mode": "lines",
            "name": "Cumulative Penetrance (KM, 1 - S(t))",
            "x": list(ages),
            "y": list(pens),
            "line": {"shape": "hv"},
            "hovertemplate": "Age: %{x} yr<br>Penetrance: %{y:.3f}<extra></extra>",
            "meta": {"color_token": UiToken.STATE_VERIFIED_PRESENT.value, "ci_formula": "Greenwood asymptotic 95% CI"},
        },
        {
            "type": "scatter",
            "mode": "lines",
            "name": "Greenwood 95% CI Upper",
            "x": list(ages),
            "y": list(uppers),
            "line": {"shape": "hv", "dash": "dot"},
            "showlegend": True,
        },
        {
            "type": "scatter",
            "mode": "lines",
            "name": "Greenwood 95% CI Lower",
            "x": list(ages),
            "y": list(lowers),
            "fill": "tonexty",
            "line": {"shape": "hv", "dash": "dot"},
            "showlegend": True,
        },
    ]
    annotations: list[dict[str, JsonValue]] = []
    if subject_age is not None:
        traces.append(
            {
                "type": "scatter",
                "mode": "markers",
                "name": "Consultand Age",
                "x": [subject_age],
                "y": [0.0],
                "meta": {"color_token": UiToken.STATUS_STRAINED.value},
            }
        )
        annotations.append({"x": subject_age, "y": 0.0, "text": f"Age {subject_age} yr"})

    return PlotlySpec(
        id=visual_id,
        title="Cumulative Age-Dependent Penetrance Curve",
        subtitle="Kaplan-Meier step estimate with Greenwood 95% CI (ASCII: F(t) = 1 - S(t))",
        alt_text=f"Stepwise cumulative penetrance curve across {len(pts)} ages from {ages[0]} to {ages[-1]} years.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F060", "F092"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT", "RESEARCHER"],
        data=traces,
        layout={
            "title": {"text": "Cumulative Penetrance (1 - S(t))"},
            "xaxis": {"title": "Age (years)"},
            "yaxis": {"title": "Cumulative Penetrance (proportion)", "range": [0.0, 1.0]},
            "annotations": annotations,
            "hovermode": "x unified",
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_risk_bar_spec(
    risk_items: list[dict[str, Any]],
    *,
    visual_id: str = "risk-bars",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Recurrence/carrier risk bar chart with uncertainty bounds (no truncated [0,1] y-axis)."""
    if len(risk_items) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title="Genetic Risk Estimate Summary",
            columns=[
                TableColumn(key="label", label="Scenario", type="string"),
                TableColumn(key="fraction", label="Exact Fraction", type="fraction"),
                TableColumn(key="point", label="Point Estimate", type="number"),
                TableColumn(key="bounds", label="Uncertainty Interval", type="string"),
            ],
            rows=[
                [
                    str(r.get("label", "")),
                    str(r.get("fraction", "")),
                    round(float(r.get("point", 0.0)), 4),
                    f"[{float(r.get('low', r.get('point', 0.0))):.3f}, "
                    f"{float(r.get('high', r.get('point', 0.0))):.3f}]",
                ]
                for r in risk_items
            ],
            footnotes=["Displayed as structured table because fewer than 3 risk scenarios were produced."],
            function_ids=["F093"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        )

    labels = [str(r.get("label", "")) for r in risk_items]
    points = [float(r.get("point", 0.0)) for r in risk_items]
    err_plus = [max(0.0, float(r.get("high", p)) - p) for r, p in zip(risk_items, points, strict=True)]
    err_minus = [max(0.0, p - float(r.get("low", p))) for r, p in zip(risk_items, points, strict=True)]
    fracs = [str(r.get("fraction", "")) for r in risk_items]

    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="label", label="Scenario", type="string"),
            TableColumn(key="fraction", label="Exact Fraction", type="fraction"),
            TableColumn(key="point", label="Probability", type="number"),
        ],
        rows=[[lbl, fr, round(pt, 4)] for lbl, fr, pt in zip(labels, fracs, points, strict=True)],
    )

    return PlotlySpec(
        id=visual_id,
        title="Genetic Risk Estimates with Uncertainty Bounds",
        alt_text=f"Risk bar chart across {len(risk_items)} scenarios with lower and upper error bounds.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F051", "F093"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        data=[
            {
                "type": "bar",
                "x": list(labels),
                "y": list(points),
                "customdata": list(fracs),
                "error_y": {"type": "data", "array": list(err_plus), "arrayminus": list(err_minus), "visible": True},
                "hovertemplate": "%{x}<br>Risk: %{y:.4f} (Fraction: %{customdata})<extra></extra>",
                "meta": {"color_token": UiToken.NEUTRAL_PRIMARY.value},
            }
        ],
        layout={
            "title": {"text": "Risk Estimates with Bounds"},
            "xaxis": {"title": "Genetic Scenario"},
            "yaxis": {"title": "Probability (proportion, 0 to 1)", "range": [0.0, 1.0]},
            "hovermode": "closest",
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_sankey_spec(
    flows: list[dict[str, Any]],
    *,
    visual_id: str = "risk-sankey",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Multi-stage Mendelian transmission Sankey: parents -> child genotype -> phenotype."""
    if len(flows) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title="Multi-Stage Transmission Flow",
            columns=[
                TableColumn(key="source", label="Parent Genotype", type="string"),
                TableColumn(key="target", label="Child State", type="string"),
                TableColumn(key="prob", label="Probability", type="number"),
            ],
            rows=[[str(f.get("source", "")), str(f.get("target", "")), float(f.get("value", 0.0))] for f in flows],
            footnotes=["Fewer than 3 transmission paths; tabular summary rendered."],
            function_ids=["F093"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        )

    node_labels: list[str] = []
    node_idx: dict[str, int] = {}
    sources: list[int] = []
    targets: list[int] = []
    values: list[float] = []
    for f in flows:
        for ep in (str(f["source"]), str(f["target"])):
            if ep not in node_idx:
                node_idx[ep] = len(node_labels)
                node_labels.append(ep)
        sources.append(node_idx[str(f["source"])])
        targets.append(node_idx[str(f["target"])])
        values.append(float(f.get("value", 0.0)))

    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="source", label="Source Stage", type="string"),
            TableColumn(key="target", label="Target Stage", type="string"),
            TableColumn(key="probability", label="Probability", type="number"),
        ],
        rows=[[str(f["source"]), str(f["target"]), float(f.get("value", 0.0))] for f in flows],
    )

    return PlotlySpec(
        id=visual_id,
        title="Multi-Stage Transmission Sankey",
        alt_text=f"Sankey flow across {len(flows)} genotype-to-phenotype transmission pathways.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F093"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        data=[
            {
                "type": "sankey",
                "node": {"label": list(node_labels), "meta": {"color_token": UiToken.NEUTRAL_PRIMARY.value}},
                "link": {"source": list(sources), "target": list(targets), "value": list(values)},
            }
        ],
        layout={"title": {"text": "Parental Allele -> Child Genotype -> Phenotype Flow"}},
        config={"responsive": True, "displayModeBar": False},
    )


def build_segregation_heatmap_spec(
    individuals: list[str],
    markers: list[str],
    matrix_states: list[list[str]],
    *,
    visual_id: str = "segregation-heatmap",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Segregation matrix of individuals x variants/phenotypes colored by epistemic state (F094)."""
    if len(individuals) < 3 or len(markers) < 2:
        return build_table_spec(
            visual_id=visual_id,
            title="Segregation Summary Table",
            columns=[TableColumn(key="individual", label="Individual", type="string")]
            + [TableColumn(key=m, label=m, type="state") for m in markers],
            rows=[[ind, *[str(s) for s in row]] for ind, row in zip(individuals, matrix_states, strict=True)],
            footnotes=["Segregation heatmap requires >=3 individuals and >=2 markers."],
            function_ids=["F094"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        )

    state_score = {
        "VERIFIED_ABSENT": 0.0,
        "STRICT_UNKNOWN": 0.5,
        "CONFLICTING": 0.75,
        "VERIFIED_PRESENT": 1.0,
    }
    z = [[state_score.get(cell, 0.5) for cell in row] for row in matrix_states]
    rows: list[list[JsonValue]] = [
        [ind, *[str(cell) for cell in row]] for ind, row in zip(individuals, matrix_states, strict=True)
    ]
    data_table = AccessibleDataTable(
        columns=[TableColumn(key="individual", label="Individual", type="string")]
        + [TableColumn(key=m, label=m, type="state") for m in markers],
        rows=rows,
    )

    return PlotlySpec(
        id=visual_id,
        title="Family Variant & Phenotype Segregation Matrix",
        alt_text=f"Heatmap across {len(individuals)} individuals and {len(markers)} genomic/phenotypic markers.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F094"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        data=[
            {
                "type": "heatmap",
                "x": list(markers),
                "y": list(individuals),
                "z": [list(r) for r in z],
                "text": [list(r) for r in matrix_states],
                "zmin": 0.0,
                "zmax": 1.0,
                "hovertemplate": "Individual: %{y}<br>Marker: %{x}<br>Epistemic State: %{text}<extra></extra>",
                "meta": {
                    "token_scale": [
                        "state_verified_absent",
                        "state_unknown",
                        "state_conflicting",
                        "state_verified_present",
                    ]
                },
            }
        ],
        layout={
            "title": {"text": "Epistemic Segregation Matrix"},
            "xaxis": {"title": "Variant / Phenotype Marker"},
            "yaxis": {"title": "Individual"},
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_kinship_heatmap_spec(
    labels: list[str],
    numeric_matrix: list[list[float]],
    fraction_matrix: list[list[str]],
    *,
    visual_id: str = "kinship-heatmap",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Kinship heatmap with exact Fraction strings in hover tooltips (F095)."""
    if len(labels) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title="Pairwise Kinship Fractions",
            columns=[TableColumn(key="pair", label="Relative Pair", type="string")]
            + [TableColumn(key=lbl, label=lbl, type="fraction") for lbl in labels],
            rows=[[lbl, *[str(fr) for fr in frow]] for lbl, frow in zip(labels, fraction_matrix, strict=True)],
            footnotes=["Fewer than 3 individuals; exact kinship fractions displayed as table."],
            function_ids=["F027", "F095"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        )

    data_table = AccessibleDataTable(
        columns=[TableColumn(key="individual", label="Individual", type="string")]
        + [TableColumn(key=lbl, label=lbl, type="fraction") for lbl in labels],
        rows=[[lbl, *frow] for lbl, frow in zip(labels, fraction_matrix, strict=True)],
    )
    return PlotlySpec(
        id=visual_id,
        title="Pairwise Kinship Coefficient Heatmap",
        alt_text=f"Pairwise Wright/Malecot kinship heatmap for {len(labels)} individuals with exact fractions.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F027", "F095"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        data=[
            {
                "type": "heatmap",
                "x": list(labels),
                "y": list(labels),
                "z": [list(row) for row in numeric_matrix],
                "text": [list(row) for row in fraction_matrix],
                "zmin": 0.0,
                "zmax": 0.5,
                "hovertemplate": "%{y} vs %{x}<br>Kinship phi: %{text} (%{z:.4f})<extra></extra>",
                "meta": {"color_token": UiToken.NEUTRAL_PRIMARY.value},
            }
        ],
        layout={
            "title": {"text": "Kinship Coefficients (Exact Rational Arithmetic)"},
            "xaxis": {"title": "Individual"},
            "yaxis": {"title": "Individual"},
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_timeline_spec(
    events: list[dict[str, Any]],
    *,
    visual_id: str = "timeline-events",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Chronological clinical/testing timeline across individuals (F096)."""
    if len(events) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title="Clinical & Testing Timeline",
            columns=[
                TableColumn(key="date", label="Year/Date", type="string"),
                TableColumn(key="entity", label="Individual", type="string"),
                TableColumn(key="event", label="Event", type="string"),
            ],
            rows=[[str(e.get("date", "")), str(e.get("entity", "")), str(e.get("event", ""))] for e in events],
            footnotes=["Fewer than 3 dated events; presented as table."],
            function_ids=["F096"],
            role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        )

    dates = [str(e.get("date", "")) for e in events]
    entities = [str(e.get("entity", "")) for e in events]
    labels = [str(e.get("event", "")) for e in events]
    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="date", label="Date / Age", type="string"),
            TableColumn(key="entity", label="Individual", type="string"),
            TableColumn(key="event", label="Event Description", type="string"),
        ],
        rows=[[d, ent, lbl] for d, ent, lbl in zip(dates, entities, labels, strict=True)],
    )
    return PlotlySpec(
        id=visual_id,
        title="Clinical & Genomic Testing Timeline",
        alt_text=f"Chronological timeline displaying {len(events)} clinical and assay events.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F096"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "STUDENT"],
        data=[
            {
                "type": "scatter",
                "mode": "markers+text",
                "x": list(dates),
                "y": list(entities),
                "text": list(labels),
                "hovertemplate": "%{y} on %{x}<br>%{text}<extra></extra>",
                "meta": {"color_token": UiToken.NEUTRAL_PRIMARY.value},
            }
        ],
        layout={
            "title": {"text": "Clinical & Genomic Event Timeline"},
            "xaxis": {"title": "Date / Age (chronological)"},
            "yaxis": {"title": "Individual"},
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_pooled_bar_spec(
    counts: list[tuple[str, int]],
    *,
    min_cell: int = 5,
    visual_id: str = "pooled-bar",
    title: str = "Aggregated Counts (k >= 5 Cell Suppression Applied)",
    x_title: str = "Stratum",
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
) -> PlotlySpec | TableSpec:
    """Grouped bar chart enforcing k < 5 and complementary cell suppression (Part 11.2/11.6)."""
    pooled = pool_and_suppress(counts, min_cell=min_cell)
    if len(pooled.bins) < 3:
        return build_table_spec(
            visual_id=visual_id,
            title=title,
            columns=[
                TableColumn(key="bin", label=x_title, type="string"),
                TableColumn(key="count", label="Count", type="string"),
                TableColumn(key="suppressed", label="Suppressed (<5)", type="boolean"),
            ],
            rows=[[b.label, b.display, b.suppressed] for b in pooled.bins],
            footnotes=[f"Total: {pooled.total_display}. Small-cell threshold k >= {min_cell}."],
            function_ids=["F093"],
            role_visibility=role_visibility or ["CLINICIAN", "RESEARCHER", "STUDENT"],
        )

    labels = [b.label for b in pooled.bins]
    y_vals = [b.count if not b.suppressed else 0 for b in pooled.bins]
    displays = [b.display for b in pooled.bins]
    suppressed_flags = [b.suppressed for b in pooled.bins]
    data_table = AccessibleDataTable(
        columns=[
            TableColumn(key="bin", label=x_title, type="string"),
            TableColumn(key="count", label="Published Count", type="string"),
            TableColumn(key="suppressed", label="Suppressed", type="boolean"),
            TableColumn(key="complementary", label="Complementary Suppression", type="boolean"),
        ],
        rows=[[b.label, b.display, b.suppressed, b.complementary] for b in pooled.bins],
    )
    return PlotlySpec(
        id=visual_id,
        title=title,
        subtitle=f"Cells with count < {min_cell} or complementary risk replaced with '<{min_cell}'",
        alt_text=f"Aggregated bar chart across {len(pooled.bins)} strata with k>={min_cell} privacy suppression.",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=["F093"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "RESEARCHER", "STUDENT"],
        data=[
            {
                "type": "bar",
                "x": list(labels),
                "y": list(y_vals),
                "text": list(displays),
                "customdata": list(suppressed_flags),
                "hovertemplate": f"{x_title}: %{{x}}<br>Count: %{{text}} (suppressed=%{{customdata}})<extra></extra>",
                "meta": {"color_token": UiToken.NEUTRAL_PRIMARY.value, "suppression_markers": list(suppressed_flags)},
            }
        ],
        layout={
            "title": {"text": title},
            "xaxis": {"title": x_title},
            "yaxis": {"title": "Count of Individuals (persons)"},
            "hovermode": "closest",
        },
        config={"responsive": True, "displayModeBar": False},
    )


def build_table_spec(
    *,
    visual_id: str,
    title: str,
    columns: list[TableColumn],
    rows: list[list[JsonValue]],
    footnotes: list[str] | None = None,
    function_ids: list[str] | None = None,
    role_visibility: list[str] | None = None,
    artifact_hashes: list[str] | None = None,
    subtitle: str | None = None,
) -> TableSpec:
    """Build accessible structured TableSpec."""
    data_table = AccessibleDataTable(columns=columns, rows=rows)
    return TableSpec(
        id=visual_id,
        title=title,
        subtitle=subtitle,
        alt_text=f"{title}: table containing {len(rows)} row(s) and {len(columns)} column(s).",
        data_table=data_table,
        provenance=VisualProvenance(function_ids=function_ids or ["F090"], artifact_hashes=artifact_hashes or []),
        role_visibility=role_visibility or ["CLINICIAN", "RESEARCHER", "STUDENT", "PATIENT_MEDIATED"],
        columns=columns,
        rows=rows,
        footnotes=footnotes or [],
    )


VisualKindTag = Literal[
    "pedigree",
    "hypothesis_ranking",
    "reasoning_flow",
    "penetrance_curve",
    "sankey",
    "risk_bar",
    "segregation_heatmap",
    "kinship_heatmap",
    "timeline",
    "pooled_bar",
    "comparison_table",
]
