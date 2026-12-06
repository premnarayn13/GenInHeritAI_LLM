"""Strict UTF-8 ingestion parsers for all 6 Part 12 formats (no XML, depth <=20, <=5 MB)."""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
from enum import StrEnum
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_JSON_DEPTH = 20
MAX_VCF_RECORDS = 5000

_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")
_SIGNED_NUMBER_RE = re.compile(r"^[+-]?\d+(?:\.\d+)?$")


class IngestionFormat(StrEnum):
    GENINHERIT_JSON = "GENINHERIT_JSON"
    PHENOPACKET = "PHENOPACKET"
    PED = "PED"
    CSV = "CSV"
    VCF = "VCF"
    FHIR_R4 = "FHIR_R4"


class IngestionIssue(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    code: str
    severity: Literal["error", "warning", "info"] = "error"
    path: str
    message: str


class StrictIndividualIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1, max_length=64)
    pedigree_id: str | None = None
    sex: Literal["MALE", "FEMALE", "INTERSEX", "UNKNOWN"] = "UNKNOWN"
    karyotype: str = "46,XX"
    sry_positive: bool = False
    affected_status: Literal["AFFECTED", "UNAFFECTED", "UNKNOWN"] = "UNKNOWN"
    birth_year: int | None = None
    death_year: int | None = None
    deceased: bool = False
    is_proband: bool = False
    is_ghost: bool = False
    twin_group_id: str | None = None
    twin_zygosity: Literal["MZ", "DZ", "UNKNOWN"] | None = None


class StrictEdgeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    parent_id: str = Field(min_length=1)
    child_id: str = Field(min_length=1)
    edge_type: Literal[
        "NUCLEAR_MOTHER",
        "NUCLEAR_FATHER",
        "GESTATIONAL_CARRIER",
        "SOCIAL_PARENT",
    ]


class StrictEvidenceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(min_length=1)
    tier: Literal["T1", "T2", "T3"] = "T1"
    lab_id: str | None = None
    assay_type: str | None = None
    report_date: str | None = None
    assay_scope: dict[str, Any] = Field(default_factory=dict)


class StrictVariantIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    individual_id: str = Field(min_length=1)
    gene_symbol: str = Field(min_length=1)
    locus_id: str | None = None
    chromosome: str = "1"
    build: str = "GRCh38"
    hgvs_c: str | None = None
    hgvs_g: str | None = None
    zygosity: Literal["HET", "HOM", "HEMI", "WT", "UNKNOWN"] = "UNKNOWN"
    epistemic_state: Literal[
        "VERIFIED_PRESENT",
        "VERIFIED_ABSENT",
        "STRICT_UNKNOWN",
        "CONFLICTING",
    ] = "STRICT_UNKNOWN"
    unknown_subtype: str | None = None
    evidence_id: str | None = None
    assay_type: str | None = None


class StrictPhenotypeIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    individual_id: str = Field(min_length=1)
    hpo_id: str = Field(min_length=1)
    hpo_label: str | None = None
    epistemic_state: Literal[
        "VERIFIED_PRESENT",
        "VERIFIED_ABSENT",
        "STRICT_UNKNOWN",
        "CONFLICTING",
    ] = "VERIFIED_PRESENT"
    onset_age: float | None = None
    evidence_id: str | None = None


class GenInheritJsonIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    schema_version: Literal["1.0"] = "1.0"
    family_id: str = Field(min_length=1)
    source_build: str = "GRCh38"
    individuals: list[StrictIndividualIn] = Field(default_factory=list)
    genomic_edges: list[StrictEdgeIn] = Field(default_factory=list)
    evidence_items: list[StrictEvidenceIn] = Field(default_factory=list)
    variant_records: list[StrictVariantIn] = Field(default_factory=list)
    phenotype_observations: list[StrictPhenotypeIn] = Field(default_factory=list)


class PhenopacketOntologyTerm(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str = Field(min_length=1)
    label: str | None = None


class PhenopacketFeature(BaseModel):
    model_config = ConfigDict(extra="allow")

    type: PhenopacketOntologyTerm
    excluded: bool = False


class PhenopacketSubject(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str = Field(min_length=1)
    sex: Literal["MALE", "FEMALE", "OTHER_SEX", "UNKNOWN_SEX"] = "UNKNOWN_SEX"


class PhenopacketIn(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str = Field(min_length=1)
    subject: PhenopacketSubject
    phenotypicFeatures: list[PhenopacketFeature] = Field(default_factory=list)
    interpretations: list[dict[str, Any]] = Field(default_factory=list)


class FhirCoding(BaseModel):
    model_config = ConfigDict(extra="allow")

    code: str = Field(min_length=1)
    display: str | None = None


class FhirCodeableConcept(BaseModel):
    model_config = ConfigDict(extra="allow")

    coding: list[FhirCoding] = Field(default_factory=list)
    text: str | None = None


class FhirFamilyMemberHistory(BaseModel):
    model_config = ConfigDict(extra="allow")

    resourceType: Literal["FamilyMemberHistory"]
    id: str = Field(min_length=1)
    relationship: FhirCodeableConcept
    sex: FhirCodeableConcept | None = None
    deceasedBoolean: bool | None = None
    condition: list[dict[str, Any]] = Field(default_factory=list)


class FhirEntry(BaseModel):
    model_config = ConfigDict(extra="allow")

    resource: FhirFamilyMemberHistory


class FhirBundleIn(BaseModel):
    model_config = ConfigDict(extra="allow")

    resourceType: Literal["Bundle"]
    entry: list[FhirEntry] = Field(default_factory=list)


class ParsedBundle(BaseModel):
    model_config = ConfigDict(extra="forbid")

    format: IngestionFormat
    source_build: str = "GRCh38"
    raw_sha256: str
    individuals: list[dict[str, Any]]
    genomic_edges: list[dict[str, Any]]
    evidence_items: list[dict[str, Any]]
    variant_records: list[dict[str, Any]]
    phenotype_observations: list[dict[str, Any]]


class ParseValidationError(ValueError):
    """Typed parser failure carrying non-PHI structured issues."""

    def __init__(self, issues: list[IngestionIssue]) -> None:
        self.issues = issues
        super().__init__(f"Ingestion parse failed with {len(issues)} issue(s)")


