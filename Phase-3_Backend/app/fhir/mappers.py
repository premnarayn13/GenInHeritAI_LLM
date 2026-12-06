"""Minimal strict Pydantic FHIR R4 bundle models and JSON/CSV/FHIR exporters (Part 13.4)."""

from __future__ import annotations

import csv
import io
import json
import re
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
_SIGNED_NUMBER_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")
EPISTEMIC_EXTENSION_URL = "http://geninherit.org/fhir/StructureDefinition/epistemic-state"
DECISION_SUPPORT_DISCLAIMER = (
    "Decision support only. Not intended for standalone clinical diagnosis or treatment selection."
)


class FhirCoding(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    system: str
    code: str
    display: str


class FhirCodeableConcept(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    coding: list[FhirCoding] = Field(min_length=1)
    text: str | None = None


class FhirExtension(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    url: str
    valueCode: str


class FhirReference(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    reference: str


class FhirConditionComponent(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    code: FhirCodeableConcept


class FhirFamilyMemberHistoryResource(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    resourceType: Literal["FamilyMemberHistory"] = "FamilyMemberHistory"
    id: str = Field(min_length=1)
    status: Literal["partial", "completed", "entered-in-error", "health-unknown"] = "completed"
    patient: FhirReference
    relationship: FhirCodeableConcept
    sex: FhirCodeableConcept | None = None
    condition: list[FhirConditionComponent] = Field(default_factory=list)


class FhirObservationResource(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    resourceType: Literal["Observation"] = "Observation"
    id: str = Field(min_length=1)
    status: Literal["final", "preliminary"] = "final"
    code: FhirCodeableConcept
    subject: FhirReference
    valueString: str
    extension: list[FhirExtension] = Field(min_length=1)


class FhirDiagnosticReportResource(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    resourceType: Literal["DiagnosticReport"] = "DiagnosticReport"
    id: str = Field(min_length=1)
    status: Literal["final", "preliminary"] = "final"
    code: FhirCodeableConcept
    result: list[FhirReference] = Field(default_factory=list)
    conclusion: str
    conclusionCode: list[FhirCodeableConcept] = Field(min_length=1)


FhirResourceUnion = FhirFamilyMemberHistoryResource | FhirObservationResource | FhirDiagnosticReportResource


class FhirBundleEntry(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    fullUrl: str
    resource: FhirResourceUnion


class FhirMeta(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    tag: list[FhirCoding] = Field(default_factory=list)


class FhirBundle(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    resourceType: Literal["Bundle"] = "Bundle"
    id: str = Field(min_length=1)
    type: Literal["collection", "document"] = "collection"
    timestamp: str
    meta: FhirMeta
    entry: list[FhirBundleEntry] = Field(default_factory=list)


