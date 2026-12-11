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


