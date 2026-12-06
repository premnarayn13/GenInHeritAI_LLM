"""8-stage deterministic ingestion pipeline orchestrator (Part 12.2)."""

from __future__ import annotations

import re
from typing import Any, Literal, Protocol

from pydantic import BaseModel, ConfigDict, Field

from app.ingestion.parsers import (
    IngestionFormat,
    IngestionIssue,
    ParseValidationError,
    parse_ingestion_payload,
)
from app.ingestion.validators import (
    MvcPolicy,
    apply_epistemic_tagging,
    compute_diff,
    detect_conflicts,
    evaluate_mvc_gate,
    validate_r1_sex_karyotype,
    validate_r2_ages,
    validate_r3_acyclic,
    validate_r4_ids_and_refs,
    validate_r5_builds_and_enums,
    validate_r6_ploidy_zygosity,
    validate_r7_edge_types,
    validate_r8_provenance,
    validate_r9_twins,
)

HOMOLOGY_RISK_GENES: frozenset[str] = frozenset(
    {"PMS2", "STRC", "CYP21A2", "SMN1", "SMN2", "GBA", "HBA1", "HBA2", "SDHA"}
)


class CanonicalizerProtocol(Protocol):
    """Structural protocol for HGVS canonicalisation without cross-layer imports."""

    def normalize_hgvs(self, gene_symbol: str, hgvs: str) -> str: ...


class DefaultCanonicalizer:
    """Built-in deterministic HGVS & build normaliser."""

    _REFSEQ_PREFIX = re.compile(r"^NM_\d+\.\d+:")

    def normalize_hgvs(self, _gene_symbol: str, hgvs: str) -> str:
        clean = self._REFSEQ_PREFIX.sub("", hgvs.strip())
        if clean and not clean.startswith(("c.", "g.", "p.")):
            clean = f"c.{clean}"
        if clean.endswith("dupC"):
            clean = clean[:-1]
        return clean


class IngestionResult(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    status: Literal["needs_review", "needs_data", "rejected"]
    stage_history: list[str]
    raw_sha256: str | None = None
    issues: list[IngestionIssue] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    normalized_ledger: dict[str, Any] | None = None
    diff: dict[str, Any] = Field(default_factory=dict)


def run_ingestion_pipeline(
    raw_bytes: bytes,
    *,
    fmt: IngestionFormat,
    csv_table_type: Literal["individuals", "variants", "phenotypes"] = "individuals",
    current_ledger: dict[str, Any] | None = None,
    canonicalizer: CanonicalizerProtocol | None = None,
    mvc_policy: MvcPolicy | None = None,
) -> IngestionResult:
    """Run all 8 deterministic validation stages (Part 12.2)."""
    stages = ["uploaded"]
    canon = canonicalizer or DefaultCanonicalizer()
    policy = mvc_policy or MvcPolicy()

    # Stages 1 & 2: Parse + Schema-validate
    try:
        bundle = parse_ingestion_payload(raw_bytes, fmt=fmt, csv_table_type=csv_table_type)
    except ParseValidationError as exc:
        return IngestionResult(
            status="rejected",
            stage_history=[*stages, "parse_failed"],
            issues=exc.issues,
        )
    stages.extend(["parsed", "schema_validated"])

    # Stage 3: Normalise HGVS / GRCh38 / Lifted / Homology flags
    notes: list[str] = []
    norm_vars: list[dict[str, Any]] = []
    for vr in bundle.variant_records:
        copy = dict(vr)
        gene = str(copy.get("gene_symbol", "")).upper()
        raw_hgvs = str(copy.get("hgvs_c") or copy.get("hgvs_g") or "")
        copy["raw_hgvs"] = raw_hgvs
        norm_hgvs = canon.normalize_hgvs(gene, raw_hgvs) if raw_hgvs else ""
        copy["canonical_hgvs"] = norm_hgvs
        if norm_hgvs:
            copy["hgvs_c"] = norm_hgvs
        flags: list[str] = []
        if str(copy.get("build", bundle.source_build)) in ("GRCh37", "hg19"):
            copy["build"] = "GRCh38"
            flags.append("LIFTED")
            notes.append(f"Build lifted to GRCh38 for {gene}")
        if gene in HOMOLOGY_RISK_GENES:
            flags.append("HOMOLOGY_RISK")
        copy["flags"] = flags
        norm_vars.append(copy)
    stages.append("normalised")

    # Stage 4: Integrity rules (R1-R9)
    r_issues: list[IngestionIssue] = []
    r_issues.extend(validate_r1_sex_karyotype(bundle.individuals))
    r_issues.extend(validate_r2_ages(bundle.individuals, bundle.genomic_edges))
    r_issues.extend(validate_r3_acyclic(bundle.individuals, bundle.genomic_edges))
    existing_ids = {str(i["id"]) for i in (current_ledger or {}).get("individuals", []) if "id" in i}
    r_issues.extend(
        validate_r4_ids_and_refs(
            bundle.individuals,
            bundle.genomic_edges,
            bundle.evidence_items,
            norm_vars,
            bundle.phenotype_observations,
            existing_individual_ids=existing_ids,
        )
    )
    r_issues.extend(validate_r5_builds_and_enums(bundle))
    r_issues.extend(validate_r6_ploidy_zygosity(bundle.individuals, norm_vars))
    r_issues.extend(validate_r7_edge_types(bundle.genomic_edges))
    r_issues.extend(validate_r8_provenance(bundle.evidence_items, norm_vars))
    r_issues.extend(validate_r9_twins(bundle.individuals))
    stages.append("integrity_checked")

    if any(i.severity == "error" for i in r_issues):
        return IngestionResult(
            status="rejected",
            stage_history=[*stages, "rejected"],
            raw_sha256=bundle.raw_sha256,
            issues=r_issues,
            notes=notes,
        )

    # Stage 5: Epistemic tagging
    tagged_vars, tagged_phenos = apply_epistemic_tagging(norm_vars, bundle.phenotype_observations)
    stages.append("epistemic_tagged")

    # Stage 6: MVC gate
    mvc_issues = evaluate_mvc_gate(bundle.individuals, bundle.evidence_items, tagged_vars, policy)
    stages.append("mvc_checked")

    # Stage 7: Conflict detection (Tier-1 vs notation-only)
    resolved_vars, conflict_issues, conflict_notes = detect_conflicts(tagged_vars)
    notes.extend(conflict_notes)
    stages.append("conflicts_checked")

    next_ledger: dict[str, Any] = {
        "individuals": bundle.individuals,
        "genomic_edges": bundle.genomic_edges,
        "evidence_items": bundle.evidence_items,
        "variant_records": resolved_vars,
        "phenotype_observations": tagged_phenos,
    }

    # Stage 8: Diff vs current ledger version
    diff = compute_diff(current_ledger, next_ledger)
    stages.extend(["diffed", "needs_data" if mvc_issues else "needs_review"])

    return IngestionResult(
        status="needs_data" if mvc_issues else "needs_review",
        stage_history=stages,
        raw_sha256=bundle.raw_sha256,
        issues=[*r_issues, *mvc_issues, *conflict_issues],
        notes=notes,
        normalized_ledger=next_ledger,
        diff=diff,
    )
