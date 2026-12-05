"""M3 Client tests: Pillar 1 reference tables, Hypothesis kinship, HTTP clients, pool teardown, SHA-256."""

from __future__ import annotations

import hashlib
import json
import pathlib
import sqlite3

import httpx
import pytest
import respx
from hypothesis import given
from hypothesis import strategies as st

from app.clients.file_knowledge import FileKnowledgeClient
from app.clients.inprocess_bie import InProcessBieClient
from app.clients.mock_bie import MockBieClient
from app.clients.mock_model import MockModelClient
from app.clients.mock_narrator import MockNarratorClient
from app.clients.models import (
    AnonymousPayload,
    CrossSpec,
    Deduction,
    GenerateRequest,
    LatticeRequest,
    Locus,
    PedigreeGraph,
    PedigreeNode,
    PeelRequest,
    PersonRef,
    RepairRequest,
    TrioRecord,
)
from app.core.errors import AppError, ErrorCode, ValidationError
from app.core.resilience import BreakerState


def _first_cousin_offspring_graph() -> PedigreeGraph:
    # Founders gp_m, gp_f -> sibs p_a, p_b (with unrelated spouses s_a, s_b) -> cousins c_a, c_b -> child
    nodes = (
        PedigreeNode(id="gp_m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="gp_f", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="p_a", pedigree_id="II-1", sex="MALE", mother_id="gp_m", father_id="gp_f"),
        PedigreeNode(id="s_a", pedigree_id="II-2", sex="FEMALE"),
        PedigreeNode(id="p_b", pedigree_id="II-3", sex="FEMALE", mother_id="gp_m", father_id="gp_f"),
        PedigreeNode(id="s_b", pedigree_id="II-4", sex="MALE"),
        PedigreeNode(id="c_a", pedigree_id="III-1", sex="MALE", mother_id="s_a", father_id="p_a"),
        PedigreeNode(id="c_b", pedigree_id="III-2", sex="FEMALE", mother_id="p_b", father_id="s_b"),
        PedigreeNode(id="child", pedigree_id="IV-1", sex="MALE", mother_id="c_b", father_id="c_a"),
    )
    return PedigreeGraph(family_id="fam_fc", ledger_version=1, nodes=nodes)


async def test_bie_kinship_pillar1_section_7_3_reference_values() -> None:
    bie = MockBieClient()
    fc = _first_cousin_offspring_graph()
    k = await bie.kinship(fc)
    assert k.fractions["c_a"]["c_b"] == "1/16"
    assert k.inbreeding_fractions["child"] == "1/16"
    assert k.inbreeding["child"] == pytest.approx(0.0625)
    assert k.fractions["p_a"]["p_b"] == "1/4"
    assert k.fractions["gp_m"]["c_a"] == "1/8"

    # Double first cousins -> phi(df1, df2) = 1/8
    dfc_nodes = (
        PedigreeNode(id="g1m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="g1f", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="g2m", pedigree_id="I-3", sex="FEMALE"),
        PedigreeNode(id="g2f", pedigree_id="I-4", sex="MALE"),
        PedigreeNode(id="a1", pedigree_id="II-1", sex="MALE", mother_id="g1m", father_id="g1f"),
        PedigreeNode(id="a2", pedigree_id="II-2", sex="FEMALE", mother_id="g1m", father_id="g1f"),
        PedigreeNode(id="b1", pedigree_id="II-3", sex="FEMALE", mother_id="g2m", father_id="g2f"),
        PedigreeNode(id="b2", pedigree_id="II-4", sex="MALE", mother_id="g2m", father_id="g2f"),
        PedigreeNode(id="dc1", pedigree_id="III-1", sex="MALE", mother_id="b1", father_id="a1"),
        PedigreeNode(id="dc2", pedigree_id="III-2", sex="FEMALE", mother_id="a2", father_id="b2"),
        PedigreeNode(id="off", pedigree_id="IV-1", sex="FEMALE", mother_id="dc2", father_id="dc1"),
    )
    inb = await bie.inbreeding(PedigreeGraph(family_id="fam_dfc", ledger_version=1, nodes=dfc_nodes), "off")
    assert inb.fraction == "1/8"
    assert inb.value == pytest.approx(0.125)

    # Half-siblings -> phi = 1/8; uncle-niece -> phi = 1/8; MZ twins -> phi = 1/2
    special_nodes = (
        PedigreeNode(id="m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="f1", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="f2", pedigree_id="I-3", sex="MALE"),
        PedigreeNode(id="hs1", pedigree_id="II-1", sex="MALE", mother_id="m", father_id="f1"),
        PedigreeNode(id="hs2", pedigree_id="II-2", sex="FEMALE", mother_id="m", father_id="f2"),
        PedigreeNode(
            id="mz1",
            pedigree_id="II-3",
            sex="FEMALE",
            mother_id="m",
            father_id="f1",
            twin_group_id="tw1",
            twin_zygosity="MZ",
        ),
        PedigreeNode(
            id="mz2",
            pedigree_id="II-4",
            sex="FEMALE",
            mother_id="m",
            father_id="f1",
            twin_group_id="tw1",
            twin_zygosity="MZ",
        ),
        PedigreeNode(id="sp", pedigree_id="II-5", sex="MALE"),
        PedigreeNode(id="niece", pedigree_id="III-1", sex="FEMALE", mother_id="hs2", father_id="sp"),
    )
    ks = await bie.kinship(PedigreeGraph(family_id="fam_sp", ledger_version=1, nodes=special_nodes))
    assert ks.fractions["hs1"]["hs2"] == "1/8"
    assert ks.fractions["mz1"]["mz2"] == "1/2"
    assert ks.fractions["hs1"]["niece"] == "1/16"

    # Full-sibling-of-parent uncle-niece check (m, f1 -> full sibs fs1, fs2 -> niece)
    un_nodes = (
        PedigreeNode(id="m", pedigree_id="I-1", sex="FEMALE"),
        PedigreeNode(id="f", pedigree_id="I-2", sex="MALE"),
        PedigreeNode(id="uncle", pedigree_id="II-1", sex="MALE", mother_id="m", father_id="f"),
        PedigreeNode(id="mom", pedigree_id="II-2", sex="FEMALE", mother_id="m", father_id="f"),
        PedigreeNode(id="dad", pedigree_id="II-3", sex="MALE"),
        PedigreeNode(id="niece", pedigree_id="III-1", sex="FEMALE", mother_id="mom", father_id="dad"),
    )
    kun = await bie.kinship(PedigreeGraph(family_id="fam_un", ledger_version=1, nodes=un_nodes))
    assert kun.fractions["uncle"]["niece"] == "1/8"


@given(n_extra=st.integers(min_value=1, max_value=4))
async def test_kinship_symmetry_and_bounds_property(n_extra: int) -> None:
    bie = MockBieClient()
    nodes = list(_first_cousin_offspring_graph().nodes)
    for idx in range(n_extra):
        nodes.append(PedigreeNode(id=f"extra_{idx}", pedigree_id=f"V-{idx}", sex="FEMALE"))
    res = await bie.kinship(PedigreeGraph(family_id="fam_prop", ledger_version=1, nodes=tuple(nodes)))
    ids = list(res.matrix)
    for a in ids:
        for b in ids:
            assert res.matrix[a][b] == res.matrix[b][a]
            assert 0.0 <= res.matrix[a][b] <= 1.0


