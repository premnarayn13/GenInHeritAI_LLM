"""Extended kernel tests: cancellation, slow consumer, budget timeout, blackboard 8MB limit, state machine."""

from __future__ import annotations

import asyncio
from collections.abc import Mapping

import pytest
from pydantic import BaseModel, JsonValue

from app.core.errors import InvalidTransition
from app.orchestrator.canon import canonical_json
from app.orchestrator.contracts import EventType, Op, Plan, PlanNode, Role, RunEvent
from app.orchestrator.domain import RunStatus, validate_transition
from app.orchestrator.events import SequencedSink
from app.orchestrator.executor import (
    Blackboard,
    BlackboardLimitError,
    Executor,
    InMemoryCache,
    RunContext,
)
from app.orchestrator.planner import PlanError, build_plan
from app.orchestrator.registry import FunctionSpec, Registry, RegistryError


async def test_executor_cooperative_cancellation_mid_group() -> None:
    reg = Registry()
    started = asyncio.Event()

    async def slow_fn(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        started.set()
        await asyncio.sleep(5.0)
        return {"a": 1}

    async def second_fn(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {"b": 2}

    reg.register(
        FunctionSpec(
            id="F_S", name="slow", op=Op.COMPUTE, roles=frozenset(Role), requires=("ledger",), provides=("a",)
        ),
        slow_fn,
    )
    reg.register(
        FunctionSpec(id="F_N", name="next", op=Op.COMPUTE, roles=frozenset(Role), requires=("a",), provides=("b",)),
        second_fn,
    )

    plan = build_plan(reg, ["F_N"], Role.CLINICIAN, frozenset({"ledger"}))
    cancel_ev = asyncio.Event()
    sink = SequencedSink("r_cancel")
    bb = Blackboard({"ledger": {"n": 1}})
    ctx = RunContext(run_id="r_cancel", role=Role.CLINICIAN, ledger_version="v1")

    async def trigger_cancel() -> None:
        await started.wait()
        cancel_ev.set()

    outcome, _ = await asyncio.gather(
        Executor(reg).run(plan, ctx, bb, sink, cancel_event=cancel_ev),
        trigger_cancel(),
    )
    assert outcome.status == "cancelled"
    assert outcome.error_code == "E_INTERRUPTED"
    assert "F_N" in outcome.skipped


async def test_executor_pre_cancelled_and_aborted_groups() -> None:
    reg = Registry()

    async def ok_fn(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {"a": 1}

    reg.register(
        FunctionSpec(id="F_OK", name="ok", op=Op.COMPUTE, roles=frozenset(Role), requires=("ledger",), provides=("a",)),
        ok_fn,
    )
    plan = build_plan(reg, ["F_OK"], Role.CLINICIAN, frozenset({"ledger"}))
    cancel_ev = asyncio.Event()
    cancel_ev.set()
    out = await Executor(reg).run(
        plan,
        RunContext(run_id="r_pre", role=Role.CLINICIAN, ledger_version="v1"),
        Blackboard({"ledger": {"n": 1}}),
        SequencedSink("r_pre"),
        cancel_event=cancel_ev,
    )
    assert out.status == "cancelled"

    # Cancellation during non-cancelled branch completion covers cancel_waiter.cancel()
    ev_not_set = asyncio.Event()
    out_ok = await Executor(reg).run(
        plan,
        RunContext(run_id="r_not_cancel", role=Role.CLINICIAN, ledger_version="v1"),
        Blackboard({"ledger": {"n": 1}}),
        SequencedSink("r_not_cancel"),
        cancel_event=ev_not_set,
    )
    assert out_ok.status == "completed"


async def test_slow_consumer_does_not_block_producer() -> None:
    """Persist-then-stream decoupling: slow SSE consumer reads buffered persisted events asynchronously."""
    persisted: list[RunEvent] = []
    cond = asyncio.Condition()

    async def on_event(ev: RunEvent) -> None:
        persisted.append(ev)
        async with cond:
            cond.notify_all()

    sink = SequencedSink("r_slow", on_event=on_event)

    async def producer() -> None:
        for i in range(10):
            await sink.emit(EventType.STEP_COMPLETED, {"idx": i})

    consumed: list[int] = []

    async def slow_consumer() -> None:
        cursor = 0
        while cursor < 10:
            async with cond:
                if len(persisted) <= cursor:
                    await asyncio.wait_for(cond.wait(), timeout=2.0)
            while cursor < len(persisted):
                consumed.append(persisted[cursor].seq)
                cursor += 1
                await asyncio.sleep(0.02)

    t0 = asyncio.get_running_loop().time()
    prod_task = asyncio.create_task(producer())
    cons_task = asyncio.create_task(slow_consumer())
    await prod_task
    producer_elapsed = asyncio.get_running_loop().time() - t0
    await cons_task
    assert producer_elapsed < 0.1
    assert consumed == list(range(1, 11))


async def test_executor_budget_exceeded() -> None:
    fake_clock_t = [0.0]

    def fake_clock() -> float:
        return fake_clock_t[0]

    async def f1(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        fake_clock_t[0] = 65.0
        return {"a": 1}

    async def f2(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {"b": 2}

    reg = Registry()
    reg.register(
        FunctionSpec(id="F_1", name="f1", op=Op.COMPUTE, roles=frozenset(Role), requires=("ledger",), provides=("a",)),
        f1,
    )
    reg.register(
        FunctionSpec(id="F_2", name="f2", op=Op.COMPUTE, roles=frozenset(Role), requires=("a",), provides=("b",)),
        f2,
    )
    plan = build_plan(reg, ["F_2"], Role.CLINICIAN, frozenset({"ledger"}))
    out = await Executor(reg, clock=fake_clock).run(
        plan,
        RunContext(run_id="r_b", role=Role.CLINICIAN, ledger_version="v1"),
        Blackboard({"ledger": {"n": 1}}),
        SequencedSink("r_b"),
        budget_seconds=60.0,
    )
    assert out.status == "failed"
    assert out.error_code == "E_BUDGET"
    assert out.skipped == ("F_2",)


async def test_executor_aborts_subsequent_unrelated_group_on_failure() -> None:
    reg = Registry()

    async def fail_fn(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        raise RuntimeError("boom")

    async def dep_fail(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {"d": 1}

    async def tail_fn(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {"t": 1}

    reg.register(
        FunctionSpec(
            id="F_FAIL", name="f", op=Op.COMPUTE, roles=frozenset(Role), requires=("ledger",), provides=("a",)
        ),
        fail_fn,
    )
    reg.register(
        FunctionSpec(id="F_DEP", name="d", op=Op.COMPUTE, roles=frozenset(Role), requires=("a",), provides=("d",)),
        dep_fail,
    )
    reg.register(
        FunctionSpec(id="F_TAIL", name="t", op=Op.COMPUTE, roles=frozenset(Role), requires=("d",), provides=("t",)),
        tail_fn,
    )
    plan = build_plan(reg, ["F_TAIL"], Role.CLINICIAN, frozenset({"ledger"}))
    out = await Executor(reg).run(
        plan,
        RunContext(run_id="r_abort", role=Role.CLINICIAN, ledger_version="v1"),
        Blackboard({"ledger": {"n": 1}}),
        SequencedSink("r_abort"),
    )
    assert out.status == "failed"
    assert out.skipped == ("F_DEP", "F_TAIL")


def test_canon_basemodel_set_and_unserialisable() -> None:
    class SampleModel(BaseModel):
        x: int

    raw = canonical_json({"m": SampleModel(x=3), "s": {"b", "a"}})
    assert b'"s":["a","b"]' in raw
    with pytest.raises(TypeError, match="not canonicalisable"):
        canonical_json({"bad": object()})


def test_blackboard_and_lru_cache_and_registry_validation() -> None:
    bb = Blackboard(max_bytes=100)
    bb.put("small", {"k": 1}, "F1")
    assert bb.size_bytes > 0
    assert bb.keys() == frozenset({"small"})
    assert bb.get_optional("missing", "fallback") == "fallback"
    with pytest.raises(BlackboardLimitError) as exc_info:
        bb.put("big", "x" * 200, "F1")
    assert exc_info.value.code == "E_RESOURCE"

    cache = InMemoryCache(max_entries=2)
    cache.put("k1", {"v": 1})
    cache.put("k2", {"v": 2})
    assert cache.get("k1") == {"v": 1}
    cache.put("k3", {"v": 3})  # evicts k2
    assert cache.get("k2") is None
    assert cache.get("k3") == {"v": 3}

    async def noop(_ctx: RunContext, _p: Mapping[str, JsonValue], _i: Mapping[str, JsonValue]) -> dict[str, JsonValue]:
        return {"x": 1}

    reg = Registry()
    with pytest.raises(RegistryError):
        reg.register(FunctionSpec(id="F0", name="x", op=Op.READ, roles=frozenset()), noop)
    with pytest.raises(RegistryError):
        reg.register(FunctionSpec(id="F0", name="x", op=Op.READ, roles=frozenset(Role), timeout_ms=0), noop)
    reg.register(FunctionSpec(id="F1", name="f1", op=Op.READ, roles=frozenset(Role), provides=("x",)), noop)
    assert reg.ids() == ["F1"]
    assert reg.stats()["READ"] == 1


@pytest.mark.parametrize(
    ("current", "target", "valid"),
    [
        (RunStatus.QUEUED, RunStatus.PLANNING, True),
        (RunStatus.QUEUED, RunStatus.CANCELLED, True),
        (RunStatus.QUEUED, RunStatus.COMPLETED, False),
        (RunStatus.PLANNING, RunStatus.AWAITING_CLARIFICATION, True),
        (RunStatus.AWAITING_CLARIFICATION, RunStatus.PLANNING, True),
        (RunStatus.AWAITING_CLARIFICATION, RunStatus.RUNNING, False),
        (RunStatus.PLANNING, RunStatus.RUNNING, True),
        (RunStatus.RUNNING, RunStatus.COMPLETED, True),
        (RunStatus.RUNNING, RunStatus.COMPLETED_DEGRADED, True),
        (RunStatus.RUNNING, RunStatus.FAILED, True),
        (RunStatus.RUNNING, RunStatus.CANCELLED, True),
        (RunStatus.COMPLETED, RunStatus.RUNNING, False),
        (RunStatus.FAILED, RunStatus.QUEUED, False),
        (RunStatus.CANCELLED, RunStatus.PLANNING, False),
    ],
)
def test_run_lifecycle_state_machine(current: RunStatus, target: RunStatus, valid: bool) -> None:
    if valid:
        assert validate_transition(current, target) == target
    else:
        with pytest.raises(InvalidTransition):
            validate_transition(current, target)


def test_planner_detects_provider_cycle() -> None:
    async def noop(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {}

    reg = Registry()
    reg.register(
        FunctionSpec(id="F_A", name="a", op=Op.COMPUTE, roles=frozenset(Role), requires=("b",), provides=("a",)),
        noop,
    )
    reg.register(
        FunctionSpec(id="F_B", name="b", op=Op.COMPUTE, roles=frozenset(Role), requires=("a",), provides=("b",)),
        noop,
    )
    with pytest.raises(PlanError, match="cycle"):
        build_plan(reg, ["F_A"], Role.CLINICIAN, frozenset())


async def test_executor_skips_required_downstream_on_degraded_dependency() -> None:
    async def degradable_fail(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        raise RuntimeError("soft-fail")

    async def required_downstream(
        _ctx: RunContext, _params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        return {"out": 1}

    reg = Registry()
    reg.register(
        FunctionSpec(
            id="F_SOFT",
            name="soft",
            op=Op.INFER,
            roles=frozenset(Role),
            requires=("ledger",),
            provides=("soft",),
            degradable=True,
        ),
        degradable_fail,
    )
    reg.register(
        FunctionSpec(
            id="F_REQ",
            name="req",
            op=Op.VERIFY,
            roles=frozenset(Role),
            requires=("soft",),
            provides=("out",),
            degradable=False,
        ),
        required_downstream,
    )
    plan = Plan(
        nodes=(
            PlanNode(node_id="F_SOFT", function_id="F_SOFT", deps=()),
            PlanNode(node_id="F_REQ", function_id="F_REQ", deps=("F_SOFT",)),
        ),
        groups=(("F_SOFT",), ("F_REQ",)),
        plan_hash="h-deg",
    )
    out = await Executor(reg).run(
        plan,
        RunContext(run_id="r_deg_req", role=Role.CLINICIAN, ledger_version="v1"),
        Blackboard({"ledger": {"n": 1}}),
        SequencedSink("r_deg_req"),
    )
    assert out.status == "failed"
    assert out.degraded == ("F_SOFT",)
    assert out.skipped == ("F_REQ",)
