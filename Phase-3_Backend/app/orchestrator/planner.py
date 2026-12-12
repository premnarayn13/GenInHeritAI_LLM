"""Deterministic plan construction: closure, policy check, topological layering, plan hash."""

from __future__ import annotations

from collections.abc import Mapping, Sequence

from pydantic import JsonValue

from .canon import content_hash
from .contracts import Plan, PlanError, PlanNode, PolicyError, Role
from .registry import Registry


def build_plan(
    registry: Registry,
    selected: Sequence[str],
    role: Role,
    initial_keys: frozenset[str],
    params: Mapping[str, Mapping[str, JsonValue]] | None = None,
    reasons: Mapping[str, str] | None = None,
) -> Plan:
    params = params or {}
    reasons = reasons or {}
    chosen: dict[str, bool] = {}  # function_id -> is_prerequisite
    for fid in selected:
        registry.spec(fid)  # raises RegistryError for unknown ids
        chosen.setdefault(fid, False)

    # dependency closure (fixpoint); providers are unique by registry construction
    changed = True
    while changed:
        changed = False
        available = set(initial_keys)
        for fid in chosen:
            available.update(registry.spec(fid).provides)
        for fid in sorted(chosen):
            for key in registry.spec(fid).requires:
                if key in available:
                    continue
                prov = registry.provider_of(key)
                if prov is None:
                    raise PlanError(f"{fid} requires {key!r}; no provider and not an initial key")
                if prov not in chosen:
                    chosen[prov] = True
                    changed = True
                    available.update(registry.spec(prov).provides)

    for fid in chosen:  # policy check covers prerequisites too
        if role not in registry.spec(fid).roles:
            raise PolicyError(f"role {role.value} may not invoke {fid}")

    provides_of: dict[str, str] = {k: f for f in chosen for k in registry.spec(f).provides}
    deps: dict[str, tuple[str, ...]] = {}
    for fid in chosen:
        d = {provides_of[k] for k in registry.spec(fid).requires if k in provides_of}
        d.discard(fid)
        deps[fid] = tuple(sorted(d))

    remaining = set(chosen)
    done: set[str] = set()
    groups: list[tuple[str, ...]] = []
    while remaining:
        layer = sorted(f for f in remaining if all(d in done for d in deps[f]))
        if not layer:
            raise PlanError("cycle detected while layering plan")
        groups.append(tuple(layer))
        done.update(layer)
        remaining.difference_update(layer)

    nodes = tuple(
        PlanNode(
            node_id=fid,
            function_id=fid,
            params=dict(params.get(fid, {})),
            deps=deps[fid],
            prerequisite=chosen[fid],
            reason=reasons.get(fid, "prerequisite" if chosen[fid] else ""),
        )
        for g in groups
        for fid in g
    )
    plan_hash = content_hash(
        {"role": role.value, "nodes": [n.model_dump(mode="json") for n in nodes], "groups": groups}
    )
    return Plan(nodes=nodes, groups=tuple(groups), plan_hash=plan_hash)
