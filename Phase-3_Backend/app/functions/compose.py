"""Category K (F099-F105): Role filter, narrator LLM/template, citations, uncertainty enforcer, export, audit."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Mapping
from typing import Any

from pydantic import JsonValue

from app.clients.models import AnonymousPayload
from app.fhir.mappers import export_format_bytes
from app.functions._common import FnContext, check_role, dict_of, json_out, ledger_dict
from app.viz.pooling import pool_and_suppress

CRSP = frozenset({"CLINICIAN", "RESEARCHER", "STUDENT", "PATIENT_MEDIATED"})
CS = frozenset({"CLINICIAN", "STUDENT"})

_BANNED_PHRASES = ("definitely", "proves", "diagnosed with", "you should take", "100% certain")
_HEDGING_WORDS = ("consistent with", "compatible with", "estimated", "likely", "may", "suggests", "inferred")
_UNKNOWN_WORDS = ("unknown", "not tested", "untested", "insufficient")
_NUM_RE = re.compile(r"(?<![A-Za-z_:])\b\d+(?:\.\d+)?(?:/\d+)?%?")


async def f099_role_policy_filter(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    lv = ledger_dict(inputs)
    filtered: dict[str, Any] = {
        "role": ctx.role,
        "intent": str(dict_of(inputs, "intent").get("label", "T01")),
        "ledger_version": int(lv.get("version", 1)),
        "hypotheses": list(dict_of(inputs, "lattice").get("hypotheses") or []),
        "verified_count": len(lv.get("variant_records", [])),
    }
    if ctx.role == "RESEARCHER":
        counts: dict[str, int] = {}
        for v in lv.get("variant_records", []):
            g = str(v.get("gene_symbol", "UNKNOWN")).upper()
            counts[g] = counts.get(g, 0) + 1
        filtered["pooled"] = pool_and_suppress(counts).model_dump(mode="json")
        filtered["deidentified"] = True
    elif ctx.role == "PATIENT_MEDIATED":
        filtered["hypotheses"] = [
            {"id": h.get("id"), "status": h.get("status")} for h in filtered["hypotheses"] if isinstance(h, dict)
        ]
    return {"filtered_payload": filtered}


async def f100_narrator_llm_deidentified(
    ctx: FnContext, params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    deid = dict_of(inputs, "deidentified_payload")
    payload = AnonymousPayload(
        intent=str(deid.get("intent", "T01")),
        role=ctx.role,
        headline_hint="Structured decision support summary",
        claims=(),
        hypotheses=(),
        unknowns=(),
        caveats=(),
        numbers=(str(deid.get("ledger_version", "1")),),
    )
    style = str(params.get("style") or ("plain" if ctx.role == "PATIENT_MEDIATED" else "clinical"))
    try:
        text = await ctx.narrator().narrate(payload, ctx.role, style)
        return {"narrator_text": {"text": text, "degraded": False}}
    except Exception:  # noqa: BLE001
        return {
            "narrator_text": {
                "text": f"Decision support summary for intent {payload.intent}; untested findings remain unknown.",
                "degraded": True,
            }
        }


async def f101_template_narrator(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    fp = dict_of(inputs, "filtered_payload")
    intent_lbl = str(fp.get("intent", "T01"))
    if ctx.role == "PATIENT_MEDIATED":
        text = (
            f"Summary for {intent_lbl}. The pattern may fit the reviewed notes. "
            "Relatives with no lab test stay unknown. This supports care talks and is not a diagnosis."
        )
    else:
        text = (
            f"Structured summary for {intent_lbl} (ledger v{fp.get('ledger_version', 1)}): "
            "findings appear consistent with listed evidence while untested relatives remain unknown."
        )
    return {"template_text": {"text": text, "offline": True}}


async def f102_citation_attacher(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CRSP)
    fp = dict_of(inputs, "filtered_payload")
    lv = ledger_dict(inputs)
    citations = [str(e["id"]) for e in lv.get("evidence_items", []) if "id" in e]
    return json_out({"cited_payload": {**fp, "citations": citations}})


