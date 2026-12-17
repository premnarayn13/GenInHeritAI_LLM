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


