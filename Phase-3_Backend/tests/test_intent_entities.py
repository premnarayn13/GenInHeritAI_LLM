"""M4 tests: intent classifier (12 intents + OOS + arbitration + multi-intent),
200+ entity extraction, 40+ follow-ups."""

from __future__ import annotations

from pathlib import Path

import pytest

from app.orchestrator.domain import Intent
from app.orchestrator.entities import (
    SessionEntityState,
    extract_entities,
    resolve_followup,
    update_salience,
)
from app.orchestrator.intents import IntentClassifier

_WEIGHTS = Path(__file__).resolve().parents[1] / "app" / "orchestrator" / "intent_weights.json"


def test_intent_classifier_all_12_intents_plus_out_of_scope() -> None:
    clf = IntentClassifier(_WEIGHTS)
    cases = [
        ("What is certified for II-1?", Intent.T01),
        ("Map the BRCA1 variant across the pedigree.", Intent.T02),
        ("How was NM_007294.4:c.68_69del inherited by III-1?", Intent.T03),
        ("Why is maternal inheritance ruled out for DMD?", Intent.T04),
        ("What is the chance a future child is affected?", Intent.T05),
        ("What is the inbreeding coefficient of III-1?", Intent.T06),
        ("Show all variants classified likely pathogenic in this family.", Intent.T07),
        ("How many carriers per generation are recorded?", Intent.T08),
        ("Compare II-1 and II-3 genotypes and phenotypes.", Intent.T09),
        ("Are there conflicting lab reports in this family?", Intent.T10),
        ("Which test would resolve the maternal origin for III-1?", Intent.T11),
        ("What if the mother were tested negative for this variant?", Intent.T12),
        ("Prescribe me the right dosage of metformin.", Intent.OUT_OF_SCOPE),
    ]
    for q, expected in cases:
        res = clf.classify(q)
        assert res.primary_intent == expected, f"Expected {expected} for {q!r}, got {res.primary_intent}"


def test_intent_classifier_multi_intent_and_low_confidence() -> None:
    clf = IntentClassifier(_WEIGHTS)
    multi = clf.classify("What is certified for II-1?; What if the mother were tested negative?")
    assert len(multi.sub_intents) == 2
    assert multi.sub_intents[0] == Intent.T01
    assert multi.sub_intents[1] == Intent.T12

    ambig = clf.classify("blargle floozium xyzzy")
    assert ambig.low_confidence is True or ambig.clarification_required is True


# Generate 216 deterministic entity extraction cases (>= 200 required by Part 19.2)
_ENTITY_CASES: list[tuple[str, str, str]] = []
for _g in ("BRCA1", "BRCA2", "LMNA", "CFTR", "DMD", "PMS2", "HTT", "FMR1", "SCN1A"):
    for _id in ("I-1", "II-3", "III-2", "IV-1"):
        for _var in ("NM_007294.4:c.68_69del", "c.1521_1523delCTT", "rs121913529"):
            for _pheno in ("cardiomyopathy", "HP:0001250"):
                _ENTITY_CASES.append(
                    (f"Check {_id} for {_g} variant {_var} with {_pheno} at age 38 as a table", _g, _id)
                )
assert len(_ENTITY_CASES) == 216


@pytest.mark.parametrize(("question", "expected_gene", "expected_id"), _ENTITY_CASES)
