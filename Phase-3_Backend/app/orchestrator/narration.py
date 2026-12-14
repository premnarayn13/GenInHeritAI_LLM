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


def attach_citations(
    filtered_answer: dict[str, Any],
    claim_evidence_map: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """F102: Link every claim and summary statement to provenance evidence/knowledge ids."""
    out = dict(filtered_answer)
    ev_map = claim_evidence_map or {}
    all_citations: list[str] = list(out.get("citations", []))
    new_claims: list[dict[str, Any]] = []
    for idx, c in enumerate(out.get("claims", [])):
        cc = dict(c)
        cid = str(cc.get("claim_id") or f"claim_{idx + 1}")
        cc["claim_id"] = cid
        ev_ids = list(dict.fromkeys([*(cc.get("evidence_ids") or []), *ev_map.get(cid, [])]))
        cc["evidence_ids"] = ev_ids
        new_claims.append(cc)
        for eid in ev_ids:
            if eid not in all_citations:
                all_citations.append(eid)
    out["claims"] = new_claims
    out["citations"] = all_citations
    return out


def deidentify_for_narrator(filtered_answer: dict[str, Any]) -> DeidentifiedNarratorPayload:
    """F006: Replace people with slots, strip dates/free-text/lab/record ids, keep numbers & statuses."""
    person_slots: dict[str, str] = {}

    def _slot_for(raw_person: str) -> str:
        if raw_person not in person_slots:
            idx = len(person_slots)
            person_slots[raw_person] = f"INDIVIDUAL_{chr(65 + (idx % 26))}"
        return person_slots[raw_person]

    def _scrub_text(txt: str) -> str:
        cleaned = _DATE_OR_HGVS_RE.sub("[REDACTED_TOKEN]", txt)
        for orig, slot in person_slots.items():
            cleaned = cleaned.replace(orig, slot)
        return re.sub(r"\b(?:I|II|III|IV|V|VI)-\d+\b", "INDIVIDUAL_SLOT", cleaned)

    # Pre-register any known individual keys
    for item in filtered_answer.get("verified", []):
        if isinstance(item, dict) and item.get("individual_id"):
            _slot_for(str(item["individual_id"]))
    for c in filtered_answer.get("claims", []):
        if isinstance(c, dict) and c.get("individual_id"):
            _slot_for(str(c["individual_id"]))

    slot_claims: list[DeidentifiedSlotItem] = []
    allowed_nums: set[float] = {float(filtered_answer.get("ledger_version", 0))}
    allowed_entities: set[str] = set()

    for c in filtered_answer.get("claims", []):
        if not isinstance(c, dict):
            continue
        raw_person = str(c.get("individual_id") or "UNSPECIFIED")
        slot = _slot_for(raw_person) if raw_person != "UNSPECIFIED" else "FAMILY_GROUP"
        if raw_person != "UNSPECIFIED":
            allowed_entities.add(slot)
        vals = [float(v) for v in c.get("values", []) if isinstance(v, (int, float))]
        allowed_nums.update(vals)
        gene = str(c.get("gene") or "")
        if gene:
            allowed_entities.add(gene)
        # Drop free text (`statement`); pass only de-identified structured slot descriptors (Part 13.2)
        status_val = str(c.get("status", "VERIFIED_PRESENT"))
        structured_summary = f"{slot} {gene or 'locus'} {status_val}"
        slot_claims.append(
            DeidentifiedSlotItem(
                claim_id=str(c.get("claim_id", "claim")),
                slot=slot,
                status=str(c.get("status", "VERIFIED_PRESENT")),
                summary=structured_summary,
                values=vals,
            )
        )

    hyps_out: list[dict[str, Any]] = []
    for h in filtered_answer.get("hypotheses", []):
        if not isinstance(h, dict):
            continue
        hid = str(h.get("id", ""))
        allowed_entities.add(hid)
        h_clean: dict[str, Any] = {"id": hid, "status": str(h.get("status", "POSSIBLE"))}
        if "posterior" in h and isinstance(h["posterior"], (int, float)):
            val = float(h["posterior"])
            h_clean["posterior"] = val
            allowed_nums.add(val)
            allowed_nums.add(round(val * 100.0, 4))
        hyps_out.append(h_clean)

    # Include numbers appearing explicitly in verified/inferred/unknown items
    for bucket in ("verified", "inferred", "unknown"):
        for item in filtered_answer.get(bucket, []):
            if isinstance(item, dict):
                for k in ("value", "posterior", "probability", "kinship"):
                    v = item.get(k)
                    if isinstance(v, (int, float)):
                        allowed_nums.add(float(v))
                        allowed_nums.add(round(float(v) * 100.0, 4))

    unknown_items = filtered_answer.get("unknown", [])
    resolutions = [
        _scrub_text(str(u.get("resolution", "Additional testing required")))
        if isinstance(u, dict)
        else "Additional testing required"
        for u in unknown_items
    ]

    return DeidentifiedNarratorPayload(
        intent=str(filtered_answer.get("intent", "T01")),
        role=str(filtered_answer.get("role", "CLINICIAN")),
        ledger_version=int(filtered_answer.get("ledger_version", 1)),
        headline=f"Structured analysis summary for intent {filtered_answer.get('intent', 'T01')}",
        slot_claims=slot_claims,
        hypotheses=hyps_out,
        allowed_numbers=sorted(allowed_nums),
        allowed_entities=sorted(allowed_entities),
        has_inferred=bool(filtered_answer.get("inferred") or hyps_out),
        has_unknown=bool(unknown_items),
        unknown_resolutions=resolutions,
    )


def render_template_narrative(filtered_answer: dict[str, Any]) -> str:
    """F101: Deterministic template narrator producing compliant, role-safe prose."""
    role = str(filtered_answer.get("role", "CLINICIAN"))
    claims = filtered_answer.get("claims", [])
    hyps = filtered_answer.get("hypotheses", [])
    unknown = filtered_answer.get("unknown", [])
    inferred = filtered_answer.get("inferred", [])

    if role == "PATIENT_MEDIATED":
        # Short sentences and simple words guarantee Flesch-Kincaid grade <= 9
        parts = ["Here is a clear summary of your family review."]
        if claims:
            cids = ", ".join(str(c.get("claim_id", "item")) for c in claims[:3])
            parts.append(f"Checked family notes match {cids}.")
        if hyps or inferred:
            top = str(hyps[0].get("id", "one")) if hyps else "a pattern"
            parts.append(f"The pattern may fit {top} inheritance.")
        if unknown:
            res = (
                str(unknown[0].get("resolution", "a follow-up test"))
                if isinstance(unknown[0], dict)
                else "a follow-up test"
            )
            parts.append(f"Some results are unknown, and {res} would clarify them.")
        parts.append("This summary supports care team talks and is not a diagnosis.")
        return " ".join(parts)

    parts = [f"{filtered_answer.get('headline', 'Structured family summary')}."]
    for c in claims[:5]:
        cid = c.get("claim_id", "claim")
        stmt = str(c.get("statement", "Verified ledger observation")).rstrip(".")
        parts.append(f"[{cid}] {stmt}.")
    if hyps:
        h = hyps[0]
        if "posterior" in h:
            parts.append(
                f"Hypothesis {h.get('id')} is {h.get('status')} and appears consistent with "
                f"estimated posterior {float(h['posterior']):.2f}."
            )
        else:
            parts.append(f"Hypothesis {h.get('id')} appears consistent with current evidence.")
    elif inferred:
        parts.append("Inferred risk bounds suggest follow-up review based on available evidence.")
    if unknown:
        res = (
            str(unknown[0].get("resolution", "targeted testing"))
            if isinstance(unknown[0], dict)
            else "targeted testing"
        )
        parts.append(f"Untested relatives remain unknown; {res} would resolve uncertainty.")
    parts.append("Decision support output only.")
    return " ".join(parts)


class NarrativeValidationResult(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    passed: bool
    reasons: list[str] = Field(default_factory=list)
    fk_grade: float = 0.0


def validate_narrative_output(
    narrative_text: str,
    filtered_answer: dict[str, Any],
    *,
    allowed_numbers: list[float] | None = None,
    allowed_claim_ids: set[str] | None = None,
) -> NarrativeValidationResult:
    """F103: Strict faithfulness, claim mapping, hedging, unknown resolution, banned phrases & FK grade."""
    reasons: list[str] = []
    lower = narrative_text.lower()
    role = str(filtered_answer.get("role", "CLINICIAN"))

    # 1. Banned phrases check
    for phrase in BANNED_NARRATIVE_PHRASES:
        if phrase in lower:
            reasons.append(f"Banned deterministic/prescriptive phrase detected: {phrase}")

    # 2. Numeric faithfulness (percent & fraction normalized)
    nums_allowed: set[float] = set(allowed_numbers or [])
    nums_allowed.add(float(filtered_answer.get("ledger_version", 0)))
    for h in filtered_answer.get("hypotheses", []):
        if isinstance(h, dict) and isinstance(h.get("posterior"), (int, float)):
            val = float(h["posterior"])
            nums_allowed.update({val, round(val, 4), round(val * 100.0, 4)})
    for c in filtered_answer.get("claims", []):
        if isinstance(c, dict):
            for v in c.get("values", []):
                if isinstance(v, (int, float)):
                    nums_allowed.update({float(v), round(float(v) * 100.0, 4)})

    for raw_tok in _NUMBER_RE.findall(narrative_text):
        # Ignore integers immediately inside bracketed claim tags like [claim_1]
        if raw_tok.endswith("%"):
            num_val = float(raw_tok[:-1])
            frac_val = num_val / 100.0
            ok = any(abs(num_val - a) <= 1e-4 or abs(frac_val - a) <= 1e-4 for a in nums_allowed)
        elif "/" in raw_tok:
            p, q = raw_tok.split("/", 1)
            frac_val = float(p) / float(q) if float(q) != 0 else -1.0
            ok = any(abs(frac_val - a) <= 1e-4 for a in nums_allowed)
        else:
            # Skip digits embedded inside claim_N ids
            if f"claim_{raw_tok}" in narrative_text:
                continue
            num_val = float(raw_tok)
            ok = any(abs(num_val - a) <= 1e-4 for a in nums_allowed)
        if not ok:
            reasons.append(f"Unverified number {raw_tok} absent from structured payload")

    # 3. Factual claim attribution if claims exist and strict citation ids provided
    cids = (
        allowed_claim_ids
        if allowed_claim_ids is not None
        else {str(c.get("claim_id", "")) for c in filtered_answer.get("claims", []) if isinstance(c, dict)}
    )
    if cids and not any(cid in narrative_text for cid in cids):
        reasons.append("Narrative failed to reference any verified claim_id")

    # 4. Hedging when inferred items exist
    if (filtered_answer.get("inferred") or filtered_answer.get("hypotheses")) and not any(
        m in lower for m in HEDGING_MARKERS
    ):
        reasons.append("Inferred findings require approved hedging language")

    # 5. Unknown language when unknown items exist
    if filtered_answer.get("unknown") and not any(m in lower for m in UNKNOWN_MARKERS):
        reasons.append("Unknown items must be explicitly stated as unknown")

    # 6. Reading level for PATIENT_MEDIATED
    fk = flesch_kincaid_grade(narrative_text)
    if role == "PATIENT_MEDIATED" and fk > 9.0:
        reasons.append(f"Flesch-Kincaid grade {fk} exceeds PATIENT_MEDIATED limit of 9.0")

    return NarrativeValidationResult(passed=not reasons, reasons=reasons, fk_grade=fk)


async def generate_verified_narrative(
    filtered_answer: dict[str, Any],
    *,
    narrator_client: NarratorClientLookup | None = None,
    enable_external_narrator: bool = False,
) -> tuple[str, bool]:
    """Run F006 + F100 (optional) + F103; fall back to F101 deterministically on any validation failure.

    Returns `(narrative_text, used_fallback)`.
    """
    payload = deidentify_for_narrator(filtered_answer)
    if enable_external_narrator and narrator_client is not None:
        try:
            resp = await narrator_client.narrate(payload)
            candidate = str(getattr(resp, "text", resp))
            check = validate_narrative_output(
                candidate,
                filtered_answer,
                allowed_numbers=payload.allowed_numbers,
            )
            if check.passed:
                return candidate, False
        except Exception as exc:  # noqa: BLE001
            _logger.warning("external_narrator_fallback", error_type=type(exc).__name__)
    fallback = render_template_narrative(filtered_answer)
    return fallback, True
