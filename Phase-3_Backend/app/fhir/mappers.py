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


def _neutralize_csv(value: Any) -> str:
    text = str(value) if value is not None else ""
    if text and text.lstrip().startswith(_FORMULA_PREFIXES) and not _SIGNED_NUMBER_RE.match(text.strip()):
        return f"'{text}"
    return text


def export_answer_json(answer_bundle: dict[str, Any]) -> bytes:
    """Serialize role-filtered AnswerBundle embedding disclaimer and ledger version."""
    payload: dict[str, Any] = {
        **answer_bundle,
        "ledger_version": int(answer_bundle.get("ledger_version", 0)),
        "disclaimer": str(answer_bundle.get("disclaimer") or DECISION_SUPPORT_DISCLAIMER),
    }
    return json.dumps(payload, indent=2, sort_keys=True).encode("utf-8")


def export_answer_csv(answer_bundle: dict[str, Any]) -> bytes:
    """Export tabular items and visuals cleanly with spreadsheet formula injection guards."""
    buf = io.StringIO()
    writer = csv.writer(buf)
    ledger_ver = int(answer_bundle.get("ledger_version", 0))
    disclaimer = str(answer_bundle.get("disclaimer") or DECISION_SUPPORT_DISCLAIMER)

    writer.writerow(["section", "id", "label", "epistemic_state", "value", "provenance"])
    for item_group, status_default in (
        ("verified", "VERIFIED_PRESENT"),
        ("inferred", "INFERRED"),
        ("unknown", "STRICT_UNKNOWN"),
    ):
        for idx, item in enumerate(answer_bundle.get(item_group, [])):
            if isinstance(item, dict):
                writer.writerow(
                    [
                        item_group,
                        _neutralize_csv(item.get("id", f"{item_group}_{idx}")),
                        _neutralize_csv(item.get("label") or item.get("summary") or item_group),
                        _neutralize_csv(item.get("epistemic_state", status_default)),
                        _neutralize_csv(item.get("value") or item.get("detail") or ""),
                        _neutralize_csv(",".join(str(x) for x in item.get("evidence_ids", []))),
                    ]
                )
            else:
                writer.writerow([item_group, f"{item_group}_{idx}", _neutralize_csv(item), status_default, "", ""])

    for hyp in answer_bundle.get("hypotheses", []):
        if isinstance(hyp, dict):
            writer.writerow(
                [
                    "hypothesis",
                    _neutralize_csv(hyp.get("id", "")),
                    _neutralize_csv(hyp.get("name") or hyp.get("id", "")),
                    _neutralize_csv(hyp.get("status", "")),
                    _neutralize_csv(hyp.get("posterior", "")),
                    "F050",
                ]
            )

    writer.writerow(["metadata", "ledger_version", "Ledger Version", "INFO", str(ledger_ver), ""])
    writer.writerow(["metadata", "disclaimer", "Intended Use Disclaimer", "INFO", _neutralize_csv(disclaimer), ""])
    return buf.getvalue().encode("utf-8")


