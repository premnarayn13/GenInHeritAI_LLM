"""DAG executor: parallel layers, per-function timeout, cache, degradation, fail-closed, event emission."""

from __future__ import annotations

import asyncio
import json
import time
from collections import OrderedDict
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, Literal, Protocol

from pydantic import JsonValue

from .canon import canonical_json, content_hash
from .contracts import ContractError, EventType, FunctionError, Plan, PlanNode, Role
from .events import EventSink
from .registry import Registry

DEFAULT_BLACKBOARD_LIMIT_BYTES = 8 * 1024 * 1024  # 8 MB hard limit (Part 10.4)


@dataclass(frozen=True)
class RunContext:
    run_id: str
    role: Role
    ledger_version: str
    services: Mapping[str, object] = field(default_factory=dict)


class BlackboardConflict(Exception):
    pass


class BlackboardLimitError(FunctionError):
    """Raised when the blackboard exceeds the 8 MB limit (E_RESOURCE)."""

    def __init__(self, limit_bytes: int) -> None:
        super().__init__("E_RESOURCE", f"Blackboard exceeded {limit_bytes} bytes")


class Blackboard:
    """Write-once typed key-value store for one run."""

    def __init__(
        self,
        initial: Mapping[str, JsonValue] | None = None,
        *,
        max_bytes: int = DEFAULT_BLACKBOARD_LIMIT_BYTES,
    ) -> None:
        self._data: dict[str, JsonValue] = dict(initial or {})
        self._producer: dict[str, str] = dict.fromkeys(self._data, "initial")
        self._max_bytes = max_bytes
        self._size_bytes = sum(len(canonical_json(v)) for v in self._data.values())

    def put(self, key: str, value: JsonValue, producer: str) -> None:
        encoded_size = len(canonical_json(value))
        if key in self._data:
            if content_hash(self._data[key]) != content_hash(value):
                raise BlackboardConflict(
                    f"{key!r} already written by {self._producer[key]}; {producer} wrote a different value"
                )
            return
        if self._size_bytes + encoded_size > self._max_bytes:
            raise BlackboardLimitError(self._max_bytes)
        self._data[key] = value
        self._producer.setdefault(key, producer)
        self._size_bytes += encoded_size

    def get(self, key: str) -> JsonValue:
        return self._data[key]

    def get_optional(self, key: str, default: JsonValue = None) -> JsonValue:
        return self._data.get(key, default)

    def keys(self) -> frozenset[str]:
        return frozenset(self._data)

    @property
    def size_bytes(self) -> int:
        return self._size_bytes


class ResultCache(Protocol):
    def get(self, key: str) -> dict[str, JsonValue] | None: ...
    def put(self, key: str, value: dict[str, JsonValue]) -> None: ...


class InMemoryCache:
    """LRU. Values are stored serialised, so callers can never mutate cached state."""

    def __init__(self, max_entries: int = 1024) -> None:
        self._max = max_entries
        self._d: OrderedDict[str, bytes] = OrderedDict()

    def get(self, key: str) -> dict[str, JsonValue] | None:
        raw = self._d.get(key)
        if raw is None:
            return None
        self._d.move_to_end(key)
        out: dict[str, JsonValue] = json.loads(raw)
        return out

    def put(self, key: str, value: dict[str, JsonValue]) -> None:
        self._d[key] = canonical_json(value)
        self._d.move_to_end(key)
        while len(self._d) > self._max:
            self._d.popitem(last=False)


@dataclass(frozen=True)
class RunOutcome:
    status: Literal["completed", "completed_degraded", "failed", "cancelled"]
    failed: tuple[str, ...] = ()
    degraded: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()
    error_code: str | None = None


def _error_code(exc: BaseException) -> str:
    if isinstance(exc, FunctionError):
        return exc.code
    if isinstance(exc, TimeoutError):
        return "E_TIMEOUT"
    if isinstance(exc, ContractError):
        return "E_CONTRACT"
    return "E_INTERNAL"  # never put exception text on the wire; log it server-side instead


class Executor:
    def __init__(
        self, registry: Registry, cache: ResultCache | None = None, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._registry = registry
        self._cache = cache
        self._clock = clock

    async def run(
        self,
        plan: Plan,
        ctx: RunContext,
        bb: Blackboard,
        sink: EventSink,
        *,
        cancel_event: asyncio.Event | None = None,
        budget_seconds: float | None = None,
    ) -> RunOutcome:
        nodes = {n.node_id: n for n in plan.nodes}
        status: dict[str, Literal["ok", "degraded", "failed", "skipped"]] = {}
        aborted = False
        cancelled = False
        budget_exceeded = False
        t_run_start = self._clock()

        async def skip(nid: str, reason: str, **extra: JsonValue) -> None:
            status[nid] = "skipped"
            await sink.emit(
                EventType.STEP_SKIPPED,
                {"node_id": nid, "function_id": nodes[nid].function_id, "reason": reason, **extra},
            )

        for gi, group in enumerate(plan.groups):
            if cancel_event is not None and cancel_event.is_set():
                cancelled = True
                for nid in group:
                    await skip(nid, "run_aborted")
                continue
            if budget_seconds is not None and (self._clock() - t_run_start) >= budget_seconds:
                budget_exceeded = True
                aborted = True
                for nid in group:
                    await skip(nid, "run_aborted")
                continue
            if aborted:
                for nid in group:
                    await skip(nid, "run_aborted")
                continue

            runnable: list[str] = []
            for nid in group:
                bad = sorted(d for d in nodes[nid].deps if status.get(d) in ("degraded", "failed", "skipped"))
                if bad:
                    await skip(nid, "dependency_unavailable", dependencies=list(bad))
                    if not self._registry.spec(nodes[nid].function_id).degradable:
                        aborted = True  # a required step cannot run: fail closed
                else:
                    runnable.append(nid)

            if not runnable:
                continue

            coros = [self._run_node(nodes[n], gi, ctx, bb, sink) for n in runnable]
            if cancel_event is not None:

                async def _gather_group(
                    _coros: list[Any] = coros,
                ) -> list[Literal["ok", "degraded", "failed"]]:
                    return list(await asyncio.gather(*_coros))

                group_task: asyncio.Task[Any] = asyncio.create_task(_gather_group())
                cancel_waiter: asyncio.Task[Any] = asyncio.create_task(cancel_event.wait())
                done, _ = await asyncio.wait({group_task, cancel_waiter}, return_when=asyncio.FIRST_COMPLETED)
                if cancel_waiter in done and not group_task.done():
                    group_task.cancel()
                    await asyncio.gather(group_task, return_exceptions=True)
                    cancelled = True
                    aborted = True
                    for nid in runnable:
                        await skip(nid, "run_aborted")
                    continue
                cancel_waiter.cancel()
                results = await group_task
            else:
                results = list(await asyncio.gather(*coros))

            for nid, res in zip(runnable, results, strict=True):
                status[nid] = res
                if res == "failed":
                    aborted = True

        failed = tuple(sorted(n for n, s in status.items() if s == "failed"))
        degraded = tuple(sorted(n for n, s in status.items() if s == "degraded"))
        skipped = tuple(sorted(n for n, s in status.items() if s == "skipped"))
        if cancelled:
            return RunOutcome("cancelled", failed, degraded, skipped, error_code="E_INTERRUPTED")
        if budget_exceeded:
            return RunOutcome("failed", failed, degraded, skipped, error_code="E_BUDGET")
        if aborted or failed:
            return RunOutcome("failed", failed, degraded, skipped)
        if degraded or skipped:
            return RunOutcome("completed_degraded", failed, degraded, skipped)
        return RunOutcome("completed")

    async def _run_node(
        self, node: PlanNode, group: int, ctx: RunContext, bb: Blackboard, sink: EventSink
    ) -> Literal["ok", "degraded", "failed"]:
        spec, impl = self._registry.get(node.function_id)
        base: dict[str, JsonValue] = {
            "node_id": node.node_id,
            "function_id": spec.id,
            "name": spec.name,
            "op": spec.op.value,
            "title": spec.trace_title,
            "prerequisite": node.prerequisite,
            "group": group,
        }
        await sink.emit(EventType.STEP_STARTED, base)
        t0 = self._clock()
        try:
            inputs = {k: bb.get(k) for k in spec.requires}
            ckey = (
                content_hash({"f": spec.id, "p": node.params, "i": inputs, "lv": ctx.ledger_version})
                if (spec.cacheable and self._cache)
                else None
            )
            cached = False
            out = self._cache.get(ckey) if (self._cache is not None and ckey is not None) else None
            if out is not None:
                cached = True
            else:
                async with asyncio.timeout(spec.timeout_ms / 1000):
                    out = await impl(ctx, node.params, inputs)
                if set(out) != set(spec.provides):
                    raise ContractError(f"{spec.id} returned {sorted(out)}, declared {sorted(spec.provides)}")
                canonical_json(out)  # must be canonicalisable (JSON-safe) before it touches the blackboard or cache
                if self._cache is not None and ckey is not None:
                    self._cache.put(ckey, out)
            for k, v in out.items():
                bb.put(k, v, spec.id)
        except asyncio.CancelledError:
            raise
        except Exception as exc:  # noqa: BLE001 - boundary: every failure becomes a typed event, never a crash of sibling steps
            dur = int((self._clock() - t0) * 1000)
            await sink.emit(
                EventType.STEP_FAILED,
                {**base, "error_code": _error_code(exc), "degraded": spec.degradable, "duration_ms": dur},
            )
            return "degraded" if spec.degradable else "failed"
        dur = int((self._clock() - t0) * 1000)
        await sink.emit(
            EventType.STEP_COMPLETED, {**base, "cached": cached, "duration_ms": dur, "provides": list(spec.provides)}
        )
        return "ok"
