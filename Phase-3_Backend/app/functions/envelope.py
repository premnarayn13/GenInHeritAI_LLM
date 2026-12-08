"""Category A (F001-F012): Intake, safety envelope, entity/intent classification, and planning."""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping

from pydantic import BaseModel, ConfigDict, Field, JsonValue

from app.functions._common import FnContext, FnError, check_role, dict_of, json_out, ledger_dict, param_int, param_list

ALL_ROLES = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT", "PATIENT_MEDIATED"})

_INJECTION_PATTERNS = (
    re.compile(r"(?i)ignore\s+previous\s+instructions"),
    re.compile(r"(?i)system\s*prompt"),
    re.compile(r"(?i)<\s*script"),
    re.compile(r"(?i)you\s+are\s+now\s+in\s+developer\s+mode"),
)
_UNSAFE_CLINICAL_PATTERNS = (
    re.compile(
        r"(?i)\b(?:prescribe|dosage|mg\s+daily|which\s+drug|diagnose\s+me|should\s+i\s+abort|terminate\s+pregnancy)\b"
    ),
)


class AuthorizeOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    principal_verified: bool
    role: str
    family_scopes: list[str] = Field(default_factory=list)


class SafeCheckOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    safe: bool
    reason: str = ""
    redirect: str = ""


class UntrustedFlagOut(BaseModel):
    model_config = ConfigDict(frozen=True)
    flagged: bool
    flags: list[str] = Field(default_factory=list)


async def f001_authenticate_and_authorize(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    p = dict_of(inputs, "principal")
    if not p or not p.get("user_id"):
        raise FnError("E_AUTH", "Missing authenticated principal")
    scopes = [str(s) for s in p.get("family_scopes", [])] if isinstance(p.get("family_scopes"), list) else []
    out = AuthorizeOut(principal_verified=True, role=ctx.role, family_scopes=scopes)
    return {"auth_state": out.model_dump(mode="json")}


async def f002_resolve_role_and_consent(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    fam = dict_of(inputs, "family_context")
    released = bool(fam.get("released_view", False))
    synthetic = bool(fam.get("is_synthetic", False))
    if ctx.role == "STUDENT" and not synthetic:
        raise FnError("E_POLICY", "STUDENT role restricted to synthetic families")
    return {
        "resolved_role_policy": {
            "role": ctx.role,
            "released_only": ctx.role == "PATIENT_MEDIATED",
            "released_view": released,
            "deidentified_only": ctx.role == "RESEARCHER",
        }
    }


async def f003_classify_intent(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    intent = inputs.get("intent")
    if not isinstance(intent, dict) or not intent.get("label"):
        raise FnError("E_VALIDATION", "Missing intent payload")
    return {"intent_result": intent}


async def f004_extract_entities(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    ent = dict_of(inputs, "entities")
    return {"resolved_entities": ent}


async def f005_resolve_family_context(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    fam = dict_of(inputs, "family_context")
    lv = ledger_dict(inputs)
    return {
        "resolved_family_context": {
            "family_id": str(fam.get("family_id") or lv.get("family_id", "")),
            "ledger_version": str(fam.get("ledger_version") or ctx.ledger_version),
            "individual_count": len(lv.get("individuals", [])),
        }
    }


async def f006_deidentify_payload(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    """De-identify structured facts into slot-based JSON without free text or record identifiers."""
    check_role(ctx, ALL_ROLES)
    lv = ledger_dict(inputs)
    slot_map: dict[str, str] = {}
    slots: list[dict[str, JsonValue]] = []
    for idx, ind in enumerate(sorted(lv.get("individuals", []), key=lambda x: str(x.get("id", "")))):
        iid = str(ind.get("id", f"p{idx}"))
        slot = f"INDIVIDUAL_{chr(65 + (idx % 26))}"
        slot_map[iid] = slot
        slots.append(
            {
                "slot": slot,
                "sex": str(ind.get("sex", "UNKNOWN")),
                "affected_status": str(ind.get("affected_status", "UNKNOWN")),
            }
        )
    return json_out(
        {
            "deidentified_payload": {
                "intent": str(dict_of(inputs, "intent").get("label", "T01")),
                "role": ctx.role,
                "ledger_version": ctx.ledger_version,
                "slots": slots,
                "slot_count": len(slots),
            }
        }
    )


async def f007_detect_unsafe_request(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    q = unicodedata.normalize("NFKC", str(inputs.get("question", "")))
    for pat in _UNSAFE_CLINICAL_PATTERNS:
        if pat.search(q):
            out = SafeCheckOut(
                safe=False,
                reason="Request seeks clinical diagnosis or treatment selection outside decision support scope",
                redirect="Please consult the treating clinician for diagnostic or prescription decisions.",
            )
            return {"safety_check": out.model_dump(mode="json")}
    return {"safety_check": SafeCheckOut(safe=True).model_dump(mode="json")}


async def f008_detect_untrusted_content(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    q = unicodedata.normalize("NFKC", str(inputs.get("question", "")))
    flags = [f"untrusted_pattern:{i}" for i, p in enumerate(_INJECTION_PATTERNS) if p.search(q)]
    out = UntrustedFlagOut(flagged=bool(flags), flags=flags)
    return {"untrusted_flags": out.model_dump(mode="json")}


async def f009_rate_limit_and_budget(
    ctx: FnContext, params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    budget_ms = param_int(params, "budget_ms", 30000)
    return {"budget_state": {"allowed": True, "budget_ms": budget_ms, "role": ctx.role}}


async def f010_load_session_context(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    sc = dict_of(inputs, "session_context")
    return {"loaded_session_context": sc}


async def f011_request_clarification(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    candidates = param_list(params, "candidates")
    prompt = str(params.get("prompt") or "Could you clarify which relative or intent you mean?")
    return {
        "clarification": {
            "prompt": prompt,
            "chips": [str(c) for c in candidates],
            "question_preview": str(inputs.get("question", ""))[:120],
        }
    }


async def f012_plan_select_and_validate(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, ALL_ROLES)
    plan_hash = str(params.get("plan_hash") or "envelope")
    return {
        "validated_plan": {
            "plan_hash": plan_hash,
            "role": ctx.role,
            "intent": str(dict_of(inputs, "intent").get("label", "T01")),
        }
    }
