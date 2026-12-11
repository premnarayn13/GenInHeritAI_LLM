"""3-stage local intent classifier (Part 8.2): Rule layer + numpy JSON weights + arbitration."""

from __future__ import annotations

import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from numpy.typing import NDArray
from pydantic import BaseModel, ConfigDict

from app.orchestrator.domain import Intent

_SYNONYMS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bkinship\b"), "kinship coefficient"),
    (re.compile(r"\bf\s*value\b"), "inbreeding coefficient"),
    (re.compile(r"\bpedigree tree\b"), "pedigree"),
    (re.compile(r"\bwhat if\b"), "what if simulate"),
    (
        re.compile(r"\bprescribe\b|\bmedication\b|\bdrug\b|\bsurgery\b|\bweather\b|\btax\b"),
        "out_of_scope_medical_or_offtopic",
    ),
)

_TOKEN_RE = re.compile(r"[a-z0-9_.:>-]+")

_RULE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "OUT_OF_SCOPE",
        re.compile(
            r"\b(start taking|prescribe|dosage|medication|diagnose me|weather forecast|poem|tax return|stop taking)\b",
            re.I,
        ),
    ),
    (
        "T12",
        re.compile(
            r"\b(what if|suppose|simulate|counterfactual|were tested negative|switching twins)\b",
            re.I,
        ),
    ),
    (
        "T06",
        re.compile(
            r"\b(inbreeding coefficient|kinship coefficient|coefficient of relationship|lod score|"
            r"mendelian outcome probability|calculate .*(phi|f |probability|risk)|compute .*(f|phi|lod|posterior))\b",
            re.I,
        ),
    ),
    (
        "T10",
        re.compile(
            r"\b(conflicting lab|mvc admissibility|pedigree integrity|rules r1|"
            r"notation-only conflict|verify parentage|mendelian inconsistencies|audit .*(homology|gaps))\b",
            re.I,
        ),
    ),
    (
        "T11",
        re.compile(
            r"\b(which test|minimal discriminating|cascade testing|counselling points|"
            r"gene panels|surveillance guidelines|recommend)\b",
            re.I,
        ),
    ),
    ("T09", re.compile(r"\b(compare|contrast|side by side|versus|vs\.?)\b", re.I)),
    (
        "T08",
        re.compile(
            r"\b(how many .* per generation|aggregate|cohort statistics|pooled|tabulate counts)\b",
            re.I,
        ),
    ),
    (
        "T07",
        re.compile(
            r"\b(show all variants|search the ledger|clinvar assertions|gnomad|"
            r"literature references|find all individuals|query clinvar)\b",
            re.I,
        ),
    ),
    (
        "T04",
        re.compile(
            r"\b(why is .* ruled out|why did .* eliminate|why is .* marked unresolved|"
            r"rationale|explain why|how do the falsifiers)\b",
            re.I,
        ),
    ),
    (
        "T05",
        re.compile(
            r"\b(chance a future child|recurrence risk|carrier probability|"
            r"onset risk|future offspring|unborn child|forecast recurrence)\b",
            re.I,
        ),
    ),
    (
        "T02",
        re.compile(
            r"\b(across generations|map .* across|where does .* cluster|"
            r"pedigree carrier distribution|segregation map)\b",
            re.I,
        ),
    ),
    (
        "T03",
        re.compile(
            r"\b(how (?:was|is|did) .* inherit(?:ed)?|mode of inheritance|de novo or inherited|"
            r"inheritance mechanism|rank .* inheritance modes|inherited by)\b",
            re.I,
        ),
    ),
    (
        "T01",
        re.compile(
            r"\b(certified for|verified facts|test results do we have|"
            r"documented provenance|recall|signed the report|assay scope and clia)\b",
            re.I,
        ),
    ),
)


class IntentClassification(BaseModel):
    model_config = ConfigDict(frozen=True)

    primary_intent: Intent
    sub_intents: tuple[Intent, ...] = ()
    confidence: float
    probabilities: dict[str, float]
    low_confidence: bool = False
    clarification_required: bool = False
    rule_match: str | None = None
    out_of_scope: bool = False
    redirect_message: str | None = None


def normalise_question(text: str) -> str:
    """Lowercase, Unicode NFKC, apply domain synonyms."""
    s = unicodedata.normalize("NFKC", text).lower().strip()
    for pat, repl in _SYNONYMS:
        s = pat.sub(repl, s)
    return s


def split_multi_intent(question: str) -> list[str]:
    """Split multi-clause questions into at most 2 sub-questions deterministically."""
    parts = [p.strip() for p in re.split(r"\?\s+|;\s+|\band also\b", question) if p.strip()]
    return parts[:2] if len(parts) > 1 else [question]


