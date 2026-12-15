"""Appendix B reference kernel tests — MUST pass unchanged (15 tests)."""

from __future__ import annotations

import asyncio
import time
from collections.abc import Awaitable, Callable, Mapping

import pytest
from pydantic import JsonValue

from app.orchestrator.audit import AuditChain, AuditEntry, verify_chain
from app.orchestrator.canon import canonical_json, content_hash
from app.orchestrator.contracts import (
    EventType,
    FunctionError,
    Op,
    PlanError,
    PolicyError,
    Role,
)
from app.orchestrator.events import SequencedSink, format_sse
from app.orchestrator.executor import (
    Blackboard,
    BlackboardConflict,
    Executor,
    InMemoryCache,
    RunContext,
    RunOutcome,
)
from app.orchestrator.planner import build_plan
from app.orchestrator.registry import FunctionSpec, Registry, RegistryError

ALL = frozenset(Role)
CTX = RunContext(run_id="r1", role=Role.CLINICIAN, ledger_version="v1")


def spec(fid: str, requires: tuple[str, ...] = (), provides: tuple[str, ...] = (), **kw: object) -> FunctionSpec:
    base: dict[str, object] = {
        "id": fid,
        "name": fid.lower(),
        "op": Op.COMPUTE,
        "roles": ALL,
        "requires": requires,
        "provides": provides,
        "timeout_ms": 1000,
        "trace_title": f"Running {fid}",
    }
    base.update(kw)
    return FunctionSpec(**base)  # type: ignore[arg-type]


def impl(
    out: dict[str, JsonValue],
    delay: float = 0.0,
    calls: list[str] | None = None,
    fid: str = "",
    exc: Exception | None = None,
) -> Callable[[RunContext, Mapping[str, JsonValue], Mapping[str, JsonValue]], Awaitable[dict[str, JsonValue]]]:
    async def _f(
        ctx: RunContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
    ) -> dict[str, JsonValue]:
        if calls is not None:
            calls.append(fid)
        if delay:
            await asyncio.sleep(delay)
        if exc is not None:
            raise exc
        return dict(out)

    return _f


def diamond(calls: list[str] | None = None) -> Registry:
    r = Registry()
    r.register(spec("F_A", ("ledger",), ("a",), op=Op.READ), impl({"a": 1}, calls=calls, fid="A"))
    r.register(spec("F_B", ("a",), ("b",)), impl({"b": 2}, 0.2, calls, "B"))
    r.register(spec("F_C", ("a",), ("c",)), impl({"c": 3}, 0.2, calls, "C"))
    r.register(spec("F_D", ("b", "c"), ("d",), op=Op.VERIFY), impl({"d": 5}, calls=calls, fid="D"))
    return r


# ---------- canon ----------
def test_canonical_json_is_order_independent_and_rejects_nan() -> None:
    assert canonical_json({"b": 1, "a": [1, 2]}) == canonical_json({"a": [1, 2], "b": 1})
    with pytest.raises(ValueError):
        canonical_json({"x": float("nan")})
    assert content_hash({"a": 1}) != content_hash({"a": 2})


# ---------- registry ----------
def test_registry_rejects_duplicates_and_double_providers() -> None:
    r = Registry()
    r.register(spec("F1", provides=("x",)), impl({"x": 1}))
    with pytest.raises(RegistryError):
        r.register(spec("F1", provides=("y",)), impl({"y": 1}))
    with pytest.raises(RegistryError):
        r.register(spec("F2", provides=("x",)), impl({"x": 1}))


def test_registry_validate_missing_provider_and_cycle() -> None:
    r = Registry()
    r.register(spec("F1", requires=("nope",), provides=("x",)), impl({"x": 1}))
    with pytest.raises(RegistryError, match="nothing provides"):
        r.validate(frozenset())
    r.validate(frozenset({"nope"}))  # external key satisfies it
    c = Registry()
    c.register(spec("F1", requires=("y",), provides=("x",)), impl({"x": 1}))
    c.register(spec("F2", requires=("x",), provides=("y",)), impl({"y": 1}))
    with pytest.raises(RegistryError, match="cycle"):
        c.validate(frozenset())


# ---------- planner ----------
def test_plan_closure_layers_and_prerequisite_flags() -> None:
    plan = build_plan(diamond(), ["F_D"], Role.CLINICIAN, frozenset({"ledger"}))
    assert plan.groups == (("F_A",), ("F_B", "F_C"), ("F_D",))
    flags = {n.function_id: n.prerequisite for n in plan.nodes}
    assert flags == {"F_A": True, "F_B": True, "F_C": True, "F_D": False}


def test_plan_is_deterministic_and_order_independent() -> None:
    r = diamond()
    p1 = build_plan(r, ["F_D", "F_B"], Role.CLINICIAN, frozenset({"ledger"}))
    p2 = build_plan(r, ["F_B", "F_D"], Role.CLINICIAN, frozenset({"ledger"}))
    assert p1.plan_hash == p2.plan_hash
    assert p1.plan_hash != build_plan(r, ["F_D"], Role.STUDENT, frozenset({"ledger"})).plan_hash


def test_plan_policy_applies_to_prerequisites() -> None:
    r = Registry()
    r.register(spec("F_A", ("ledger",), ("a",), roles=frozenset({Role.CLINICIAN})), impl({"a": 1}))
    r.register(spec("F_B", ("a",), ("b",)), impl({"b": 1}))
    with pytest.raises(PolicyError):
        build_plan(r, ["F_B"], Role.PATIENT_MEDIATED, frozenset({"ledger"}))


def test_plan_missing_initial_key_is_an_error() -> None:
    with pytest.raises(PlanError):
        build_plan(diamond(), ["F_D"], Role.CLINICIAN, frozenset())


# ---------- executor ----------
async def run(
    reg: Registry, selected: list[str], cache: InMemoryCache | None = None
) -> tuple[RunOutcome, list[object], Blackboard]:
    plan = build_plan(reg, selected, Role.CLINICIAN, frozenset({"ledger"}))
    sink = SequencedSink("r1")
    bb = Blackboard({"ledger": {"n": 1}})
    out = await Executor(reg, cache).run(plan, CTX, bb, sink)
    return out, list(sink.events), bb


async def test_happy_path_events_ordering_and_parallelism() -> None:
    t0 = time.monotonic()
    plan = build_plan(diamond(), ["F_D"], Role.CLINICIAN, frozenset({"ledger"}))
    sink = SequencedSink("r1")
    bb = Blackboard({"ledger": {"n": 1}})
    out = await Executor(diamond()).run(plan, CTX, bb, sink)
    events = sink.events
    elapsed = time.monotonic() - t0
    assert out.status == "completed" and bb.get("d") == 5
    assert elapsed < 0.36, f"B and C must run concurrently, took {elapsed:.2f}s"
    assert [e.seq for e in events] == list(range(1, len(events) + 1))
    started = {e.data["function_id"]: e.seq for e in events if e.type is EventType.STEP_STARTED}
    completed = {e.data["function_id"]: e.seq for e in events if e.type is EventType.STEP_COMPLETED}
    assert set(started) == set(completed) == {"F_A", "F_B", "F_C", "F_D"}
    assert all(started[f] < completed[f] for f in started)
    assert completed["F_A"] < started["F_B"] and completed["F_B"] < started["F_D"] and completed["F_C"] < started["F_D"]


async def test_cache_hit_skips_execution() -> None:
    calls: list[str] = []
    cache = InMemoryCache()
    reg = diamond(calls)
    await Executor(reg, cache).run(
        build_plan(reg, ["F_D"], Role.CLINICIAN, frozenset({"ledger"})),
        CTX,
        Blackboard({"ledger": {"n": 1}}),
        SequencedSink("r1"),
    )
    first = len(calls)
    sink2 = SequencedSink("r1")
    await Executor(reg, cache).run(
        build_plan(reg, ["F_D"], Role.CLINICIAN, frozenset({"ledger"})),
        CTX,
        Blackboard({"ledger": {"n": 1}}),
        sink2,
    )
    assert len(calls) == first, "second run must be served from cache"
    assert all(e.data["cached"] for e in sink2.events if e.type is EventType.STEP_COMPLETED)


async def test_degradable_failure_skips_dependents_and_hides_exception_text() -> None:
    r = diamond()
    r.register(
        spec("F_X", ("a",), ("x",), degradable=True), impl({"x": 1}, exc=RuntimeError("patient name leaked here"))
    )
    r.register(spec("F_Y", ("x",), ("y",), degradable=True), impl({"y": 1}))
    sink = SequencedSink("r1")
    out = await Executor(r).run(
        build_plan(r, ["F_D", "F_Y"], Role.CLINICIAN, frozenset({"ledger"})),
        CTX,
        Blackboard({"ledger": {"n": 1}}),
        sink,
    )
    events = sink.events
    assert out.status == "completed_degraded" and out.degraded == ("F_X",) and out.skipped == ("F_Y",)
    wire = b"".join(canonical_json(e.data) for e in events)
    assert b"patient name" not in wire
    failed = next(e for e in events if e.type is EventType.STEP_FAILED)
    assert failed.data["error_code"] == "E_INTERNAL" and failed.data["degraded"] is True


async def test_required_failure_aborts_and_marks_rest_skipped() -> None:
    r = diamond()
    r.register(spec("F_Z", ("d",), ("z",)), impl({"z": 1}))
    r.register(spec("F_BAD", ("a",), ("bad",)), impl({"bad": 1}, exc=FunctionError("E_TIER1")))
    r.register(spec("F_AFTER", ("bad", "d"), ("after",)), impl({"after": 1}))
    sink = SequencedSink("r1")
    out = await Executor(r).run(
        build_plan(r, ["F_AFTER", "F_Z"], Role.CLINICIAN, frozenset({"ledger"})),
        CTX,
        Blackboard({"ledger": {"n": 1}}),
        sink,
    )
    events = sink.events
    assert out.status == "failed" and "F_BAD" in out.failed
    assert any(e.type is EventType.STEP_FAILED and e.data["error_code"] == "E_TIER1" for e in events)
    skipped = {e.data["function_id"] for e in events if e.type is EventType.STEP_SKIPPED}
    assert "F_AFTER" in skipped


async def test_timeout_and_contract_violation_codes() -> None:
    r = Registry()
    r.register(spec("F_SLOW", ("ledger",), ("s",), timeout_ms=50), impl({"s": 1}, delay=0.5))
    sink1 = SequencedSink("r1")
    out = await Executor(r).run(
        build_plan(r, ["F_SLOW"], Role.CLINICIAN, frozenset({"ledger"})), CTX, Blackboard({"ledger": {"n": 1}}), sink1
    )
    assert (
        out.status == "failed"
        and next(e for e in sink1.events if e.type is EventType.STEP_FAILED).data["error_code"] == "E_TIMEOUT"
    )
    r2 = Registry()
    r2.register(spec("F_LIAR", ("ledger",), ("promised",)), impl({"other": 1}))
    sink2 = SequencedSink("r1")
    out2 = await Executor(r2).run(
        build_plan(r2, ["F_LIAR"], Role.CLINICIAN, frozenset({"ledger"})), CTX, Blackboard({"ledger": {"n": 1}}), sink2
    )
    assert (
        out2.status == "failed"
        and next(e for e in sink2.events if e.type is EventType.STEP_FAILED).data["error_code"] == "E_CONTRACT"
    )


def test_blackboard_is_write_once_but_idempotent() -> None:
    bb = Blackboard()
    bb.put("k", {"a": 1}, "F1")
    bb.put("k", {"a": 1}, "F2")  # same value: allowed
    with pytest.raises(BlackboardConflict):
        bb.put("k", {"a": 2}, "F3")


# ---------- audit + sse ----------
def test_audit_chain_detects_tampering() -> None:
    chain = AuditChain()
    for i in range(3):
        chain.append({"event": "run", "n": i})
    assert verify_chain(chain.entries)
    e = list(chain.entries)
    e[1] = AuditEntry(e[1].seq, {"event": "run", "n": 99}, e[1].prev_hash, e[1].hash)
    assert not verify_chain(e)
    assert not verify_chain([e[0], e[2]])  # deletion detected


async def test_sse_frame_is_single_event_even_with_newlines_in_data() -> None:
    sink = SequencedSink("r1")
    await sink.emit(EventType.HEARTBEAT, {"msg": "line1\nline2\r\n\nevent: injected"})
    frame = format_sse(sink.events[0])
    assert frame.startswith("id: 1\nevent: heartbeat\ndata: ") and frame.endswith("\n\n")
    assert frame.count("\n\n") == 1 and "\nevent: injected" not in frame
