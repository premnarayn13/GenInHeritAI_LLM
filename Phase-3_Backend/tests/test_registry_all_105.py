"""M6 Full Registry tests (Part 9.4): 105 functions F001-F105, op counts, acyclic DAG,
3 tests per function (success, edge/empty, policy/forbidden role), KM vs lifelines differential check,
what-if immutability, and negative-control STRICT_UNKNOWN rejection.
"""

from __future__ import annotations

import copy
from collections import Counter
from typing import Any

import pytest
from lifelines import KaplanMeierFitter  # type: ignore[import-untyped]  # lifelines lacks stubs
from pydantic import JsonValue

from app.clients.file_knowledge import FileKnowledgeClient
from app.clients.mock_bie import MockBieClient
from app.clients.mock_model import MockModelClient
from app.clients.mock_narrator import MockNarratorClient
from app.functions.phenotype import kaplan_meier_estimator
from app.orchestrator.contracts import FunctionError, Op, Role
from app.orchestrator.executor import RunContext
from app.orchestrator.full_registry import build_full_registry
from app.orchestrator.plan_selector import INITIAL_BLACKBOARD_KEYS

_ENVELOPE_14 = frozenset(
    {"F001", "F002", "F003", "F004", "F005", "F007", "F008", "F009", "F010", "F012", "F099", "F102", "F103", "F105"}
)


def _services(*, model_down: bool = False) -> dict[str, object]:
    return {
        "bie": MockBieClient(),
        "model": MockModelClient(inject_timeout=model_down),
        "narrator": MockNarratorClient(),
        "knowledge": FileKnowledgeClient(),
    }


def _rich_blackboard() -> dict[str, JsonValue]:
    ledger: dict[str, Any] = {
        "family_id": "fam-reg-1",
        "version": 3,
        "individuals": [
            {
                "id": "I1",
                "pedigree_id": "I-1",
                "sex": "MALE",
                "karyotype": "46,XY",
                "affected_status": "AFFECTED",
                "birth_year": 1955,
            },
            {
                "id": "I2",
                "pedigree_id": "I-2",
                "sex": "FEMALE",
                "karyotype": "46,XX",
                "affected_status": "UNAFFECTED",
                "birth_year": 1957,
            },
            {
                "id": "II1",
                "pedigree_id": "II-1",
                "sex": "MALE",
                "karyotype": "46,XY",
                "affected_status": "AFFECTED",
                "birth_year": 1985,
                "is_proband": True,
                "twin_group_id": "tw1",
                "twin_zygosity": "DZ",
            },
            {
                "id": "II2",
                "pedigree_id": "II-2",
                "sex": "FEMALE",
                "karyotype": "46,XX",
                "affected_status": "UNAFFECTED",
                "birth_year": 1985,
                "twin_group_id": "tw1",
                "twin_zygosity": "DZ",
            },
            {
                "id": "II3",
                "pedigree_id": "II-3",
                "sex": "FEMALE",
                "karyotype": "46,XX",
                "affected_status": "UNKNOWN",
                "is_ghost": True,
            },
        ],
        "genomic_edges": [
            {"parent_id": "I1", "child_id": "II1", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II1", "edge_type": "NUCLEAR_MOTHER"},
            {"parent_id": "I1", "child_id": "II2", "edge_type": "NUCLEAR_FATHER"},
            {"parent_id": "I2", "child_id": "II2", "edge_type": "NUCLEAR_MOTHER"},
        ],
        "evidence_items": [
            {"id": "ev1", "tier": "T1", "lab_id": "LAB_A", "assay_type": "WES", "report_date": "2024-01-01"}
        ],
        "variant_records": [
            {
                "individual_id": "I1",
                "gene_symbol": "BRCA1",
                "locus_id": "loc1",
                "chromosome": "17",
                "build": "GRCh38",
                "hgvs_c": "c.5266dup",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
                "evidence_id": "ev1",
            },
            {
                "individual_id": "II1",
                "gene_symbol": "BRCA1",
                "locus_id": "loc1",
                "chromosome": "17",
                "build": "GRCh38",
                "hgvs_c": "c.5266dup",
                "zygosity": "HET",
                "epistemic_state": "VERIFIED_PRESENT",
                "evidence_id": "ev1",
            },
            {
                "individual_id": "I2",
                "gene_symbol": "BRCA1",
                "locus_id": "loc1",
                "chromosome": "17",
                "build": "GRCh38",
                "hgvs_c": "c.5266dup",
                "zygosity": "WT",
                "epistemic_state": "VERIFIED_ABSENT",
                "evidence_id": "ev1",
            },
        ],
        "phenotype_observations": [
            {
                "individual_id": "I1",
                "hpo_id": "HP:0003002",
                "hpo_label": "Breast carcinoma",
                "onset_age": 48,
                "epistemic_state": "VERIFIED_PRESENT",
            },
            {
                "individual_id": "II1",
                "hpo_id": "HP:0003002",
                "hpo_label": "Breast carcinoma",
                "onset_age": 35,
                "epistemic_state": "VERIFIED_PRESENT",
            },
            {
                "individual_id": "I2",
                "hpo_id": "HP:0003002",
                "hpo_label": "Breast carcinoma",
                "onset_age": 60,
                "epistemic_state": "VERIFIED_ABSENT",
            },
        ],
    }
    return {
        "principal": {"user_id": "usr_1", "role": "CLINICIAN", "family_scopes": ["fam-reg-1"]},
        "question": "How did II-1 inherit BRCA1 c.5266dup?",
        "intent": {"label": "T03", "confidence": 0.95},
        "entities": {
            "individuals": ["II1", "I1"],
            "genes": ["BRCA1"],
            "variants": ["c.5266dup"],
            "phenotypes": ["HP:0003002"],
        },
        "family_context": {
            "family_id": "fam-reg-1",
            "ledger_version": 3,
            "is_synthetic": True,
            "released_view": True,
            "content_hash": "abc",
        },
        "ledger_view": ledger,
        "insight_flags": {},
        "role_policy": {"role": "CLINICIAN"},
        "session_context": {"prior_turns": []},
    }


def test_registry_part94_structural_invariants() -> None:
    reg = build_full_registry()
    specs = [reg.spec(fid) for fid in reg.ids()]
    assert len(specs) == 105

    expected_ids = [f"F{i:03d}" for i in range(1, 106)]
    assert [s.id for s in specs] == expected_ids
    assert len({s.name for s in specs}) == 105

    op_counts = Counter(s.op for s in specs)
    assert op_counts == {
        Op.READ: 13,
        Op.COMPUTE: 50,
        Op.INFER: 2,
        Op.VERIFY: 18,
        Op.SEARCH: 9,
        Op.RENDER: 8,
        Op.COMPOSE: 5,
    }

    envelopes = {s.id for s in specs if s.envelope}
    assert envelopes == _ENVELOPE_14

    for s in specs:
        assert len(s.roles) >= 1, f"{s.id} has empty role set"
        if s.op == Op.RENDER:
            assert any(r not in INITIAL_BLACKBOARD_KEYS for r in s.requires), (
                f"{s.id} lacks non-initial data dependency"
            )
        if s.op == Op.INFER:
            assert s.degradable is True
            assert s.timeout_ms <= 30000

    # Unique providers check & acyclic validation
    reg.validate(INITIAL_BLACKBOARD_KEYS)


_ALL_IDS = [f"F{i:03d}" for i in range(1, 106)]


async def _populate_prereqs(
    reg: Any,
    fid: str,
    role: Role,
    bb: dict[str, JsonValue],
    svcs: dict[str, object],
) -> None:
    """Resolve and execute transitive prerequisites for `fid` sequentially for unit testing."""
    visiting: set[str] = set()
    ctx = RunContext(run_id="run-unit", role=role, ledger_version="3", services=svcs)

    async def _run_fid(cur_fid: str) -> None:
        if cur_fid in visiting:
            return
        visiting.add(cur_fid)
        spec = reg.spec(cur_fid)
        for req in spec.requires:
            if req in bb:
                continue
            prov = reg.provider_of(req)
            if prov:
                await _run_fid(prov)
        if cur_fid != fid:
            out = await reg.get(cur_fid)[1](ctx, {}, {k: bb[k] for k in spec.requires})
            bb.update(out)

    await _run_fid(fid)


@pytest.mark.parametrize("fid", _ALL_IDS)
@pytest.mark.asyncio
async def test_each_function_success(fid: str) -> None:
    reg = build_full_registry()
    spec = reg.spec(fid)
    role = Role.CLINICIAN if Role.CLINICIAN in spec.roles else sorted(spec.roles, key=lambda r: r.value)[0]
    bb = _rich_blackboard()
    svcs = _services()
    await _populate_prereqs(reg, fid, role, bb, svcs)
    ctx = RunContext(run_id="run-ok", role=role, ledger_version="3", services=svcs)
    out = await reg.get(fid)[1](ctx, {}, {k: bb[k] for k in spec.requires})
    assert set(out) == set(spec.provides)


@pytest.mark.parametrize("fid", _ALL_IDS)
@pytest.mark.asyncio
async def test_each_function_empty_or_edge_input(fid: str) -> None:
    reg = build_full_registry()
    spec = reg.spec(fid)
    role = Role.CLINICIAN if Role.CLINICIAN in spec.roles else sorted(spec.roles, key=lambda r: r.value)[0]
    bb = _rich_blackboard()
    # Replace ledger with sparse STRICT_UNKNOWN family
    bb["ledger_view"] = {
        "family_id": "fam-empty",
        "version": 1,
        "individuals": [],
        "genomic_edges": [],
        "evidence_items": [],
        "variant_records": [],
        "phenotype_observations": [],
    }
    svcs = _services()
    await _populate_prereqs(reg, fid, role, bb, svcs)
    ctx = RunContext(run_id="run-edge", role=role, ledger_version="1", services=svcs)
    if fid == "F024":
        with pytest.raises(FunctionError) as exc:
            await reg.get(fid)[1](ctx, {}, {k: bb[k] for k in spec.requires})
        assert exc.value.code == "E_DATA"
    else:
        out = await reg.get(fid)[1](ctx, {}, {k: bb[k] for k in spec.requires})
        assert set(out) == set(spec.provides)


@pytest.mark.parametrize("fid", _ALL_IDS)
@pytest.mark.asyncio
async def test_each_function_forbidden_role_rejected(fid: str) -> None:
    reg = build_full_registry()
    spec = reg.spec(fid)
    forbidden = set(Role) - set(spec.roles)
    if not forbidden:
        return  # Function permits all CRSP roles
    bad_role = sorted(forbidden, key=lambda r: r.value)[0]
    bb = _rich_blackboard()
    ctx = RunContext(run_id="run-deny", role=bad_role, ledger_version="3", services=_services())
    with pytest.raises(FunctionError) as exc:
        await reg.get(fid)[1](ctx, {}, {k: bb.get(k, {}) for k in spec.requires})
    assert exc.value.code == "E_POLICY"


def test_kaplan_meier_differential_against_lifelines() -> None:
    durations = [20.0, 25.0, 30.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0]
    events = [1, 0, 1, 1, 0, 1, 1, 0, 1, 0]
    kmf = KaplanMeierFitter()
    kmf.fit(durations, event_observed=events)
    ours = kaplan_meier_estimator(durations, events)
    for pt in ours:
        t = pt["age"]
        expected_surv = float(kmf.survival_function_.loc[t, "KM_estimate"])
        assert abs(pt["survival"] - expected_surv) < 1e-6


@pytest.mark.asyncio
async def test_negative_control_strict_unknown_and_whatif_non_persistent() -> None:
    reg = build_full_registry()
    bb = _rich_blackboard()
    # Negative control: mark every variant STRICT_UNKNOWN
    lv = copy.deepcopy(bb["ledger_view"])  # type: ignore[arg-type]
    for vr in lv["variant_records"]:
        vr["epistemic_state"] = "STRICT_UNKNOWN"
        vr["zygosity"] = "UNKNOWN"
    orig_snapshot = copy.deepcopy(lv)
    bb["ledger_view"] = lv

    svcs = _services()
    await _populate_prereqs(reg, "F020", Role.CLINICIAN, bb, svcs)
    ctx = RunContext(run_id="run-neg", role=Role.CLINICIAN, ledger_version="3", services=svcs)
    ep = await reg.get("F020")[1](ctx, {}, {"ledger_view": bb["ledger_view"]})
    states = [r["epistemic_state"] for r in ep["epistemic_states"]["records"]]  # type: ignore[index]
    assert all(s == "STRICT_UNKNOWN" for s in states)
    assert "VERIFIED_ABSENT" not in states

    # What-if scenario never mutates input ledger
    scen = await reg.get("F089")[1](
        ctx,
        {"target_id": "II2", "new_state": "VERIFIED_PRESENT"},
        {"ledger_view": bb["ledger_view"], "entities": bb["entities"]},
    )
    assert scen["scenario_result"]["non_persistent"] is True  # type: ignore[index]
    assert lv == orig_snapshot

    # INFER timeout / degradation test on F063
    await _populate_prereqs(reg, "F063", Role.CLINICIAN, bb, svcs)
    down_ctx = RunContext(
        run_id="run-down", role=Role.CLINICIAN, ledger_version="3", services=_services(model_down=True)
    )
    with pytest.raises(FunctionError) as exc:
        await reg.get("F063")[1](down_ctx, {}, {k: bb[k] for k in reg.spec("F063").requires})
    assert exc.value.code == "E_TIER2"
