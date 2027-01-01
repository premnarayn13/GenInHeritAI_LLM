"""Category F (F061-F068): Neural model operations (Tier 2), constrained decoding, self-verify & repair."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from pydantic import JsonValue

from app.clients.models import (
    Deduction,
    Draft,
    GenerateRequest,
    LatticeResult,
    PedigreeGraph,
    PeelResult,
    RepairRequest,
    TokenRenderRequest,
    Violation,
)
from app.functions._common import FnContext, FnError, check_role, dict_of, json_out, ledger_dict, param_int

CS = frozenset({"CLINICIAN", "STUDENT"})


async def f061_load_family_adapter(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    try:
        handle = await ctx.model().load_adapter(str(lv.get("family_id", "fam")), int(lv.get("version", 1)))
    except Exception as exc:
        raise FnError("E_TIER2", f"Adapter load failed: {type(exc).__name__}") from exc
    return {"adapter_handle": handle.model_dump(mode="json")}


async def f062_build_prompt_tokens(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    graph = await ctx.bie().build_pedigree(lv)
    lat = LatticeResult.model_validate(dict_of(inputs, "lattice"))
    peel = PeelResult.model_validate(dict_of(inputs, "posteriors"))
    req = TokenRenderRequest(
        graph=graph,
        lattice=lat,
        posteriors=peel,
        question=str(inputs.get("question", "")),
    )
    rendered = await ctx.bie().render_tokens(req)
    return {"prompt_tokens": rendered.model_dump(mode="json")}


async def f063_geninherit_generate_structured(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    """Tier 2 INFER: always degradable per Part 8.5 (returns deterministic draft fallback on E_TIER2)."""
    check_role(ctx, CS)
    pt = dict_of(inputs, "prompt_tokens")
    lat = dict_of(inputs, "lattice")
    post = dict_of(inputs, "posteriors")
    if not pt:
        lv = ledger_dict(inputs)
        graph: PedigreeGraph = await ctx.bie().build_pedigree(lv)
        lat_obj = LatticeResult.model_validate(lat)
        peel_obj = PeelResult.model_validate(post)
        rendered = await ctx.bie().render_tokens(
            TokenRenderRequest(
                graph=graph, lattice=lat_obj, posteriors=peel_obj, question=str(inputs.get("question", ""))
            )
        )
        pt = rendered.model_dump(mode="json")

    masks = dict_of(inputs, "decode_masks")
    req = GenerateRequest(
        prompt_tokens=str(pt.get("tokens", "")),
        side_channels=dict(pt.get("side_channels") or {}),
        forbidden_tokens=tuple(masks.get("forbidden_tokens", ())),
    )
    try:
        draft = await ctx.model().generate_structured(req)
        return {"model_draft": {**draft.model_dump(mode="json"), "degraded": False}}
    except Exception as exc:
        raise FnError("E_TIER2", f"Tier 2 generation failed: {type(exc).__name__}") from exc


async def f064_constrained_decode_masks(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lat = dict_of(inputs, "lattice")
    excluded = [
        str(h["id"]) for h in lat.get("hypotheses", []) if isinstance(h, dict) and h.get("status") == "IMPOSSIBLE"
    ]
    forbidden: list[str] = []
    for m in excluded:
        forbidden.append(f"EXCLUDE_VIOLATION:{m}")
        forbidden.append(f"[H:{m}:CONFIRMED]")
        forbidden.append(f"[H:{m}:COMPATIBLE]")
    return json_out({"decode_masks": {"forbidden_tokens": forbidden, "blocked_modes": excluded}})


async def f065_self_verify_audit(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lv = ledger_dict(inputs)
    draft_raw = dict_of(inputs, "model_draft")
    ded_raw = draft_raw.get("deduction")
    ded = Deduction.model_validate(ded_raw) if isinstance(ded_raw, dict) else Deduction()
    violations = await ctx.bie().validate_output(ded, lv)
    return {
        "audit_result": {
            "passed": not violations,
            "violation_count": len(violations),
            "violations": [v.model_dump(mode="json") for v in violations],
        }
    }


async def f066_repair_pass(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    """Tier 2 INFER: repair draft using deterministic Tier-1 overrides (Tier 1 always overwrites!)."""
    check_role(ctx, CS)
    draft_raw = dict_of(inputs, "model_draft")
    audit_raw = dict_of(inputs, "audit_result")
    lat_raw = dict_of(inputs, "lattice")
    post_raw = dict_of(inputs, "posteriors")

    draft = (
        Draft.model_validate({k: v for k, v in draft_raw.items() if k != "degraded"})
        if draft_raw
        else Draft(deduction=Deduction())
    )
    violations = tuple(Violation.model_validate(v) for v in audit_raw.get("violations", []) if isinstance(v, dict))
    overrides: dict[str, JsonValue] = {}
    if lat_raw.get("hypotheses"):
        overrides["hypotheses"] = lat_raw["hypotheses"]
    if post_raw.get("posteriors"):
        overrides["posteriors"] = post_raw["posteriors"]

    repaired = await ctx.model().repair(
        RepairRequest(draft=draft, violations=violations, deterministic_overrides=overrides)
    )
    # Enforce Tier 1 overwrite invariant regardless of model return
    ded_dict: dict[str, Any] = repaired.deduction.model_dump(mode="json")
    if lat_raw.get("hypotheses"):
        ded_dict["hypotheses"] = lat_raw["hypotheses"]
    if post_raw.get("posteriors"):
        ded_dict["posteriors"] = post_raw["posteriors"]
    return {"deduction": ded_dict}


async def f067_confidence_calibrator(
    ctx: FnContext, _params: Mapping[str, JsonValue], inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    lat = dict_of(inputs, "lattice")
    margin = float(lat.get("margin", 0.0))
    cal = round(min(0.99, max(0.05, 0.5 + 0.45 * margin)), 4)
    return {"calibrated_confidence": {"confidence": cal, "lattice_margin": margin}}


async def f068_model_selector(
    ctx: FnContext, params: Mapping[str, JsonValue], _inputs: Mapping[str, JsonValue]
) -> dict[str, JsonValue]:
    check_role(ctx, CS)
    target_ms = param_int(params, "latency_target_ms", 4000)
    rung = "84M" if target_ms < 5000 else "248M"
    return {"selected_model_rung": {"rung": rung, "latency_target_ms": target_ms}}
