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
    forbidden = [f"EXCLUDE_VIOLATION:{m}" for m in excluded]
    return json_out({"decode_masks": {"forbidden_tokens": forbidden, "blocked_modes": excluded}})


