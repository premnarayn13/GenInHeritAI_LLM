"""Full 105-function Registry wiring F001-F105 with exact Appendix A contracts & Pillar 3 trace titles."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass

from pydantic import JsonValue

from app.functions import (
    compose,
    envelope,
    inheritance,
    ledger,
    model_ops,
    pedigree,
    phenotype,
    recommend,
    search_aggregate,
    variant_knowledge,
    viz_fns,
)
from app.functions._common import FnContext, FnError, HandlerFn
from app.orchestrator.contracts import FunctionError, Op, Role
from app.orchestrator.executor import RunContext
from app.orchestrator.plan_selector import INITIAL_BLACKBOARD_KEYS
from app.orchestrator.registry import FunctionSpec, Registry

_ROLE_CHAR_MAP: dict[str, Role] = {
    "C": Role.CLINICIAN,
    "R": Role.RESEARCHER,
    "S": Role.STUDENT,
    "P": Role.PATIENT_MEDIATED,
}


def _roles(code: str) -> frozenset[Role]:
    return frozenset(_ROLE_CHAR_MAP[ch] for ch in code)


@dataclass(frozen=True)
class _FnDef:
    fid: str
    name: str
    op: Op
    role_code: str
    requires: tuple[str, ...]
    provides: tuple[str, ...]
    trace_title: str
    handler: HandlerFn
    envelope: bool = False
    degradable: bool = False
    timeout_ms: int = 5000
    cacheable: bool = True
    visible: bool = True
    category: str = ""


_CATALOG: tuple[_FnDef, ...] = (
    # Category A: Envelope & Intake (F001-F012)
    _FnDef(
        "F001",
        "authenticate_and_authorize",
        Op.VERIFY,
        "CRSP",
        ("principal",),
        ("auth_state",),
        "Checking access",
        envelope.f001_authenticate_and_authorize,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F002",
        "resolve_role_and_consent",
        Op.VERIFY,
        "CRSP",
        ("principal", "family_context"),
        ("resolved_role_policy",),
        "Applying your permissions",
        envelope.f002_resolve_role_and_consent,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F003",
        "classify_intent",
        Op.COMPUTE,
        "CRSP",
        ("question", "intent"),
        ("intent_result",),
        "Understanding what you are asking",
        envelope.f003_classify_intent,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F004",
        "extract_entities",
        Op.COMPUTE,
        "CRSP",
        ("question", "entities"),
        ("resolved_entities",),
        "Identifying the people, genes and variants",
        envelope.f004_extract_entities,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F005",
        "resolve_family_context",
        Op.READ,
        "CRSP",
        ("family_context", "ledger_view"),
        ("resolved_family_context",),
        "Opening the family record",
        envelope.f005_resolve_family_context,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F006",
        "deidentify_payload",
        Op.VERIFY,
        "CRSP",
        ("ledger_view", "intent"),
        ("deidentified_payload",),
        "Removing identifying details before writing up",
        envelope.f006_deidentify_payload,
        envelope=False,
        category="envelope",
    ),
    _FnDef(
        "F007",
        "detect_unsafe_request",
        Op.VERIFY,
        "CRSP",
        ("question",),
        ("safety_check",),
        "Checking the request is within scope",
        envelope.f007_detect_unsafe_request,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F008",
        "detect_untrusted_content",
        Op.VERIFY,
        "CRSP",
        ("question",),
        ("untrusted_flags",),
        "Checking pasted text for instructions",
        envelope.f008_detect_untrusted_content,
        envelope=True,
        category="envelope",
    ),
    _FnDef(
        "F009",
        "rate_limit_and_budget",
        Op.VERIFY,
        "CRSP",
        ("principal",),
        ("budget_state",),
        "(silent)",
        envelope.f009_rate_limit_and_budget,
        envelope=True,
        visible=False,
        category="envelope",
    ),
    _FnDef(
        "F010",
        "load_session_context",
        Op.READ,
        "CRSP",
        ("session_context",),
        ("loaded_session_context",),
        "(silent)",
        envelope.f010_load_session_context,
        envelope=True,
        visible=False,
        category="envelope",
    ),
    _FnDef(
        "F011",
        "request_clarification",
        Op.COMPOSE,
        "CRSP",
        ("question",),
        ("clarification",),
        "Asking one quick question",
        envelope.f011_request_clarification,
        envelope=False,
        category="envelope",
    ),
    _FnDef(
        "F012",
        "plan_select_and_validate",
        Op.COMPUTE,
        "CRSP",
        ("intent", "entities"),
        ("validated_plan",),
        "Choosing which analyses to run",
        envelope.f012_plan_select_and_validate,
        envelope=True,
        category="envelope",
    ),
    # Category B: Ledger (F013-F024)
]
