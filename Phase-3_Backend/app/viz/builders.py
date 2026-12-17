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


