"""Run lifecycle state machine (Part 2.3) and shared domain enumerations/models."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, JsonValue

from app.core.errors import InvalidTransition


class Intent(StrEnum):
    T01 = "T01"
    T02 = "T02"
    T03 = "T03"
    T04 = "T04"
    T05 = "T05"
    T06 = "T06"
    T07 = "T07"
    T08 = "T08"
    T09 = "T09"
    T10 = "T10"
    T11 = "T11"
    T12 = "T12"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


class ScopeType(StrEnum):
    INDIVIDUAL = "INDIVIDUAL"
    FAMILY = "FAMILY"
    COHORT = "COHORT"


class RunStatus(StrEnum):
    QUEUED = "queued"
    PLANNING = "planning"
    AWAITING_CLARIFICATION = "awaiting_clarification"
    RUNNING = "running"
    COMPLETED = "completed"
    COMPLETED_DEGRADED = "completed_degraded"
    FAILED = "failed"
    CANCELLED = "cancelled"


_ALLOWED_TRANSITIONS: dict[RunStatus, frozenset[RunStatus]] = {
    RunStatus.QUEUED: frozenset({RunStatus.PLANNING, RunStatus.CANCELLED, RunStatus.FAILED}),
    RunStatus.PLANNING: frozenset(
        {
            RunStatus.AWAITING_CLARIFICATION,
            RunStatus.RUNNING,
            RunStatus.COMPLETED,
            RunStatus.FAILED,
            RunStatus.CANCELLED,
        }
    ),
    RunStatus.AWAITING_CLARIFICATION: frozenset(
        {
            RunStatus.PLANNING,
            RunStatus.CANCELLED,
            RunStatus.FAILED,
        }
    ),
    RunStatus.RUNNING: frozenset(
        {
            RunStatus.COMPLETED,
            RunStatus.COMPLETED_DEGRADED,
            RunStatus.FAILED,
            RunStatus.CANCELLED,
        }
    ),
    RunStatus.COMPLETED: frozenset(),
    RunStatus.COMPLETED_DEGRADED: frozenset(),
    RunStatus.FAILED: frozenset(),
    RunStatus.CANCELLED: frozenset(),
}

TERMINAL_RUN_STATUSES: frozenset[RunStatus] = frozenset(
    {
        RunStatus.COMPLETED,
        RunStatus.COMPLETED_DEGRADED,
        RunStatus.FAILED,
        RunStatus.CANCELLED,
    }
)


def validate_transition(current: RunStatus, target: RunStatus) -> RunStatus:
    """Validate run status transition per Part 2.3 state machine."""
    if target not in _ALLOWED_TRANSITIONS[current]:
        raise InvalidTransition(current.value, target.value)
    return target


class EpistemicState(StrEnum):
    VERIFIED_PRESENT = "VERIFIED_PRESENT"
    VERIFIED_ABSENT = "VERIFIED_ABSENT"
    CONFLICTING = "CONFLICTING"
    STRICT_UNKNOWN = "STRICT_UNKNOWN"


class UnknownSubtype(StrEnum):
    UNTESTED_LIVING = "UNTESTED_LIVING"
    UNTESTED_DECEASED = "UNTESTED_DECEASED"
    NONINFORMATIVE_ASSAY = "NONINFORMATIVE_ASSAY"
    LOW_QUALITY = "LOW_QUALITY"
    ANECDOTAL_ONLY = "ANECDOTAL_ONLY"


class EvidenceTier(StrEnum):
    T1 = "T1"
    T2 = "T2"
    T3 = "T3"
    T4 = "T4"
    T5 = "T5"


class EdgeType(StrEnum):
    NUCLEAR_FATHER = "NUCLEAR_FATHER"
    NUCLEAR_MOTHER = "NUCLEAR_MOTHER"
    MITO_DONOR = "MITO_DONOR"
    GESTATIONAL_CARRIER = "GESTATIONAL_CARRIER"
    SOCIAL_PARENT = "SOCIAL_PARENT"
    ASSUMED_PARENT = "ASSUMED_PARENT"


class ClaimRecord(BaseModel):
    model_config = ConfigDict(frozen=True)
    id: str
    text: str
    kind: str  # observed | inferred | unknown
    evidence_ids: tuple[str, ...] = ()
    confidence_value: float = Field(ge=0.0, le=1.0)
    confidence_basis: str = ""


class AnswerBundle(BaseModel):
    """AnswerBundle schema per Part 4.3."""

    model_config = ConfigDict(frozen=True)

    run_id: str
    status: str
    intent: str
    role: str
    plan_hash: str
    ledger_version: int
    headline: str
    narrative: list[dict[str, JsonValue]] = Field(default_factory=list)
    claims: list[dict[str, JsonValue]] = Field(default_factory=list)
    verified: list[dict[str, JsonValue]] = Field(default_factory=list)
    inferred: list[dict[str, JsonValue]] = Field(default_factory=list)
    unknown: list[dict[str, JsonValue]] = Field(default_factory=list)
    hypotheses: list[dict[str, JsonValue]] = Field(default_factory=list)
    recommended_tests: list[dict[str, JsonValue]] = Field(default_factory=list)
    visuals: list[dict[str, JsonValue]] = Field(default_factory=list, max_length=3)
    insights: list[str] = Field(default_factory=list)
    caveats: list[str] = Field(default_factory=list)
    citations: list[dict[str, JsonValue]] = Field(default_factory=list)
    disclaimer: str = "Decision support for qualified professionals; not a diagnostic device."
    exports: tuple[str, ...] = ("fhir", "json", "csv")
