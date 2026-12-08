"""Shared execution context, error type, and boundary helpers for all 105 functions (layer-isolated)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field
from typing import Any, cast

from pydantic import BaseModel, ConfigDict, JsonValue

from app.clients.file_knowledge import FileKnowledgeClient
from app.clients.mock_bie import MockBieClient
from app.clients.mock_model import MockModelClient
from app.clients.mock_narrator import MockNarratorClient


class FnError(Exception):
    """Domain/execution error raised inside function modules with an Appendix C code."""

    def __init__(self, code: str, message: str = "") -> None:
        self.code = code
        super().__init__(message or code)


@dataclass(frozen=True)
class FnContext:
    """Layer-safe execution context passed into every function handler."""

    run_id: str
    role: str
    ledger_version: str
    services: Mapping[str, object] = field(default_factory=dict)

    def bie(self) -> Any:
        svc = self.services.get("bie")
        return svc if svc is not None else MockBieClient()

    def model(self) -> Any:
        svc = self.services.get("model")
        return svc if svc is not None else MockModelClient()

    def narrator(self) -> Any:
        svc = self.services.get("narrator")
        return svc if svc is not None else MockNarratorClient()

    def knowledge(self) -> Any:
        svc = self.services.get("knowledge")
        return svc if svc is not None else FileKnowledgeClient()


HandlerFn = Callable[
    [FnContext, Mapping[str, JsonValue], Mapping[str, JsonValue]],
    Awaitable[dict[str, JsonValue]],
]


class EmptyInput(BaseModel):
    model_config = ConfigDict(extra="allow")


def check_role(ctx: FnContext, allowed: frozenset[str]) -> None:
    if ctx.role not in allowed:
        raise FnError("E_POLICY", f"Role {ctx.role} not permitted")


def json_out(payload: dict[str, Any]) -> dict[str, JsonValue]:
    """Convert internal function Pydantic/dict outputs cleanly to kernel wire JsonValue dict."""
    return cast(dict[str, JsonValue], payload)


def param_int(params: Mapping[str, JsonValue], key: str, default: int) -> int:
    val = params.get(key)
    return val if isinstance(val, int) and not isinstance(val, bool) else default


def param_float(params: Mapping[str, JsonValue], key: str, default: float | None = None) -> float | None:
    val = params.get(key)
    return float(val) if isinstance(val, (int, float)) and not isinstance(val, bool) else default


def param_list(params: Mapping[str, JsonValue], key: str) -> list[Any]:
    val = params.get(key)
    return list(val) if isinstance(val, list) else []


def ledger_dict(inputs: Mapping[str, JsonValue]) -> dict[str, Any]:
    raw = inputs.get("ledger_view")
    if not isinstance(raw, dict):
        return {
            "family_id": "unknown",
            "version": 1,
            "individuals": [],
            "genomic_edges": [],
            "evidence_items": [],
            "variant_records": [],
            "phenotype_observations": [],
        }
    return cast(dict[str, Any], raw)


def dict_of(inputs: Mapping[str, JsonValue], key: str) -> dict[str, Any]:
    val = inputs.get(key)
    return cast(dict[str, Any], val) if isinstance(val, dict) else {}
