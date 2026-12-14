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


