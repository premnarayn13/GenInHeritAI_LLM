"""Strict Pydantic v2 request/response schemas and RFC 9457 Problem Details (Part 14)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ProblemDetails(BaseModel):
    model_config = ConfigDict(extra="forbid")

    type: str
    title: str
    status: int
    detail: str
    code: str
    request_id: str = ""


class TokenRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: str = Field(min_length=3, max_length=256)
    password: str = Field(min_length=1, max_length=256)


class RefreshRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    refresh_token: str = Field(min_length=8, max_length=512)


class TokenResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    access_token: str
    refresh_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    role: str
    user_id: str


class MeResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str
    role: str
    family_scopes: dict[str, str]
    cohort_scopes: list[str]
    feature_flags: dict[str, bool]


class RegistryEntryOut(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    op: str
    trace_title: str


class CreateConversationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    family_id: str = Field(min_length=1, max_length=64)
    title: str = Field(default="", max_length=120)


class RunOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    deep_mode: bool = False
    want_export: bool = False
    want_visual: bool = False


class CreateRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=1, max_length=2000)
    options: RunOptions = Field(default_factory=RunOptions)


class CreateRunResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    status: str
    status_url: str
    events_url: str
    replayed: bool = False


class ClarifyRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    choice: str = Field(min_length=1, max_length=120)


class ExportRunRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: Literal["json", "csv", "fhir"] = "json"


class CommitIngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expected_parent_version: int = Field(ge=0)


class JsonIngestionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: Literal["GENINHERIT_JSON", "PHENOPACKET", "PED", "CSV", "VCF", "FHIR_R4"] = "GENINHERIT_JSON"
    csv_table_type: Literal["individuals", "variants", "phenotypes"] = "individuals"
    payload: str | dict[str, Any]
