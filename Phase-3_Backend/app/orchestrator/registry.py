"""Function registry: specs, implementations, startup validation."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pydantic import JsonValue

from .contracts import Op, Role

if TYPE_CHECKING:
    from .executor import RunContext

Impl = Callable[["RunContext", Mapping[str, JsonValue], Mapping[str, JsonValue]], Awaitable[dict[str, JsonValue]]]


@dataclass(frozen=True)
class FunctionSpec:
    id: str
    name: str
    op: Op
    roles: frozenset[Role]
    requires: tuple[str, ...] = ()
    provides: tuple[str, ...] = ()
    timeout_ms: int = 5000
    cacheable: bool = True
    degradable: bool = False
    envelope: bool = False
    trace_title: str = ""
    category: str = ""
    visible: bool = True
    side_effects: bool = False
    trace_detail: str = ""


class RegistryError(Exception):
    pass


class Registry:
    def __init__(self) -> None:
        self._items: dict[str, tuple[FunctionSpec, Impl]] = {}
        self._provider: dict[str, str] = {}

    def register(self, spec: FunctionSpec, impl: Impl) -> None:
        if spec.id in self._items:
            raise RegistryError(f"duplicate function id {spec.id}")
        if not spec.roles:
            raise RegistryError(f"{spec.id}: empty role set")
        if spec.timeout_ms <= 0:
            raise RegistryError(f"{spec.id}: timeout must be positive")
        for key in spec.provides:
            if key in self._provider:
                raise RegistryError(f"artifact {key!r} already provided by {self._provider[key]}")
            self._provider[key] = spec.id
        self._items[spec.id] = (spec, impl)

    def get(self, function_id: str) -> tuple[FunctionSpec, Impl]:
        try:
            return self._items[function_id]
        except KeyError:
            raise RegistryError(f"unknown function {function_id}") from None

    def spec(self, function_id: str) -> FunctionSpec:
        return self.get(function_id)[0]

    def provider_of(self, key: str) -> str | None:
        return self._provider.get(key)

    def ids(self) -> list[str]:
        return sorted(self._items)

    def validate(self, external_keys: frozenset[str]) -> None:
        """Every required key has a provider (or is external) and the provider graph is acyclic."""
        graph: dict[str, set[str]] = {}
        for fid, (spec, _) in self._items.items():
            deps: set[str] = set()
            for key in spec.requires:
                if key in external_keys:
                    continue
                prov = self._provider.get(key)
                if prov is None:
                    raise RegistryError(f"{fid} requires {key!r} but nothing provides it")
                deps.add(prov)
            graph[fid] = deps
        state: dict[str, int] = {}

        def visit(node: str, path: tuple[str, ...]) -> None:
            if state.get(node) == 2:
                return
            if state.get(node) == 1:
                raise RegistryError("provider cycle: " + " -> ".join((*path, node)))
            state[node] = 1
            for dep in sorted(graph[node]):
                visit(dep, (*path, node))
            state[node] = 2

        for fid in sorted(graph):
            visit(fid, ())

    def stats(self) -> dict[str, int]:
        out: dict[str, int] = {"total": len(self._items), "envelope": 0}
        for spec, _ in self._items.values():
            out[spec.op.value] = out.get(spec.op.value, 0) + 1
            out["envelope"] += int(spec.envelope)
        return out
