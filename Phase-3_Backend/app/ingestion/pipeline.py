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


