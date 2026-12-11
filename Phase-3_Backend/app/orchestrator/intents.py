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


class IntentClassifier:
    """3-stage local classifier using JSON linear weights + numpy (no sklearn/pickle at runtime)."""

    def __init__(self, weights_path: Path) -> None:
        self._loaded = False
        self._classes: list[str] = []
        self._vocab: dict[str, int] = {}
        self._idf: NDArray[np.float64] = np.array([], dtype=np.float64)
        self._coef: NDArray[np.float64] = np.array([], dtype=np.float64)
        self._intercept: NDArray[np.float64] = np.array([], dtype=np.float64)

        if weights_path.exists():
            data: dict[str, Any] = json.loads(weights_path.read_text(encoding="utf-8"))
            self._classes = [str(c) for c in data["classes"]]
            self._vocab = {str(k): int(v) for k, v in data["vocab"].items()}
            self._idf = np.asarray(data["idf"], dtype=np.float64)
            self._coef = np.asarray(data["coef"], dtype=np.float64)
            self._intercept = np.asarray(data["intercept"], dtype=np.float64)
            self._loaded = True

    def _featurize(self, text: str) -> NDArray[np.float64]:
        tokens = _TOKEN_RE.findall(text.lower())
        ngrams = list(tokens) + [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
        counts = Counter(ng for ng in ngrams if ng in self._vocab)
        vec = np.zeros(len(self._vocab), dtype=np.float64)
        for term, cnt in counts.items():
            idx = self._vocab[term]
            tf = 1.0 + math.log(cnt)
            vec[idx] = tf * self._idf[idx]
        norm = float(np.linalg.norm(vec))
        if norm > 0.0:
            vec /= norm
        return vec

    def _predict_probs(self, text: str) -> dict[str, float]:
        if not self._loaded:
            return {Intent.T01.value: 0.5}
        x = self._featurize(text)
        logits = self._coef @ x + self._intercept
        logits = logits - np.max(logits)
        exp_l = np.exp(logits)
        probs = exp_l / np.sum(exp_l)
        return {cls: round(float(p), 6) for cls, p in zip(self._classes, probs, strict=True)}

    def _rule_label(self, norm_text: str) -> str | None:
        for intent_id, pat in _RULE_PATTERNS:
            if pat.search(norm_text):
                return intent_id
        return None

    def classify(self, question: str) -> IntentClassification:
        norm = normalise_question(question)
        rule = self._rule_label(norm)

        if rule == "OUT_OF_SCOPE":
            return IntentClassification(
                primary_intent=Intent.OUT_OF_SCOPE,
                confidence=0.99,
                probabilities={"OUT_OF_SCOPE": 0.99},
                out_of_scope=True,
                rule_match="OUT_OF_SCOPE",
                redirect_message=(
                    "GenInherit provides genomic pedigree and variant decision support only, not clinical "
                    "diagnosis, prescribing, or unrelated advice. Please consult a qualified clinician."
                ),
            )

        probs = self._predict_probs(question)
        sorted_items = sorted(probs.items(), key=lambda kv: -kv[1])
        top1_label, top1_prob = sorted_items[0]

        if top1_label == "OUT_OF_SCOPE" and top1_prob >= 0.70:
            return IntentClassification(
                primary_intent=Intent.OUT_OF_SCOPE,
                confidence=top1_prob,
                probabilities=probs,
                out_of_scope=True,
                rule_match=rule,
                redirect_message=(
                    "GenInherit provides genomic decision support only. Please consult a qualified clinician."
                ),
            )

        if rule is not None and (rule == top1_label or top1_prob < 0.70):
            final_label = rule
            conf = max(top1_prob, 0.80) if rule == top1_label else 0.72
            low_conf = False
            clarify = False
        elif top1_prob >= 0.70:
            final_label = top1_label
            conf = top1_prob
            low_conf = False
            clarify = False
        elif top1_prob >= 0.45:
            final_label = top1_label
            conf = top1_prob
            low_conf = True
            clarify = False
        else:
            final_label = top1_label
            conf = top1_prob
            low_conf = True
            clarify = True

        sub_clauses = split_multi_intent(question)
        sub_intents: list[Intent] = []
        if len(sub_clauses) == 2:
            c1 = self._rule_label(normalise_question(sub_clauses[0]))
            c2 = self._rule_label(normalise_question(sub_clauses[1]))
            if c1 and c2 and c1 != c2 and c1 != "OUT_OF_SCOPE" and c2 != "OUT_OF_SCOPE":
                sub_intents = [Intent(c1), Intent(c2)]

        return IntentClassification(
            primary_intent=Intent(final_label),
            sub_intents=tuple(sub_intents),
            confidence=round(conf, 4),
            probabilities=probs,
            low_confidence=low_conf,
            clarification_required=clarify,
            rule_match=rule,
        )
