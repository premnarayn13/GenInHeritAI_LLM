"""Injected ID provider with typed domain prefixes (Part 4.1)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

from ulid import ULID

FamilyId = str
UserId = str
ConversationId = str
MessageId = str
RunId = str
IngestionId = str
LedgerId = str
InsightId = str
ClaimId = str
EventId = str
IndividualId = str
CohortId = str
JobId = str

_PREFIX_MAP: dict[str, str] = {
    "family": "fam_",
    "user": "usr_",
    "conversation": "cnv_",
    "message": "msg_",
    "run": "run_",
    "ingestion": "ing_",
    "ledger": "led_",
    "insight": "ins_",
    "claim": "clm_",
    "event": "ev_",
    "individual": "ind_",
    "variant": "var_",
    "phenotype": "phe_",
    "evidence": "evi_",
    "edge": "edg_",
    "cohort": "coh_",
    "job": "job_",
}


class IdProvider(Protocol):
    """Generate prefixed unique IDs."""

    def new(self, kind: str) -> str: ...


@dataclass
class UlidIdProvider:
    """Production ULID generator with domain prefixes."""

    def new(self, kind: str) -> str:
        prefix = _PREFIX_MAP.get(kind)
        if prefix is None:
            raise ValueError(f"Unknown entity kind for ID generation: {kind!r}")
        return f"{prefix}{ULID()!s}"


@dataclass
class SequentialIdProvider:
    """Deterministic sequential ID generator for tests."""

    _counters: dict[str, int] = field(default_factory=dict)

    def new(self, kind: str) -> str:
        prefix = _PREFIX_MAP.get(kind)
        if prefix is None:
            raise ValueError(f"Unknown entity kind for ID generation: {kind!r}")
        n = self._counters.get(kind, 0) + 1
        self._counters[kind] = n
        return f"{prefix}{n:026d}"
