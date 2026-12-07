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


def neutralize_csv_cell(value: str) -> str:
    """Neutralize spreadsheet formula prefixes on CSV export."""
    if value and value.lstrip().startswith(_FORMULA_PREFIXES) and not _SIGNED_NUMBER_RE.match(value.strip()):
        return f"'{value}"
    return value


def _check_raw_bytes(raw_bytes: bytes) -> tuple[str, str]:
    if not raw_bytes:
        raise ParseValidationError([IngestionIssue(code="E_ING_EMPTY", path="$", message="Empty upload payload")])
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise ParseValidationError(
            [IngestionIssue(code="E_ING_SIZE_LIMIT", path="$", message="Payload exceeds 5 MB maximum size")]
        )
    if b"\x00" in raw_bytes:
        raise ParseValidationError([IngestionIssue(code="E_ING_NULL_BYTE", path="$", message="Null bytes prohibited")])
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ParseValidationError(
            [IngestionIssue(code="E_ING_UTF8", path="$", message="Payload must be valid UTF-8")]
        ) from exc
    if text.lstrip().startswith("<"):
        raise ParseValidationError(
            [IngestionIssue(code="E_ING_XML_PROHIBITED", path="$", message="XML payloads are prohibited")]
        )
    sha = hashlib.sha256(raw_bytes).hexdigest()
    return text, sha


def _measure_json_depth(obj: Any) -> int:
    stack: list[tuple[Any, int]] = [(obj, 1)]
    max_depth = 1
    while stack:
        cur, depth = stack.pop()
        if depth > max_depth:
            max_depth = depth
        if max_depth > MAX_JSON_DEPTH:
            return max_depth
        if isinstance(cur, dict):
            for v in cur.values():
                if isinstance(v, (dict, list)):
                    stack.append((v, depth + 1))
        elif isinstance(cur, list):
            for v in cur:
                if isinstance(v, (dict, list)):
                    stack.append((v, depth + 1))
    return max_depth


def _parse_json_safe(text: str) -> Any:
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ParseValidationError(
            [IngestionIssue(code="E_ING_JSON_SYNTAX", path="$", message=f"Invalid JSON at line {exc.lineno}")]
        ) from exc
    if _measure_json_depth(parsed) > MAX_JSON_DEPTH:
        raise ParseValidationError(
            [
                IngestionIssue(
                    code="E_ING_JSON_DEPTH",
                    path="$",
                    message=f"JSON nesting depth exceeds maximum of {MAX_JSON_DEPTH}",
                )
            ]
        )
    if not isinstance(parsed, dict):
        raise ParseValidationError(
            [IngestionIssue(code="E_ING_JSON_ROOT", path="$", message="Root JSON value must be an object")]
        )
    return parsed


def _pydantic_issues(exc: ValidationError) -> list[IngestionIssue]:
    out: list[IngestionIssue] = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err.get("loc", ()))
        msg = str(err.get("msg", "validation error")).split(" [", 1)[0]
        out.append(IngestionIssue(code="E_ING_SCHEMA", path=f"$.{loc}" if loc else "$", message=msg))
    return out


def parse_ingestion_payload(
    raw_bytes: bytes,
    *,
    fmt: IngestionFormat,
    csv_table_type: Literal["individuals", "variants", "phenotypes"] = "individuals",
) -> ParsedBundle:
    """Strictly parse and normalise any of the 6 supported formats into internal dicts."""
    text, sha = _check_raw_bytes(raw_bytes)

    if fmt == IngestionFormat.GENINHERIT_JSON:
        data = _parse_json_safe(text)
        try:
            model = GenInheritJsonIn.model_validate(data)
        except ValidationError as exc:
            raise ParseValidationError(_pydantic_issues(exc)) from exc
        return ParsedBundle(
            format=fmt,
            source_build=model.source_build,
            raw_sha256=sha,
            individuals=[i.model_dump() for i in model.individuals],
            genomic_edges=[e.model_dump() for e in model.genomic_edges],
            evidence_items=[e.model_dump() for e in model.evidence_items],
            variant_records=[v.model_dump() for v in model.variant_records],
            phenotype_observations=[p.model_dump() for p in model.phenotype_observations],
        )

    if fmt == IngestionFormat.PHENOPACKET:
        data = _parse_json_safe(text)
        try:
            pkt = PhenopacketIn.model_validate(data)
        except ValidationError as exc:
            raise ParseValidationError(_pydantic_issues(exc)) from exc
        sex_map = {"MALE": "MALE", "FEMALE": "FEMALE", "OTHER_SEX": "INTERSEX"}
        iid = pkt.subject.id
        karyotype = "46,XY" if sex_map.get(pkt.subject.sex) == "MALE" else "46,XX"
        phenos = [
            {
                "individual_id": iid,
                "hpo_id": feat.type.id,
                "hpo_label": feat.type.label or feat.type.id,
                "epistemic_state": "VERIFIED_ABSENT" if feat.excluded else "VERIFIED_PRESENT",
            }
            for feat in pkt.phenotypicFeatures
        ]
        vars_out: list[dict[str, Any]] = []
        evs_out: list[dict[str, Any]] = [
            {"id": f"ev_pkt_{pkt.id}", "tier": "T1", "lab_id": "PHENOPACKET", "assay_type": "PHENOPACKET"}
        ]
        for interp in pkt.interpretations:
            diag = interp.get("diagnosis") or {}
            for gi in diag.get("genomicInterpretations", []):
                vc = (gi.get("variantInterpretation") or {}).get("variationDescriptor") or {}
                gene = (vc.get("geneContext") or {}).get("symbol") or "UNKNOWN"
                exprs = vc.get("expressions") or []
                hgvs = exprs[0].get("value") if exprs and isinstance(exprs[0], dict) else vc.get("id", "unknown")
                vars_out.append(
                    {
                        "individual_id": iid,
                        "gene_symbol": str(gene),
                        "hgvs_c": str(hgvs),
                        "epistemic_state": "VERIFIED_PRESENT",
                        "zygosity": "HET",
                        "evidence_id": f"ev_pkt_{pkt.id}",
                        "assay_type": "PHENOPACKET",
                        "build": "GRCh38",
                    }
                )
        return ParsedBundle(
            format=fmt,
            source_build="GRCh38",
            raw_sha256=sha,
            individuals=[
                {
                    "id": iid,
                    "sex": sex_map.get(pkt.subject.sex, "UNKNOWN"),
                    "karyotype": karyotype,
                    "affected_status": "AFFECTED" if phenos else "UNKNOWN",
                    "is_proband": True,
                }
            ],
            genomic_edges=[],
            evidence_items=evs_out,
            variant_records=vars_out,
            phenotype_observations=phenos,
        )

    if fmt == IngestionFormat.FHIR_R4:
        data = _parse_json_safe(text)
        try:
            bundle = FhirBundleIn.model_validate(data)
        except ValidationError as exc:
            raise ParseValidationError(_pydantic_issues(exc)) from exc
        inds: list[dict[str, Any]] = []
        phenos_f: list[dict[str, Any]] = []
        for entry in bundle.entry:
            res = entry.resource
            sex_code = res.sex.coding[0].code.upper() if res.sex and res.sex.coding else "UNKNOWN"
            norm_sex = "MALE" if sex_code == "M" else ("FEMALE" if sex_code == "F" else "UNKNOWN")
            kary = "46,XY" if norm_sex == "MALE" else "46,XX"
            conds = res.condition
            inds.append(
                {
                    "id": res.id,
                    "sex": norm_sex,
                    "karyotype": kary,
                    "affected_status": "AFFECTED" if conds else "UNAFFECTED",
                    "deceased": bool(res.deceasedBoolean),
                }
            )
            for c in conds:
                coding = (c.get("code") or {}).get("coding") or []
                hpo = coding[0].get("code", "HP:0000001") if coding else "HP:0000001"
                phenos_f.append(
                    {
                        "individual_id": res.id,
                        "hpo_id": str(hpo),
                        "hpo_label": str(coding[0].get("display", hpo)) if coding else str(hpo),
                        "epistemic_state": "VERIFIED_PRESENT",
                    }
                )
        return ParsedBundle(
            format=fmt,
            source_build="GRCh38",
            raw_sha256=sha,
            individuals=inds,
            genomic_edges=[],
            evidence_items=[],
            variant_records=[],
            phenotype_observations=phenos_f,
        )

    if fmt == IngestionFormat.PED:
        return _parse_ped(text, sha)

    if fmt == IngestionFormat.CSV:
        return _parse_csv(text, sha, table_type=csv_table_type)

    return _parse_vcf(text, sha)


def _parse_ped(text: str, sha: str) -> ParsedBundle:
    inds: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    issues: list[IngestionIssue] = []
    sex_map = {"1": "MALE", "2": "FEMALE", "0": "UNKNOWN"}
    aff_map = {"1": "UNAFFECTED", "2": "AFFECTED", "0": "UNKNOWN", "-9": "UNKNOWN"}

    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        cols = stripped.split()
        if len(cols) != 6:
            issues.append(
                IngestionIssue(code="E_ING_PED_COLS", path=f"line:{lineno}", message="PED row must have 6 columns")
            )
            continue
        _, iid, pat_id, mat_id, sex_code, aff_code = cols
        if sex_code not in sex_map or aff_code not in aff_map:
            issues.append(
                IngestionIssue(
                    code="E_ING_PED_CODE", path=f"line:{lineno}", message="Invalid PED sex or phenotype code"
                )
            )
            continue
        sex = sex_map[sex_code]
        kary = "46,XY" if sex == "MALE" else "46,XX"
        inds.append({"id": iid, "sex": sex, "karyotype": kary, "affected_status": aff_map[aff_code]})
        if pat_id != "0":
            edges.append({"parent_id": pat_id, "child_id": iid, "edge_type": "NUCLEAR_FATHER"})
        if mat_id != "0":
            edges.append({"parent_id": mat_id, "child_id": iid, "edge_type": "NUCLEAR_MOTHER"})

    if issues:
        raise ParseValidationError(issues)
    return ParsedBundle(
        format=IngestionFormat.PED,
        source_build="GRCh38",
        raw_sha256=sha,
        individuals=inds,
        genomic_edges=edges,
        evidence_items=[],
        variant_records=[],
        phenotype_observations=[],
    )


def _parse_csv(text: str, sha: str, *, table_type: str) -> ParsedBundle:
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames or any(not str(f).strip() for f in reader.fieldnames):
        raise ParseValidationError(
            [IngestionIssue(code="E_ING_CSV_HEADER", path="line:1", message="Missing CSV header")]
        )

    issues: list[IngestionIssue] = []
    rows: list[dict[str, str]] = []
    for lineno, row in enumerate(reader, start=2):
        if None in row:
            issues.append(IngestionIssue(code="E_ING_CSV_WIDTH", path=f"line:{lineno}", message="Extra CSV columns"))
            continue
        clean_row: dict[str, str] = {}
        for k, v in row.items():
            if k is None:
                continue
            val = (v or "").strip()
            if val and val.lstrip().startswith(_FORMULA_PREFIXES) and not _SIGNED_NUMBER_RE.match(val):
                issues.append(
                    IngestionIssue(
                        code="E_ING_CSV_INJECTION",
                        path=f"line:{lineno}.{k}",
                        message="CSV formula injection prefix rejected",
                    )
                )
            clean_row[k.strip()] = val
        rows.append(clean_row)

    if issues:
        raise ParseValidationError(issues)

    inds: list[dict[str, Any]] = []
    variants: list[dict[str, Any]] = []
    phenos: list[dict[str, Any]] = []
    for r in rows:
        if table_type == "variants" or "gene_symbol" in r:
            variants.append(r)
        elif table_type == "phenotypes" or "hpo_id" in r:
            phenos.append(r)
        else:
            if r.get("sex", "").upper() == "MALE" and "karyotype" not in r:
                r["karyotype"] = "46,XY"
            inds.append(r)

    return ParsedBundle(
        format=IngestionFormat.CSV,
        source_build="GRCh38",
        raw_sha256=sha,
        individuals=inds,
        genomic_edges=[],
        evidence_items=[],
        variant_records=variants,
        phenotype_observations=phenos,
    )


def _parse_vcf(text: str, sha: str) -> ParsedBundle:
    has_fileformat = False
    has_header = False
    sample_names: list[str] = []
    build = "GRCh38"
    variants: list[dict[str, Any]] = []
    record_count = 0
    issues: list[IngestionIssue] = []

    for lineno, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("##"):
            if stripped.startswith("##fileformat=VCFv4."):
                has_fileformat = True
            if "GRCh37" in stripped or "hg19" in stripped:
                build = "GRCh37"
            continue
        if stripped.startswith("#CHROM"):
            cols = stripped.split("\t")
            if len(cols) < 10:
                issues.append(
                    IngestionIssue(
                        code="E_ING_VCF_HEADER",
                        path=f"line:{lineno}",
                        message="VCF must include FORMAT and sample column",
                    )
                )
                break
            has_header = True
            sample_names = cols[9:]
            continue

        if not has_header:
            issues.append(
                IngestionIssue(
                    code="E_ING_VCF_NO_HEADER",
                    path=f"line:{lineno}",
                    message="VCF variant row appeared before #CHROM header",
                )
            )
            break

        record_count += 1
        if record_count > MAX_VCF_RECORDS:
            raise ParseValidationError(
                [
                    IngestionIssue(
                        code="E_ING_VCF_LIMIT",
                        path=f"line:{lineno}",
                        message=f"VCF exceeds {MAX_VCF_RECORDS} record cap",
                    )
                ]
            )
        cols = stripped.split("\t")
        if len(cols) != 9 + len(sample_names):
            issues.append(IngestionIssue(code="E_ING_VCF_COLS", path=f"line:{lineno}", message="VCF column mismatch"))
            continue

        chrom, pos, _vid, ref, alt, _qual, _flt, info, fmt_str = cols[:9]
        gene = "UNKNOWN"
        for item in info.split(";"):
            if item.startswith("GENE="):
                gene = item.split("=", 1)[1]
                break

        fmt_keys = fmt_str.split(":")
        gt_idx = fmt_keys.index("GT") if "GT" in fmt_keys else 0
        for s_name, s_val in zip(sample_names, cols[9:], strict=True):
            s_parts = s_val.split(":")
            gt = s_parts[gt_idx] if gt_idx < len(s_parts) else "./."
            if gt in ("0/1", "1/0", "0|1", "1|0"):
                epi, zyg = "VERIFIED_PRESENT", "HET"
            elif gt in ("1/1", "1|1"):
                epi, zyg = "VERIFIED_PRESENT", "HOM"
            elif gt in ("0/0", "0|0"):
                epi, zyg = "VERIFIED_ABSENT", "WT"
            else:
                epi, zyg = "STRICT_UNKNOWN", "UNKNOWN"
            variants.append(
                {
                    "individual_id": s_name,
                    "gene_symbol": gene,
                    "locus_id": f"{chrom}:{pos}:{ref}>{alt}",
                    "chromosome": chrom.removeprefix("chr"),
                    "build": build,
                    "hgvs_g": f"g.{pos}{ref}>{alt}",
                    "zygosity": zyg,
                    "epistemic_state": epi,
                    "unknown_subtype": "NO_CALL" if epi == "STRICT_UNKNOWN" else None,
                    "evidence_id": "ev_vcf_upload",
                    "assay_type": "VCF_IMPORT",
                }
            )

    if not has_fileformat or not has_header:
        issues.append(IngestionIssue(code="E_ING_VCF_META", path="line:1", message="Missing VCFv4 header lines"))
    if issues:
        raise ParseValidationError(issues)

    inds = [{"id": s, "sex": "UNKNOWN", "karyotype": "46,XX", "affected_status": "UNKNOWN"} for s in sample_names]
    evs = [{"id": "ev_vcf_upload", "tier": "T1", "lab_id": "VCF_UPLOAD", "assay_type": "VCF_IMPORT"}]
    return ParsedBundle(
        format=IngestionFormat.VCF,
        source_build=build,
        raw_sha256=sha,
        individuals=inds,
        genomic_edges=[],
        evidence_items=evs,
        variant_records=variants,
        phenotype_observations=[],
    )
