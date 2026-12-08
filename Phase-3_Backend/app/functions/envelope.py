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


