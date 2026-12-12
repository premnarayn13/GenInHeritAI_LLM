"""M5 Plan Selection tests (Part 8.4/8.6): all 48 role x intent cells, Worked Plans A-F,
all conditionals C01-C17, Hypothesis determinism/order-independence/monotonicity/exclusion invariants.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from app.orchestrator.contracts import Op, Role
from app.orchestrator.domain import Intent
from app.orchestrator.full_registry import build_full_registry
from app.orchestrator.plan_selector import INITIAL_BLACKBOARD_KEYS, PlanSelector
from app.orchestrator.registry import Registry

PLANS_PATH = Path("app/orchestrator/plans/plans.yaml")
INTENTS_12 = tuple(i for i in Intent if i != Intent.OUT_OF_SCOPE)
ROLES_4 = tuple(Role)


@pytest.mark.parametrize("role", ROLES_4)
@pytest.mark.parametrize("intent", INTENTS_12)
def test_48_role_intent_cells_meet_bounds_and_policy(role: Role, intent: Intent) -> None:
    reg = build_full_registry()
    selector = PlanSelector(PLANS_PATH, reg)
    selector.validate_yaml_against_registry()

    res = selector.select(
        role=role,
        intent=intent,
        question="Calculate kinship coefficient or recurrence for III-1",
    )
    assert res.plan is not None
    assert 5 <= len(res.selected_ids) <= 8
    node_map = {n.function_id: n for n in res.plan.nodes}
    assert set(res.selected_ids) <= set(node_map)

    # Policy monotonicity & closure
    group_idx = {fid: idx for idx, grp in enumerate(res.plan.groups) for fid in grp}
    for n in res.plan.nodes:
        spec = reg.spec(n.function_id)
        assert role in spec.roles
        for req in spec.requires:
            if req in INITIAL_BLACKBOARD_KEYS:
                continue
            prov = reg.provider_of(req)
            assert prov is not None and prov in node_map
            assert group_idx[prov] < group_idx[n.function_id]

        # Every RENDER function preceded by data provider
        if spec.op == Op.RENDER:
            non_init_reqs = [r for r in spec.requires if r not in INITIAL_BLACKBOARD_KEYS]
            assert non_init_reqs

    # Determinism across repeated runs
    res2 = selector.select(
        role=role,
        intent=intent,
        question="Calculate kinship coefficient or recurrence for III-1",
    )
    assert res.plan.plan_hash == res2.plan.plan_hash


def test_worked_plans_a_to_f_golden() -> None:
    reg = build_full_registry()
    sel = PlanSelector(PLANS_PATH, reg)

    # Example A: CLINICIAN T03 with untested mother (C03)
    ex_a = sel.select(
        role=Role.CLINICIAN,
        intent=Intent.T03,
        family_state={"has_untested": True},
        question="How did III-1 get this variant?",
    )
    assert {"F050", "F051", "F063", "F065", "F018", "F084"} <= set(ex_a.selected_ids)
    assert ex_a.plan is not None and {"F025", "F047", "F048"} <= {n.function_id for n in ex_a.plan.nodes}

    # Example B: STUDENT T05
    ex_b = sel.select(
        role=Role.STUDENT,
        intent=Intent.T05,
        question="What is the risk for a future child?",
    )
    assert {"F060", "F051", "F053", "F088", "F098"} <= set(ex_b.selected_ids)
    assert ex_b.plan is not None and all(n.function_id not in {"F083", "F086", "F087"} for n in ex_b.plan.nodes)

    # Example C: RESEARCHER T08
    ex_c = sel.select(
        role=Role.RESEARCHER,
        intent=Intent.T08,
        question="Carrier counts per generation across the consented cohort",
    )
    assert {"F077", "F079", "F080", "F090", "F093"} <= set(ex_c.selected_ids)
    assert "F091" not in ex_c.selected_ids

    # Example D: PATIENT_MEDIATED T01
    ex_d = sel.select(
        role=Role.PATIENT_MEDIATED,
        intent=Intent.T01,
        question="What did the test show for my father?",
    )
    assert {"F014", "F020", "F017", "F088", "F091"} <= set(ex_d.selected_ids)

    # Example E: CLINICIAN T10
    ex_e = sel.select(
        role=Role.CLINICIAN,
        intent=Intent.T10,
        question="Are these two lab reports consistent?",
    )
    assert {"F024", "F022", "F026"} <= set(ex_e.selected_ids)

    # Example F: CLINICIAN T12
    ex_f = sel.select(
        role=Role.CLINICIAN,
        intent=Intent.T12,
        question="What if the mother tests negative?",
    )
    assert {"F089", "F050", "F063"} <= set(ex_f.selected_ids)

    # Out-of-scope returns empty plan
    oos = sel.select(role=Role.CLINICIAN, intent=Intent.OUT_OF_SCOPE)
    assert oos.plan is None and "out_of_scope" in oos.caveats


def test_all_conditionals_c01_to_c17() -> None:
    reg = build_full_registry()
    sel = PlanSelector(PLANS_PATH, reg)

    flag_expectations = [
        ("x_non_par", {"F047", "F048"}),
        ("has_consanguinity", {"F031", "F028"}),
        ("has_untested", {"F018"}),
        ("homology_risk_gene", {"F038"}),
        ("repeat_gene", {"F045"}),
        ("imprinted_locus", {"F056"}),
        ("mitochondrial", {"F057"}),
        ("het_proband_parents_absent", {"F054", "F055", "F032"}),
        ("hom_proband_one_carrier_parent", {"F059", "F056", "F032"}),
        ("two_het_recessive", {"F058"}),
        ("has_conflicts", {"F022"}),
        ("has_ghost_nodes", {"F019"}),
        ("age_dependent_phenotype", {"F053", "F072"}),
    ]
    for flag, expected in flag_expectations:
        res = sel.select(
            role=Role.CLINICIAN, intent=Intent.T03, family_state={flag: True}, user_flags={"deep_mode": True}
        )
        assert expected <= set(res.selected_ids), f"Flag {flag} missed {expected}"
        if flag == "mitochondrial":
            assert "F049" not in {n.function_id for n in res.plan.nodes}  # type: ignore[union-attr]

    # C14 want_chart, C15 want_export, C16 deep_mode
    res_flags = sel.select(
        role=Role.CLINICIAN,
        intent=Intent.T07,
        user_flags={"want_chart": True, "want_export": True, "deep_mode": True},
    )
    assert {"F090", "F104", "F044", "F097"} <= set(res_flags.selected_ids)
    assert res_flags.cap == 12

    # C17 MVC gate fails -> stops after F024 and emits NEEDS_DATA
    res_mvc = sel.select(
        role=Role.CLINICIAN,
        intent=Intent.T03,
        family_state={"mvc_failed": True, "mvc_missing": ["missing_hgvs"]},
    )
    assert res_mvc.needs_data is True
    assert res_mvc.selected_ids == ("F024",)


@lru_cache(maxsize=1)
def _cached_registry_and_selector() -> tuple[Registry, PlanSelector]:
    reg = build_full_registry()
    return reg, PlanSelector(PLANS_PATH, reg)


@given(
    role=st.sampled_from(ROLES_4),
    intent=st.sampled_from(INTENTS_12),
    deep=st.booleans(),
    mito=st.booleans(),
    consang=st.booleans(),
)
@settings(max_examples=40, deadline=None)
def test_planner_selection_invariants_property(
    role: Role,
    intent: Intent,
    deep: bool,
    mito: bool,
    consang: bool,
) -> None:
    reg, sel = _cached_registry_and_selector()
    res = sel.select(
        role=role,
        intent=intent,
        family_state={"mitochondrial": mito, "has_consanguinity": consang},
        user_flags={"deep_mode": deep},
    )
    assert res.plan is not None
    cap = 12 if deep else 8
    assert 5 <= len(res.selected_ids) <= cap
    assert all(role in reg.spec(n.function_id).roles for n in res.plan.nodes)
    # Exclusion invariant C07
    if mito:
        assert "F049" not in res.selected_ids
    # Group order valid DAG
    pos = {fid: idx for idx, grp in enumerate(res.plan.groups) for fid in grp}
    for n in res.plan.nodes:
        for dep in n.deps:
            assert pos[dep] < pos[n.function_id]
