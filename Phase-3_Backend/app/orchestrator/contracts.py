"""Wire contracts shared by planner, executor, API and storage."""

from __future__ import annotations

from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, JsonValue


class Role(StrEnum):
    CLINICIAN = "CLINICIAN"
    RESEARCHER = "RESEARCHER"
    STUDENT = "STUDENT"
    PATIENT_MEDIATED = "PATIENT_MEDIATED"


class Op(StrEnum):
    READ = "READ"
    COMPUTE = "COMPUTE"
    INFER = "INFER"
    VERIFY = "VERIFY"
    SEARCH = "SEARCH"
    RENDER = "RENDER"
    COMPOSE = "COMPOSE"


class EventType(StrEnum):
    RUN_STARTED = "run.started"
    PHASE_STARTED = "phase.started"
    ENTITIES_RESOLVED = "entities.resolved"
    CLARIFICATION_REQUESTED = "clarification.requested"
    PLAN_CREATED = "plan.created"
    STEP_STARTED = "step.started"
    STEP_COMPLETED = "step.completed"
    STEP_FAILED = "step.failed"
    STEP_SKIPPED = "step.skipped"
    VISUAL_READY = "visual.ready"
    NARRATIVE_DELTA = "narrative.delta"
    ANSWER_READY = "answer.ready"
    RUN_COMPLETED = "run.completed"
    RUN_FAILED = "run.failed"
    RUN_CANCELLED = "run.cancelled"
    HEARTBEAT = "heartbeat"


class PlanNode(BaseModel):
    model_config = ConfigDict(frozen=True)
    node_id: str
    function_id: str
    params: dict[str, JsonValue] = Field(default_factory=dict)
    deps: tuple[str, ...] = ()
    prerequisite: bool = False
    reason: str = ""


class Plan(BaseModel):
    model_config = ConfigDict(frozen=True)
    nodes: tuple[PlanNode, ...]
    groups: tuple[tuple[str, ...], ...]
    plan_hash: str


class RunEvent(BaseModel):
    model_config = ConfigDict(frozen=True)
    run_id: str
    seq: int
    type: EventType
    data: dict[str, JsonValue]


class PlanError(Exception):
    """The requested selection cannot be turned into a valid plan."""


class PolicyError(PlanError):
    """A role is not permitted to invoke a function."""


class ContractError(Exception):
    """A function returned keys that differ from its declared `provides`."""


class FunctionError(Exception):
    """Raised by a function to fail with a stable error code (see the error taxonomy)."""

    def __init__(self, code: str, message: str = "") -> None:
        super().__init__(message or code)
        self.code = code
