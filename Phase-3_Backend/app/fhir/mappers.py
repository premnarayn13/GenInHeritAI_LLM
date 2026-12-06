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


def build_fhir_bundle(
    answer_bundle: dict[str, Any],
    *,
    ledger_snapshot: dict[str, Any] | None = None,
    timestamp_iso: str = "2026-01-01T00:00:00Z",
    role: str = "CLINICIAN",
) -> FhirBundle:
    """Build strict validated FHIR R4 Bundle respecting role visibility (no per-person PHI for RESEARCHER)."""
    run_id = str(answer_bundle.get("run_id", "run-export"))
    ledger_ver = int(answer_bundle.get("ledger_version", 0))
    disclaimer = str(answer_bundle.get("disclaimer") or DECISION_SUPPORT_DISCLAIMER)
    entries: list[FhirBundleEntry] = []
    obs_refs: list[FhirReference] = []

    snap = ledger_snapshot or {}
    allow_individual_phi = role not in {"RESEARCHER"}

    if allow_individual_phi:
        phenos_by_ind: dict[str, list[dict[str, Any]]] = {}
        for ph in snap.get("phenotype_observations", []):
            phenos_by_ind.setdefault(str(ph.get("individual_id", "")), []).append(ph)

        for ind in snap.get("individuals", []):
            iid = str(ind.get("id", ""))
            if not iid:
                continue
            rel_code = "ONESELF" if ind.get("is_proband") else "FAMMEMB"
            sex_str = str(ind.get("sex", "UNKNOWN")).lower()
            fmh = FhirFamilyMemberHistoryResource(
                id=f"fmh-{iid}",
                patient=FhirReference(reference="Patient/proband"),
                relationship=FhirCodeableConcept(
                    coding=[
                        FhirCoding(
                            system="http://terminology.hl7.org/CodeSystem/v3-RoleCode", code=rel_code, display=rel_code
                        )
                    ]
                ),
                sex=FhirCodeableConcept(
                    coding=[
                        FhirCoding(system="http://hl7.org/fhir/administrative-gender", code=sex_str, display=sex_str)
                    ]
                ),
                condition=[
                    FhirConditionComponent(
                        code=FhirCodeableConcept(
                            coding=[
                                FhirCoding(
                                    system="http://human-phenotype-ontology.org",
                                    code=str(p.get("hpo_id", "HP:0000001")),
                                    display=str(p.get("hpo_label") or p.get("hpo_id", "Phenotype")),
                                )
                            ]
                        )
                    )
                    for p in phenos_by_ind.get(iid, [])
                ],
            )
            entries.append(FhirBundleEntry(fullUrl=f"urn:uuid:fmh-{iid}", resource=fmh))

        for idx, vr in enumerate(snap.get("variant_records", [])):
            gene = str(vr.get("gene_symbol", "UNKNOWN"))
            hgvs = str(vr.get("hgvs_c") or vr.get("hgvs_g") or "unspecified")
            state = str(vr.get("epistemic_state", "STRICT_UNKNOWN"))
            oid = f"obs-{idx + 1}"
            obs = FhirObservationResource(
                id=oid,
                code=FhirCodeableConcept(
                    coding=[FhirCoding(system="http://loinc.org", code="69548-6", display="Genetic variant assessment")]
                ),
                subject=FhirReference(reference=f"FamilyMemberHistory/fmh-{vr.get('individual_id', 'unknown')}"),
                valueString=f"{gene}:{hgvs} ({vr.get('zygosity', 'UNKNOWN')})",
                extension=[FhirExtension(url=EPISTEMIC_EXTENSION_URL, valueCode=state)],
            )
            entries.append(FhirBundleEntry(fullUrl=f"urn:uuid:{oid}", resource=obs))
            obs_refs.append(FhirReference(reference=f"Observation/{oid}"))

    report = FhirDiagnosticReportResource(
        id=f"dr-{run_id}",
        status="preliminary",
        code=FhirCodeableConcept(
            coding=[FhirCoding(system="http://loinc.org", code="51969-4", display="Genetic analysis report")]
        ),
        result=obs_refs,
        conclusion=(
            f"{answer_bundle.get('headline', 'Genetic inheritance decision support summary')} "
            f"[ledger_version={ledger_ver}] {disclaimer}"
        ),
        conclusionCode=[
            FhirCodeableConcept(
                coding=[
                    FhirCoding(
                        system="http://geninherit.org/fhir/CodeSystem/decision-support",
                        code="decision support",
                        display="Decision support output only",
                    )
                ],
                text="decision support",
            )
        ],
    )
    entries.append(FhirBundleEntry(fullUrl=f"urn:uuid:dr-{run_id}", resource=report))

    return FhirBundle(
        id=f"bundle-{run_id}",
        timestamp=timestamp_iso,
        meta=FhirMeta(
            tag=[
                FhirCoding(
                    system="http://geninherit.org/fhir/ledger-version",
                    code=str(ledger_ver),
                    display=f"Ledger Version {ledger_ver}",
                )
            ]
        ),
        entry=entries,
    )


def export_answer_fhir_json(
    answer_bundle: dict[str, Any],
    *,
    ledger_snapshot: dict[str, Any] | None = None,
    timestamp_iso: str = "2026-01-01T00:00:00Z",
    role: str = "CLINICIAN",
) -> bytes:
    """Serialize validated FHIR R4 Bundle to UTF-8 JSON bytes."""
    bundle = build_fhir_bundle(
        answer_bundle,
        ledger_snapshot=ledger_snapshot,
        timestamp_iso=timestamp_iso,
        role=role,
    )
    return bundle.model_dump_json(indent=2).encode("utf-8")


def export_format_bytes(
    answer_bundle: dict[str, Any],
    *,
    fmt: Literal["json", "csv", "fhir"],
    ledger_snapshot: dict[str, Any] | None = None,
    timestamp_iso: str = "2026-01-01T00:00:00Z",
    role: str = "CLINICIAN",
) -> tuple[bytes, str]:
    """Dispatch export format returning `(bytes, media_type)`."""
    if fmt == "json":
        return export_answer_json(answer_bundle), "application/json"
    if fmt == "csv":
        return export_answer_csv(answer_bundle), "text/csv; charset=utf-8"
    return (
        export_answer_fhir_json(
            answer_bundle,
            ledger_snapshot=ledger_snapshot,
            timestamp_iso=timestamp_iso,
            role=role,
        ),
        "application/fhir+json",
    )
