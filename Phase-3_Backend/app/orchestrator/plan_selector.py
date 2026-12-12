"""Data-driven PlanSelector (F012) built on top of kernel `build_plan` (Part 8.4 & Pillar 3 §4.6)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, JsonValue

from app.orchestrator.contracts import Plan, Role
from app.orchestrator.domain import Intent
from app.orchestrator.planner import build_plan
from app.orchestrator.registry import Registry

# Explicit external keys injected into Blackboard by envelope before execution starts
INITIAL_BLACKBOARD_KEYS: frozenset[str] = frozenset(
    {
        "principal",
        "question",
        "intent",
        "entities",
        "family_context",
        "ledger_view",
        "insight_flags",
        "role_policy",
        "session_context",
    }
)


class PlanSelectionResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    plan: Plan | None = None
    selected_ids: tuple[str, ...] = ()
    reasons: dict[str, str] = {}
    caveats: tuple[str, ...] = ()
    needs_data: bool = False
    cap: int = 8
    mvc_missing: tuple[str, ...] = ()


class PlanSelector:
    """Loads `plans.yaml` data and constructs validated deterministic plans for all 48 role x intent cells."""

    def __init__(self, plans_path: Path, registry: Registry) -> None:
        self._registry = registry
        raw: dict[str, Any] = yaml.safe_load(plans_path.read_text(encoding="utf-8"))
        self._base_plans: dict[str, dict[str, list[str]]] = raw["base_plans"]
        self._conditionals: list[dict[str, Any]] = raw["conditionals"]
        self._role_overlays: dict[str, dict[str, Any]] = raw["role_overlays"]

    def validate_yaml_against_registry(self) -> None:
        """Startup assertion: every function ID referenced in YAML exists in Registry."""
        for intent_key, spec in self._base_plans.items():
            for fid in (*spec["required"], *spec["optional"]):
                self._registry.spec(fid)
            _ = Intent(intent_key)
        for cond in self._conditionals:
            for field in ("require", "add", "promote", "remove"):
                for fid in cond.get(field, []):
                    self._registry.spec(fid)
            if "stop_after" in cond:
                self._registry.spec(str(cond["stop_after"]))

    def _dependencies_allowed(self, fid: str, role: Role) -> bool:
        """Check `fid` and all transitive prerequisite providers are allowed for `role`."""
        visited: set[str] = set()
        stack = [fid]
        while stack:
            cur = stack.pop()
            if cur in visited:
                continue
            visited.add(cur)
            spec = self._registry.spec(cur)
            if role not in spec.roles:
                return False
            for req in spec.requires:
                if req in INITIAL_BLACKBOARD_KEYS:
                    continue
                prov = self._registry.provider_of(req)
                if prov is None:
                    return False
                stack.append(prov)
        return True

    def select(
        self,
        *,
        role: Role,
        intent: Intent,
        entities: dict[str, Any] | None = None,
        family_state: dict[str, Any] | None = None,
        user_flags: dict[str, bool] | None = None,
        question: str = "",
    ) -> PlanSelectionResult:
        """Execute deterministic selection algorithm (steps 1-9 of Part 8.4 / Pillar 3 §4.6)."""
        if intent == Intent.OUT_OF_SCOPE:
            return PlanSelectionResult(selected_ids=(), reasons={}, caveats=("out_of_scope",))

        state = dict(family_state or {})
        flags = dict(user_flags or {})
        ents = dict(entities or {})
        deep_mode = bool(flags.get("deep_mode", False))
        cap = 12 if deep_mode else 8

        # Merge user flags cleanly into conditional evaluation state
        eval_state: dict[str, bool] = {
            **{k: bool(v) for k, v in state.items()},
            "want_chart": bool(flags.get("want_chart", False) or ents.get("output_preferences")),
            "want_export": bool(flags.get("want_export", False)),
            "deep_mode": deep_mode,
        }

        # Step 1: Base plan
        base = self._base_plans[intent.value]
        required: list[str] = list(base["required"])
        optional: list[str] = list(base["optional"])
        reasons: dict[str, str] = {}
        caveats: list[str] = []

        # T06 CALCULATE chooses specific computing function named by the question
        if intent == Intent.T06:
            q_lower = question.lower()
            if "kinship" in q_lower:
                required = ["F027"]
            elif "mendelian" in q_lower:
                required = ["F049"]
            elif "peeling" in q_lower or "carrier" in q_lower:
                required = ["F051"]
            elif "penetrance" in q_lower:
                required = ["F053"]
            elif "recurrence" in q_lower:
                required = ["F060"]
            else:
                required = ["F028"]
        elif intent == Intent.T08 and re.search(r"\bgenes?\b", question.lower()):
            required = ["F078", "F090"]

        for fid in required:
            reasons[fid] = f"Required core step for {intent.value}"
        for fid in optional:
            reasons.setdefault(fid, f"Standard supporting step for {intent.value}")

        removed_by_rule: set[str] = set()

        # Step 2: Conditional rules C01-C17 in exact order
        for rule in self._conditionals:
            if not eval_state.get(str(rule["flag"]), False):
                continue
            rid = str(rule["id"])
            r_reason = str(rule["reason"])
            if "stop_after" in rule:
                stop_fid = str(rule["stop_after"])
                if self._dependencies_allowed(stop_fid, role):
                    plan = build_plan(
                        self._registry,
                        [stop_fid],
                        role,
                        INITIAL_BLACKBOARD_KEYS,
                        reasons={stop_fid: r_reason},
                    )
                    return PlanSelectionResult(
                        plan=plan,
                        selected_ids=(stop_fid,),
                        reasons={stop_fid: r_reason},
                        caveats=("NEEDS_DATA",),
                        needs_data=True,
                        cap=cap,
                        mvc_missing=tuple(str(x) for x in state.get("mvc_missing", ["minimum_pedigree_records"])),
                    )
                return PlanSelectionResult(
                    selected_ids=(),
                    reasons={},
                    caveats=("NEEDS_DATA",),
                    needs_data=True,
                    cap=cap,
                    mvc_missing=tuple(str(x) for x in state.get("mvc_missing", ["minimum_pedigree_records"])),
                )

            for rem in rule.get("remove", []):
                removed_by_rule.add(rem)
                if rem in required:
                    required.remove(rem)
                if rem in optional:
                    optional.remove(rem)
            for req_fid in rule.get("require", []):
                if req_fid not in removed_by_rule and req_fid not in required:
                    required.insert(0, req_fid)
                reasons[req_fid] = f"[{rid}] {r_reason}"
            for prom_fid in rule.get("promote", []):
                if prom_fid not in removed_by_rule:
                    if prom_fid in optional:
                        optional.remove(prom_fid)
                    optional.insert(0, prom_fid)
                    reasons[prom_fid] = f"[{rid}] {r_reason}"
            for add_fid in rule.get("add", []):
                if add_fid not in removed_by_rule and add_fid not in required and add_fid not in optional:
                    optional.insert(0, add_fid)
                    reasons[add_fid] = f"[{rid}] {r_reason}"
            if rid in ("C04", "C11"):
                caveats.append(rid)

        # Step 3: Role overlay
        overlay = self._role_overlays.get(role.value, {})
        overlay_remove = set(overlay.get("remove", [])) | removed_by_rule
        overlay_add = list(overlay.get("add_by_intent", {}).get(intent.value, [])) + list(overlay.get("always_add", []))
        for fid in overlay_add:
            if fid not in overlay_remove and fid not in required and fid not in optional:
                optional.insert(0, fid)
                reasons.setdefault(fid, f"Role overlay for {role.value}")

        # Step 4: Policy filter (role allow-list + transitive prerequisites + overlay exclusions)
        req_filtered = [f for f in required if f not in overlay_remove and self._dependencies_allowed(f, role)]
        opt_filtered = [
            f
            for f in optional
            if f not in overlay_remove and f not in req_filtered and self._dependencies_allowed(f, role)
        ]

        # Step 6: Budget trim (keep required, trim optional to cap)
        selected: list[str] = list(dict.fromkeys(req_filtered))
        for fid in opt_filtered:
            if len(selected) >= cap:
                break
            if fid not in selected:
                selected.append(fid)

        # Step 7: Top up to at least 5 from role-safe fallback pool
        if len(selected) < 5:
            role_topup = overlay.get("topup", [])
            fallback_pool = [
                *role_topup,
                "F014",
                "F017",
                "F020",
                "F049",
                "F071",
                "F075",
                "F076",
                "F077",
                "F078",
                "F082",
                "F088",
                "F090",
                "F093",
                "F096",
                "F098",
                "F101",
            ]
            for cand in fallback_pool:
                if len(selected) >= 5:
                    break
                if cand not in overlay_remove and cand not in selected and self._dependencies_allowed(cand, role):
                    selected.append(cand)
                    reasons.setdefault(cand, f"Explanatory/visual companion step for {role.value}")

        # Enforce F104 (export) does not conflict if role disallows, and canonical order-independent sorting
        step_params: dict[str, dict[str, JsonValue]] = {}
        if role == Role.RESEARCHER and "F014" in selected:
            step_params["F014"] = {"deidentified": True}
        if role == Role.PATIENT_MEDIATED and "F091" in selected:
            step_params["F091"] = {"simplified": True}
        if role == Role.STUDENT:
            for fid in selected:
                step_params[fid] = {**step_params.get(fid, {}), "pedagogical_note": True}

        ordered_selected = tuple(sorted(selected))
        plan = build_plan(
            self._registry,
            ordered_selected,
            role,
            INITIAL_BLACKBOARD_KEYS,
            params=step_params,
            reasons=reasons,
        )
        return PlanSelectionResult(
            plan=plan,
            selected_ids=ordered_selected,
            reasons={fid: reasons.get(fid, "Selected") for fid in ordered_selected},
            caveats=tuple(sorted(set(caveats))),
            needs_data=False,
            cap=cap,
        )
