"""Role filter (F099), de-identification (F006), citations (F102), template/LLM narration (F100/F101),
and uncertainty/numeric/readability enforcement (F103) implementing Part 13.
"""

from __future__ import annotations

import re
from typing import Any, Protocol

from pydantic import BaseModel, ConfigDict, Field

from app.core.logging import get_logger
from app.viz.pooling import pool_and_suppress

_logger = get_logger("narration")

BANNED_NARRATIVE_PHRASES: tuple[str, ...] = (
    "definitely",
    "proves",
    "diagnosed with",
    "you should take",
    "100% certain",
    "prescribe",
)

HEDGING_MARKERS: tuple[str, ...] = (
    "consistent with",
    "compatible with",
    "estimated",
    "likely",
    "may",
    "suggests",
    "could",
    "inferred",
)

UNKNOWN_MARKERS: tuple[str, ...] = (
    "unknown",
    "not tested",
    "untested",
    "insufficient",
)

_NUMBER_RE = re.compile(r"(?<![A-Za-z_:])\b\d+(?:\.\d+)?(?:/\d+)?%?")
_DATE_OR_HGVS_RE = re.compile(r"(?:\b\d{4}-\d{2}-\d{2}\b|\b(?:c|g|p)\.[A-Za-z0-9_>+*-]+\b)")


class NarratorClientLookup(Protocol):
    """Structural protocol for optional external narrator LLM without violating layer contracts."""

    async def narrate(self, payload: Any) -> Any: ...


class DeidentifiedSlotItem(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    claim_id: str
    slot: str
    status: str
    summary: str
    values: list[float] = Field(default_factory=list)


class DeidentifiedNarratorPayload(BaseModel):
    """Zero-PHI slot payload passed to optional F100 narrator (Part 13.2)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    intent: str
    role: str
    ledger_version: int
    headline: str
    slot_claims: list[DeidentifiedSlotItem] = Field(default_factory=list)
    hypotheses: list[dict[str, Any]] = Field(default_factory=list)
    allowed_numbers: list[float] = Field(default_factory=list)
    allowed_entities: list[str] = Field(default_factory=list)
    has_inferred: bool = False
    has_unknown: bool = False
    unknown_resolutions: list[str] = Field(default_factory=list)


def flesch_kincaid_grade(text: str) -> float:
    """Compute Flesch-Kincaid Grade Level for readability enforcement."""
    sentences = [s for s in re.split(r"[.!?]+", text) if s.strip()]
    words = re.findall(r"[A-Za-z]+", text)
    if not sentences or not words:
        return 0.0
    syllables = 0
    for w in words:
        groups = re.findall(r"[aeiouy]+", w.lower())
        syl = max(1, len(groups) - (1 if len(w) > 3 and w.lower().endswith("e") and len(groups) > 1 else 0))
        syllables += syl
    return round(0.39 * (len(words) / len(sentences)) + 11.8 * (syllables / len(words)) - 15.59, 2)


def apply_role_policy_filter(core_answer: dict[str, Any], role: str) -> dict[str, Any]:
    """F099: Enforce role-specific visibility & reshaping BEFORE citations or narration."""
    out = dict(core_answer)
    out["role"] = role

    if role == "CLINICIAN":
        return out

    if role == "RESEARCHER":
        # Never expose per-person rows, per-person visuals, or individual labels
        out["verified"] = []
        raw_counts = dict(out.get("aggregate_counts") or {})
        if raw_counts:
            pooled = pool_and_suppress(raw_counts)
            out["aggregates"] = pooled.model_dump()
        out["visuals"] = [
            v
            for v in out.get("visuals", [])
            if isinstance(v, dict)
            and v.get("kind") != "pedigree"
            and v.get("id") not in {"segregation-heatmap", "kinship-heatmap", "timeline-events"}
        ]
        # Scrub individual ids from claims
        clean_claims = []
        for c in out.get("claims", []):
            c_copy = dict(c)
            c_copy.pop("individual_id", None)
            c_copy["statement"] = re.sub(r"\b[I|V|X]+-\d+\b", "COHORT_MEMBER", str(c_copy.get("statement", "")))
            clean_claims.append(c_copy)
        out["claims"] = clean_claims
        return out

    if role == "STUDENT":
        # Preserve teaching structure, redact identifying metadata like lab names / dates
        clean_ev_claims = []
        for c in out.get("claims", []):
            cc = dict(c)
            cc.pop("lab_id", None)
            cc.pop("birth_year", None)
            clean_ev_claims.append(cc)
        out["claims"] = clean_ev_claims
        return out

    # PATIENT_MEDIATED: plain language, drop complex odds/VAF tables & non-simplified visuals
    out.pop("raw_log_odds", None)
    clean_hyps = [
        {"id": h.get("id"), "status": h.get("status")} for h in out.get("hypotheses", []) if isinstance(h, dict)
    ]
    out["hypotheses"] = clean_hyps
    out["visuals"] = [
        v for v in out.get("visuals", []) if isinstance(v, dict) and "PATIENT_MEDIATED" in v.get("role_visibility", [])
    ]
    return out


