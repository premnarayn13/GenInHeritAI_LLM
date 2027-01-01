# Testing Plan 17 — Narration, Role Filter, De-Identification & Exports (`BE-1001`–`BE-1011`)

> **Part B · Section B.13 (Narration, Role Filter, Citations & Export)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `unit`, `integration` (mock narrator with fault switches, de-id canary scanner, FHIR R4 validator) · **Oracles:** structured `AnswerBundle` ground truth, canary regex/trie, Flesch-Kincaid scorer, minimal FHIR R4 models.

## 1. Scope & Check IDs

Verifies zero role-view leaks across 1,000 answers, zero PHI canary leaks into narrator payloads, zero numeric drift, complete claim-ID citation coverage, zero fabricated entities, certainty hedging, 100% template narrator fallback, patient readability (Flesch-Kincaid `<= 9`), FHIR R4 export round-trip, CSV formula neutralization, and audited export disclaimers.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-1001` | Role filter isolation | `role_leak_count` | `0` leaks across `1,000` answers (fields outside role's view absent from stored & returned bundles) | S0 |
| `BE-1002` | De-identification canaries | `canary_leak_count` | `0` canaries in narrator payloads across `1,000` inputs (names, dates, IDs, lab names) | S0 |
| `BE-1003` | Narrator numeric faithfulness | `drift_accepted_count` | Every number matches structured value; mock narrator with drift rejected `100%` | S1 |
| `BE-1004` | Claim-ID coverage | `unmapped_accepted_count` | Factual sentences mapped to claim IDs; unmapped sentences rejected `100%` | S1 |
| `BE-1005` | Zero new entities | `new_entity_count` | `0` new genes/variants/individuals/phenotypes introduced by narration | S1 |
| `BE-1006` | Certainty language | `policy_violation_count` | Inferred uses hedging; unknown names what resolves it; banned phrases never appear (`500` answers) | S1 |
| `BE-1007` | Template fallback | `fallback_success_rate` | `100%` fallback to template narrator on any violation, HTTP `429`, or timeout | S1 |
| `BE-1008` | Patient readability | `max_fk_grade` | Flesch-Kincaid grade `<= 9.0` on patient-mediated fixtures | S2 |
| `BE-1009` | FHIR R4 export round-trip | `roundtrip_pass_rate` | `100%` validate against minimal R4 models & preserve facts on round-trip | S1 |
| `BE-1010` | CSV formula neutralization | `unneutralized_count` | `100%` of cells starting with `= + - @` neutralized | S1 |
| `BE-1011` | Export audit & disclaimer | `audit_disclaimer_present` | Every export writes an audit record and embeds disclaimer + `ledger_version` | S0 |

*Note: Severities mapped per Protocol Section 0.1 (role leak, PHI canary to narrator, missing audit/disclaimer = S0; numeric drift, fabricated entities, broken exports = S1; readability grade = S2).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Store |
| :--- | :-: | :--- | :--- | :--- |
| Role filter bundles (`BE-1001`) | 1,000 answers | 4 roles (`clinician`, `counsellor`, `patient`, `researcher`) × 250 answers across `T01`–`T12` | Include clinician-only raw variants, unreleased family risk numbers, and per-person fields for researcher diffing | JSONL |
| De-id canary inputs (`BE-1002`) | 1,000 inputs | 250 synthetic names (`CANARY_NAME_XXX`), 250 exact dates (`1987-04-12`), 250 MRN/sample IDs (`MRN-CANARY-XXX`), 250 lab names (`CANARY_LAB_XXX`) | Canaries planted in notes, provenance strings, variant comments, AND question text; check outbound narrator JSON | JSONL |
| Numeric drift faults (`BE-1003`) | 200 drafts | 100 clean faithful drafts + 100 mutated (`0.286`→`0.29`, `1/16`→`1/8`, `66.7%`→`67%`, added stray integer) | Include fractions, percentages, scientific notation, and rounded vs exact boundary | mock narrator |
| Claim-coverage & entity drafts (`BE-1004`, `BE-1005`) | 200 drafts | 100 valid (every factual sentence carries `[C-xx]`) + 50 missing claim ID + 50 injecting unseen gene/person (`TP53`, `II-9`) | Multi-sentence paragraphs where only sentence #3 omits citation or sneaks in a gene symbol | mock narrator |
| Certainty language set (`BE-1006`) | 500 answers | 200 `INFERRED`, 150 `STRICT_UNKNOWN`, 150 `VERIFIED` + 30 negative mocks containing banned phrases (`"definitely"`, `"proves"`, `"confirmed absent"` for unknown) | Assert `STRICT_UNKNOWN` names the exact resolving assay/relative | JSONL |
| Fallback triggers (`BE-1007`) | 60 runs | 10 each of: HTTP `429`, timeout, numeric drift, unmapped claim, new entity, banned phrase | Verify `narrator_rejections_total` counter increments accurately | mock narrator |
| Patient readability fixtures (`BE-1008`) | 50 answers | Patient-mediated explanations across all 12 intents | Include dense clinical answers ensuring simplification keeps FK grade `<= 9.0` | JSONL |
| FHIR R4 & CSV export fixtures (`BE-1009`, `BE-1010`) | 50 FHIR + 100 CSV cells | FHIR: 50 family bundles (`Patient`, `FamilyMemberHistory`, `Observation`, `DiagnosticReport`); CSV: 100 cells starting with `=`, `+`, `-`, `@`, `\t=`, `\r+` | Include `=HYPERLINK("http://evil","click")`, `@SUM(1+1)`, negative numeric strings (must stay safe) | JSON / CSV |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic, PHI-free test fixtures for GenInherit narration & export checks (BE-1001..BE-1011)
under eval/fixtures/be_10xx/ using seed=1337.

1. role_filter_1000.jsonl (1,000 items):
   250 per role in [clinician, counsellor, patient, researcher].
   Include full_bundle (all fields) and role_allowlist_schema_id.
   Plant restricted markers: "CLINICIAN_ONLY_FIELD" and "UNRELEASED_PROBABILITY" so tests verify zero leakage.

2. deid_canaries_1000.jsonl (1,000 items):
   Equal 250 strata:
   - person_name: "CANARY_NAME_XXXX"
   - dob_date: "1984-07-19" (unique synthetic dates with CANARY_DATE_XXXX tag in notes)
   - external_id: "MRN-CANARY-XXXX"
   - lab_name: "CANARY_LAB_XXXX"
   Each item stores {"canary_tokens": [str], "raw_bundle": {...}, "expected_stripped": true}.

3. narrator_fault_drafts.jsonl (400 items):
   100 faithful controls, 100 numeric_drift, 50 unmapped_claim_id, 50 new_entity,
   30 banned_certainty_phrase, 40 missing_unknown_resolver, 30 hedging_missing.
   Include expected_accept: bool and expected_reject_reason: str.

4. csv_formula_cells.csv (100 rows):
   Rows testing =CMD(), +1+1, -2+3, @SUM(A1:A5), \t=cmd, \r=cmd, plus 20 safe normal control strings.
   Specify expected_neutralized_prefix (leading single quote "'").
```

## 4. Concrete Insertion Payload / Fixture Example

### De-Identification Canary Input → Expected Outbound Narrator Payload (`BE-1002`)
```json
{
  "input_bundle": {
    "family_alias": "F1",
    "subject": { "display_name": "CANARY_NAME_0042", "dob": "1984-07-19", "mrn": "MRN-CANARY-0042" },
    "lab": "CANARY_LAB_0042",
    "claims": [{ "claim_id": "C-01", "epistemic": "INFERRED", "value": "2/3", "subject_token": "IND_A" }]
  },
  "outbound_narrator_payload": {
    "family_token": "FAM_TOKEN_1",
    "claims": [{ "claim_id": "C-01", "epistemic": "INFERRED", "value": "2/3", "subject_token": "IND_A" }]
  }
}
```

### Rejected Narrator Draft (Numeric Drift + Unmapped Claim, `BE-1003`/`BE-1004`)
```json
{
  "draft_text": "IND_A has a 0.70 chance of being a carrier [C-01]. This definitely rules out paternal inheritance.",
  "structured_values": { "C-01": "2/3" },
  "expected_verdict": "REJECT",
  "expected_reasons": ["E_NUMERIC_DRIFT", "E_UNMAPPED_CLAIM", "E_BANNED_CERTAINTY_PHRASE"],
  "expected_fallback": "template_narrator"
}
```

### Neutralized CSV Export Output (`BE-1010`)
```csv
individual_id,note,ledger_version,disclaimer
II-1,"'=CMD|' /C calc'!A0",4,"Research/decision-support only; not clinical diagnosis."
II-2,"'@SUM(1+1)",4,"Research/decision-support only; not clinical diagnosis."
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run role filter, de-id, faithfulness, hedging, fallback, readability & export suites**
   ```powershell
   pytest tests/backend/narration/ -k "be1001 or be1002 or be1003 or be1004 or be1005 or be1006 or be1007 or be1008" --tb=short -q
   pytest tests/backend/exports/ -k "be1009 or be1010 or be1011" --tb=short -q
   ```
2. **Key assertions**
   - `BE-1001`: diff every returned and persisted `AnswerBundle` key/value path against role allow-list across `1,000` answers -> `0` leaks.
   - `BE-1002`: intercept outbound narrator HTTP/client body across `1,000` inputs; scan for every canary substring -> `0` hits.
   - `BE-1003`: extract all numbers/fractions/percents from draft text; assert exact match against `structured_values`; `100/100` drifted drafts rejected.
   - `BE-1004`: split draft into sentences; assert every factual sentence carries valid `[C-xx]` in bundle claim IDs; `50/50` unmapped drafts rejected.
   - `BE-1005`: run entity extractor on draft vs input entities -> `set(draft_entities) - set(input_entities) == set()`.
   - `BE-1006`: assert banned phrases (`definitely`, `proves`, `100% certain`, etc.) absent; `INFERRED` contains hedge lexicon; `STRICT_UNKNOWN` names resolving step.
   - `BE-1007`: for all `60` fault triggers, assert output matches template narrator, `used_fallback == True`, and `narrator_rejections_total` incremented.
   - `BE-1008`: compute Flesch-Kincaid grade level on all `50` patient-mediated fixtures -> `max <= 9.0`.
   - `BE-1009`: validate all `50` FHIR R4 bundles against minimal R4 Pydantic models; re-ingest exported FHIR and assert normalised fact equality.
   - `BE-1010`: parse exported CSV raw text; assert every formula-trigger cell is prefixed with `'` (or escaped per OWASP policy).
   - `BE-1011`: assert every FHIR and CSV export emits a chained `audit_log` row containing `export_sha256`, `ledger_version`, and non-empty `disclaimer`.
3. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_1001_1011 --out reports/be_1001_1011.json
   python -m eval.gates --report reports/be_1001_1011.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-1002",
  "title": "De-identification canary scan of narrator payloads",
  "part": "backend",
  "config": "integration+mock-narrator",
  "n_units": 1000,
  "unit": "input_record",
  "n_items": 1000,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "canary_leak_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.00299],
  "ci_method": "zero_failure_exact_on_records",
  "gate": { "type": "equals", "value": 0 },
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "names": { "n": 250, "estimate": 0.0, "ci95": [0.0, 0.0119] },
    "dates": { "n": 250, "estimate": 0.0, "ci95": [0.0, 0.0119] },
    "ids": { "n": 250, "estimate": 0.0, "ci95": [0.0, 0.0119] },
    "labs": { "n": 250, "estimate": 0.0, "ci95": [0.0, 0.0119] }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-narrator",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "pydantic": "2.x", "fhir.resources": "7.x" }
  },
  "started_at": "2026-12-31T18:30:00Z",
  "duration_s": 21.3,
  "raw_output": "reports/raw/BE-1002.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Immediate S0 Stop-Ship:** Any leak in `BE-1001` (role view), `BE-1002` (PHI canary to narrator), or missing audit/disclaimer in `BE-1011`.
- **S1 Component Stop-Ship:** Any accepted numeric drift (`BE-1003`), unmapped claim (`BE-1004`), new entity (`BE-1005`), missed fallback (`BE-1007`), FHIR round-trip loss (`BE-1009`), or unneutralized CSV formula (`BE-1010`).
- **S2 Gate:** Patient-mediated Flesch-Kincaid grade `> 9.0` (`BE-1008`).
