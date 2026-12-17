"""M8 tests: Visualization selection rules (Part 11.2), schema validators (512 KB, no hex/JS),
pedigree layout invariants via Hypothesis + 70-person performance budget (<150 ms), and k < 5 pooling.
"""

from __future__ import annotations

import json
import time
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st
from pydantic import ValidationError

from app.viz.builders import build_table_spec
from app.viz.pedigree_layout import layout_pedigree
from app.viz.pooling import pool_and_suppress
from app.viz.selector import MAX_VISUALS_PER_ANSWER, VisualSelectionDataShapes, select_visuals
from app.viz.specs import (
    AccessibleDataTable,
    GraphSpec,
    PedigreeLegendItem,
    PlotlySpec,
    TableColumn,
    VisualPlan,
    VisualProvenance,
)


def _sample_ledger() -> dict[str, Any]:
    return {
        "family_id": "fam-viz-1",
        "version": 1,
        "individuals": [
            {"id": "I1", "sex": "MALE", "affected_status": "AFFECTED", "birth_year": 1950},
            {"id": "I2", "sex": "FEMALE", "affected_status": "UNAFFECTED", "birth_year": 1952},
            {"id": "II1", "sex": "MALE", "affected_status": "AFFECTED", "birth_year": 1978, "is_proband": True},
            {"id": "II2", "sex": "FEMALE", "affected_status": "UNAFFECTED", "birth_year": 1981},
            {
                "id": "II3",
                "sex": "FEMALE",
                "affected_status": "UNKNOWN",
                "birth_year": 1984,
                "twin_group_id": "tw",
                "twin_zygosity": "MZ",
            },
            {
                "id": "II4",
                "sex": "FEMALE",
                "affected_status": "UNKNOWN",
                "birth_year": 1984,
                "twin_group_id": "tw",
                "twin_zygosity": "MZ",
            },
        ],
        "genomic_edges": [
            {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "I1", "child_id": "II2", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II2", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "I1", "child_id": "II3", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II3", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "I1", "child_id": "II4", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II4", "edge_type": "NUCLEAR_MOTHER"},
        ],
        "variant_records": [
            {"individual_id": "II1", "epistemic_state": "VERIFIED_PRESENT"},
            {"individual_id": "I2", "epistemic_state": "VERIFIED_ABSENT"},
        ],
    }


def test_pooling_100pct_suppression_and_subtraction_defense() -> None:
    # Two small cells -> both suppressed, larger cell visible
    res1 = pool_and_suppress({"Gen1": 2, "Gen2": 3, "Gen3": 12})
    by_lbl = {b.label: b for b in res1.bins}
    assert by_lbl["Gen1"].suppressed is True and by_lbl["Gen1"].display == "<5"
    assert by_lbl["Gen2"].suppressed is True and by_lbl["Gen2"].display == "<5"
    assert by_lbl["Gen3"].suppressed is False and by_lbl["Gen3"].count == 12
    assert res1.total == 17

    # One small cell -> complementary suppression MUST hide smallest other non-zero cell
    res2 = pool_and_suppress([("A", 3), ("B", 8), ("C", 15)])
    by_lbl2 = {b.label: b for b in res2.bins}
    assert by_lbl2["A"].suppressed is True and by_lbl2["A"].complementary is False
    assert by_lbl2["B"].suppressed is True and by_lbl2["B"].complementary is True
    assert by_lbl2["C"].suppressed is False
    # Inference-by-subtraction check: from total (26) and C (15), B could be anything 0..11, A not recoverable
    visible_sum = sum(b.count for b in res2.bins if b.count is not None)
    assert res2.total == 26
    assert res2.total - visible_sum == 11  # two hidden cells sum to 11, individual values hidden

    # Total < 5 triggers total_suppressed
    res3 = pool_and_suppress({"Only": 3})
    assert res3.total_suppressed is True
    assert res3.total is None
    assert res3.total_display == "<5"

    with pytest.raises(ValueError):
        pool_and_suppress({"A": 1}, min_cell=1)


def test_plotly_and_spec_security_validators() -> None:
    dt = AccessibleDataTable(columns=[TableColumn(key="x", label="X")], rows=[["a"]])
    prov = VisualProvenance(function_ids=["F093"])

    # Valid PlotlySpec
    valid = PlotlySpec(
        id="ok",
        title="Safe Plot",
        alt_text="Safe chart",
        data_table=dt,
        provenance=prov,
        role_visibility=["CLINICIAN"],
        data=[{"type": "bar", "x": ["A"], "y": [1], "meta": {"token": "neutral_primary"}}],
        layout={"title": {"text": "Safe"}},
        config={"responsive": True},
    )
    assert valid.kind == "plotly"

    # Reject raw hex colors
    with pytest.raises(ValidationError, match="hex"):
        PlotlySpec(
            id="bad-hex",
            title="Hex",
            alt_text="Hex",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "x": ["A"], "y": [1], "marker": {"color": "#FF00AA"}}],
        )

    # Reject script / javascript URI / disallowed keys / > 512KB
    with pytest.raises(ValidationError):
        PlotlySpec(
            id="bad-js",
            title="JS",
            alt_text="JS",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "hovertemplate": "javascript:alert(1)"}],
        )
    with pytest.raises(ValidationError):
        PlotlySpec(
            id="bad-key",
            title="BadKey",
            alt_text="BadKey",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "malicious_key": 1}],
        )
    with pytest.raises(ValidationError):
        PlotlySpec(
            id="bad-cfg",
            title="BadCfg",
            alt_text="BadCfg",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "bar", "x": [1], "y": [1]}],
            config={"customScript": "x"},
        )
    big_x = list(range(120000))
    with pytest.raises(ValidationError, match="512 KB"):
        PlotlySpec(
            id="too-big",
            title="Big",
            alt_text="Big",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            data=[{"type": "scatter", "x": big_x, "y": big_x}],
        )

    # Disallowed legend token and unsafe mermaid
    with pytest.raises(ValidationError):
        PedigreeLegendItem(token="#123456", label="Red")
    with pytest.raises(ValidationError):
        GraphSpec(
            id="g",
            title="G",
            alt_text="G",
            data_table=dt,
            provenance=prov,
            role_visibility=["CLINICIAN"],
            nodes=[],
            edges=[],
            mermaid="A --> B[<script>alert(1)</script>]",
        )

    # VisualPlan primary validation
    t = build_table_spec(visual_id="t1", title="T", columns=[TableColumn(key="k", label="K")], rows=[])
    with pytest.raises(ValidationError):
        VisualPlan(visuals=[t], primary_id=None)


def test_selection_table_all_rows_and_role_limits() -> None:
    ledger = _sample_ledger()
    payload: dict[str, Any] = {
        "ledger": ledger,
        "hypotheses": [
            {"id": "AD", "status": "LIKELY", "posterior": 0.72},
            {"id": "AR", "status": "POSSIBLE", "posterior": 0.21},
            {"id": "XLR", "status": "STRAINED", "posterior": 0.07},
        ],
        "reasoning_steps": [{"title": "Loaded Ledger"}, {"title": "Checked Rules"}, {"title": "Ranked Modes"}],
        "penetrance_points": [
            {"age": 20, "penetrance": 0.1, "ci_low": 0.05, "ci_high": 0.2, "n_at_risk": 50},
            {"age": 40, "penetrance": 0.4, "ci_low": 0.3, "ci_high": 0.55, "n_at_risk": 30},
            {"age": 60, "penetrance": 0.8, "ci_low": 0.65, "ci_high": 0.9, "n_at_risk": 10},
        ],
        "subject_age": 35,
        "sankey_flows": [
            {"source": "Parent AB", "target": "Child AB", "value": 0.5},
            {"source": "Parent ab", "target": "Child ab", "value": 0.5},
            {"source": "Child AB", "target": "Affected", "value": 0.45},
        ],
        "risk_items": [
            {"label": "Child 1", "fraction": "1/2", "point": 0.5, "low": 0.4, "high": 0.6},
            {"label": "Child 2", "fraction": "1/4", "point": 0.25, "low": 0.2, "high": 0.3},
            {"label": "Child 3", "fraction": "1/8", "point": 0.125, "low": 0.1, "high": 0.15},
        ],
        "segregation": {
            "individuals": ["I1", "II1", "II2"],
            "markers": ["BRCA1", "HP:0003002"],
            "matrix": [["VERIFIED_PRESENT", "PRESENT"], ["VERIFIED_PRESENT", "PRESENT"], ["VERIFIED_ABSENT", "ABSENT"]],
        },
        "kinship": {
            "labels": ["I1", "I2", "II1"],
            "numeric": [[0.5, 0.0, 0.25], [0.0, 0.5, 0.25], [0.25, 0.25, 0.5]],
            "fractions": [["1/2", "0", "1/4"], ["0", "1/2", "1/4"], ["1/4", "1/4", "1/2"]],
        },
        "timeline_events": [
            {"date": "2020-01", "entity": "II1", "event": "Onset"},
            {"date": "2022-05", "entity": "II1", "event": "WES"},
            {"date": "2024-02", "entity": "II1", "event": "Follow-up"},
        ],
        "pooled_counts": [("Gen1", 3), ("Gen2", 12), ("Gen3", 20)],
    }

    # T03 with >=3 individuals + >=2 hypotheses -> ranking, pedigree, flow (max 3)
    plan_t03 = select_visuals(
        intent="T03",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(individual_count=6, non_impossible_hypotheses=3),
        payload=payload,
    )
    assert len(plan_t03.visuals) == MAX_VISUALS_PER_ANSWER
    assert {v.kind for v in plan_t03.visuals} == {"plotly", "pedigree", "graph"}

    # T05 age penetrance
    plan_pen = select_visuals(
        intent="T05",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(individual_count=6, has_age_penetrance=True),
        payload=payload,
    )
    assert plan_pen.visuals[0].id == "penetrance-curve"

    # T05 sankey
    plan_san = select_visuals(
        intent="T05",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(individual_count=6, multi_stage_transmission=True),
        payload=payload,
    )
    assert plan_san.visuals[0].id == "risk-sankey"

    # T05 risk bar fallback -> TableSpec when <3 items
    plan_thin = select_visuals(
        intent="T05",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(individual_count=2),
        payload={"risk_items": [{"label": "Single", "fraction": "1/2", "point": 0.5}]},
    )
    assert plan_thin.visuals[0].kind == "table"

    # T02 & T09 segregation heatmap + comparison table + timeline
    plan_t09 = select_visuals(
        intent="T09",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(
            individual_count=6, variant_or_phenotype_count=2, max_dated_events_per_person=3
        ),
        payload=payload,
    )
    assert any(v.id == "comparison-table" for v in plan_t09.visuals)
    assert any(v.id == "segregation-heatmap" for v in plan_t09.visuals)

    # T06 kinship heatmap
    plan_t06 = select_visuals(
        intent="T06",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(individual_count=4, kinship_requested=True),
        payload=payload,
    )
    assert plan_t06.visuals[0].id == "kinship-heatmap"

    # T08 pooled bar + suppression
    plan_t08 = select_visuals(
        intent="T08",
        role="RESEARCHER",
        data_shapes=VisualSelectionDataShapes(individual_count=35, max_dated_events_per_person=3),
        payload=payload,
    )
    # RESEARCHER NEVER receives per-person visuals (no pedigree, no timeline)
    assert all(v.id not in ("pedigree-main", "timeline-events") for v in plan_t08.visuals)
    assert plan_t08.visuals[0].id == "pooled-bar"

    # PATIENT_MEDIATED receives simplified pedigree + STUDENT receives reasoning flow
    plan_pm = select_visuals(
        intent="T01",
        role="PATIENT_MEDIATED",
        data_shapes=VisualSelectionDataShapes(individual_count=6),
        payload=payload,
    )
    assert plan_pm.visuals[0].kind == "pedigree"
    assert len(plan_pm.visuals[0].legend) == 2

    plan_student = select_visuals(
        intent="T07",
        role="STUDENT",
        data_shapes=VisualSelectionDataShapes(individual_count=2),
        payload=payload,
    )
    assert any(v.kind == "graph" for v in plan_student.visuals)

    # Explicit user visual request forces fallback visual
    plan_req = select_visuals(
        intent="T07",
        role="CLINICIAN",
        data_shapes=VisualSelectionDataShapes(individual_count=1),
        preferences={"want_visual": True},
        payload=payload,
    )
    assert len(plan_req.visuals) == 1


@given(
    ind_perm=st.permutations(list(range(len(_sample_ledger()["individuals"])))),
    edge_perm=st.permutations(list(range(len(_sample_ledger()["genomic_edges"])))),
)
@settings(max_examples=25)
def test_pedigree_layout_permutation_invariance_and_no_overlap(
    ind_perm: list[int],
    edge_perm: list[int],
) -> None:
    base = _sample_ledger()
    shuffled = {
        "family_id": base["family_id"],
        "version": base["version"],
        "individuals": [base["individuals"][i] for i in ind_perm],
        "genomic_edges": [base["genomic_edges"][i] for i in edge_perm],
        "variant_records": list(base["variant_records"]),
    }

    spec_base = layout_pedigree(base)
    spec_shuf = layout_pedigree(shuffled)
    assert json.dumps(spec_base.model_dump(mode="json"), sort_keys=True) == json.dumps(
        spec_shuf.model_dump(mode="json"), sort_keys=True
    )

    coords = {(n.x, n.y) for n in spec_base.nodes}
    assert len(coords) == len(spec_base.nodes)
    node_by_id = {n.id: n for n in spec_base.nodes}
    for edge in spec_base.edges:
        p = node_by_id[edge.from_]
        c = node_by_id[edge.to]
        assert p.y < c.y
    for cpl in spec_base.couples:
        pa, pb = node_by_id[cpl.partner_a], node_by_id[cpl.partner_b]
        assert pa.y == pb.y
        assert abs(pa.x - pb.x) == 120
    for n in spec_base.nodes:
        assert spec_base.bounds.min_x <= n.x <= spec_base.bounds.max_x
        assert spec_base.bounds.min_y <= n.y <= spec_base.bounds.max_y


def test_70_person_pedigree_performance_under_150ms() -> None:
    inds: list[dict[str, Any]] = []
    edges: list[dict[str, str]] = []
    # 3-generation 70-person family (14 roots/couples, 28 Gen2, 28 Gen3)
    for i in range(14):
        inds.append({"id": f"G1_{i}", "sex": "MALE" if i % 2 == 0 else "FEMALE", "affected_status": "UNAFFECTED"})
    for j in range(28):
        pid = f"G2_{j}"
        inds.append(
            {
                "id": pid,
                "sex": "MALE" if j % 2 == 0 else "FEMALE",
                "affected_status": "AFFECTED" if j % 3 == 0 else "UNAFFECTED",
            }
        )
        cidx = (j // 4) * 2
        edges.append({"parent_id": f"G1_{cidx}", "child_id": pid, "edge_type": "NUCLEAR_FATHER"})
        edges.append({"parent_id": f"G1_{cidx + 1}", "child_id": pid, "edge_type": "NUCLEAR_MOTHER"})
    for k in range(28):
        pid = f"G3_{k}"
        inds.append({"id": pid, "sex": "FEMALE" if k % 2 else "MALE", "affected_status": "UNKNOWN"})
        cidx = (k // 2) * 2
        edges.append({"parent_id": f"G2_{cidx}", "child_id": pid, "edge_type": "NUCLEAR_FATHER"})
        edges.append({"parent_id": f"G2_{cidx + 1}", "child_id": pid, "edge_type": "NUCLEAR_MOTHER"})

    assert len(inds) == 70
    t0 = time.perf_counter()
    spec = layout_pedigree({"family_id": "perf70", "version": 1, "individuals": inds, "genomic_edges": edges})
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    assert len(spec.nodes) == 70
    assert elapsed_ms < 150.0
