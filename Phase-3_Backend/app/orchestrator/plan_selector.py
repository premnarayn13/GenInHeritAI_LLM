"""Data-driven PlanSelector (F012) built on top of kernel `build_plan` (Part 8.4 & Pillar 3 Â§4.6)."""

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


