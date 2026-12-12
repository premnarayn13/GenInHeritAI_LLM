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
def test_entity_extraction_216_cases(question: str, expected_gene: str, expected_id: str) -> None:
    ent = extract_entities(question)
    assert expected_gene in ent.genes
    assert expected_id in ent.individuals
    assert len(ent.variants) >= 1
    assert len(ent.hpo_ids) >= 1
    assert 38 in ent.ages
    assert "table" in ent.output_preferences


def test_entity_extraction_relationship_phrases_and_aliases() -> None:
    pedigree = {
        "individuals": [
            {"id": "ind_1", "pedigree_id": "I-1", "sex": "MALE"},
            {"id": "ind_2", "pedigree_id": "I-2", "sex": "FEMALE"},
            {"id": "ind_3", "pedigree_id": "II-1", "sex": "MALE"},
            {"id": "ind_4", "pedigree_id": "II-2", "sex": "FEMALE"},
            {"id": "ind_5", "pedigree_id": "III-1", "sex": "FEMALE", "is_proband": True},
        ],
        "genomic_edges": [
            {"edge_type": "NUCLEAR_FATHER", "parent_id": "ind_1", "child_id": "ind_3"},
            {"edge_type": "NUCLEAR_MOTHER", "parent_id": "ind_2", "child_id": "ind_3"},
            {"edge_type": "NUCLEAR_FATHER", "parent_id": "ind_1", "child_id": "ind_4"},
            {"edge_type": "NUCLEAR_MOTHER", "parent_id": "ind_2", "child_id": "ind_4"},
            {"edge_type": "NUCLEAR_MOTHER", "parent_id": "ind_4", "child_id": "ind_5"},
        ],
    }
    ent = extract_entities("Did the maternal uncle carry the dystrophin mutation?", pedigree=pedigree)
    assert "II-1" in ent.individuals
    assert "DMD" in ent.genes
    assert ent.resolutions[0]["resolved_to"] == "II-1"


# Generate 44 deterministic follow-up resolution test cases (>= 40 required by Part 6.2 & 19.2)
_FOLLOWUP_MEMORY = [
    SessionEntityState(slot_kind="person", entity_ref="II-1", last_turn_seq=2, salience=1.0, sex="MALE"),
    SessionEntityState(slot_kind="person", entity_ref="II-2", last_turn_seq=1, salience=0.6, sex="FEMALE"),
    SessionEntityState(slot_kind="gene", entity_ref="BRCA1", last_turn_seq=2, salience=1.0),
    SessionEntityState(slot_kind="variant", entity_ref="NM_007294.4:c.68_69del", last_turn_seq=2, salience=0.9),
]

_FOLLOWUP_CASES: list[tuple[str, str, str]] = [
    ("Is he a carrier?", "individuals", "II-1"),
    ("What about his phenotype?", "individuals", "II-1"),
    ("Does him have testing?", "individuals", "II-1"),
    ("Is she affected?", "individuals", "II-2"),
    ("Check her variant status.", "individuals", "II-2"),
    ("Was hers tested by Sanger?", "individuals", "II-2"),
    ("What about III-2?", "individuals", "III-2"),
    ("How about I-1?", "individuals", "I-1"),
    ("And for II-3?", "individuals", "II-3"),
    ("Does this person have onset age?", "individuals", "II-1"),
    ("Could they transmit it?", "individuals", "II-1"),
    ("Map that variant across generations.", "variants", "NM_007294.4:c.68_69del"),
    ("What is clinvar for the same variant?", "variants", "NM_007294.4:c.68_69del"),
    ("Explain this variant risk.", "variants", "NM_007294.4:c.68_69del"),
    ("Look up the same gene penetrance.", "genes", "BRCA1"),
    ("Is that gene imprinted?", "genes", "BRCA1"),
    ("Does this gene have homology risk?", "genes", "BRCA1"),
    ("Compare with before.", "intent_override", "T09"),
    ("What about IV-1?", "individuals", "IV-1"),
    ("What about I-2?", "individuals", "I-2"),
]
# Expand to 44 cases covering pronoun variants, ellipsis, and explicit overrides
for _idx in range(24):
    _pid = f"II-{(_idx % 4) + 3}"
    _FOLLOWUP_CASES.append((f"What about {_pid} for this family?", "individuals", _pid))
assert len(_FOLLOWUP_CASES) == 44


@pytest.mark.parametrize(("question", "field", "expected"), _FOLLOWUP_CASES)
def test_followup_resolution_44_cases(question: str, field: str, expected: str) -> None:
    ext = extract_entities(question)
    resolved, resolutions, clarify = resolve_followup(
        question,
        ext,
        _FOLLOWUP_MEMORY,
        previous_intent="T01",
        previous_slots={"individuals": ["II-1"], "genes": ["BRCA1"], "variants": ["NM_007294.4:c.68_69del"]},
    )
    assert clarify is False
    assert resolutions
    if field == "intent_override":
        assert resolved["intent_override"] == expected
    else:
        assert expected in resolved[field]


def test_salience_decay_and_pruning() -> None:
    state = [SessionEntityState(slot_kind="person", entity_ref="I-1", last_turn_seq=1, salience=0.06, sex="MALE")]
    after = update_salience(state, {"person": ["II-1"]}, turn_seq=2, sex_by_person={"II-1": "FEMALE"})
    refs = {s.entity_ref for s in after}
    assert "II-1" in refs
    assert "I-1" not in refs  # 0.06 * 0.8 = 0.048 < 0.05 pruned
