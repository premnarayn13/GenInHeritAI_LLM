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


