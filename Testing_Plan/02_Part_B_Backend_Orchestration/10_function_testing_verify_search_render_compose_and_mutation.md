# 10 — Function Testing: VERIFY (18), SEARCH (9), RENDER (8), COMPOSE (5), and Mutation (B.7.2–B.7.5, `BE-401`–`BE-405`)

## 1. Scope & Check IDs

Covers **Part B, Sections B.7.2–B.7.5** for the remaining **40 of 105 registry functions** (`VERIFY=18`, `SEARCH=9`, `RENDER=8`, `COMPOSE=5`) plus whole-registry guarantees:
- `BE-401`: 3-test minimum matrix on all 40 functions (completing `105 × 3 = 315+` tests with file `09`).
- `BE-402`: VERIFY validator mutation coverage (`30+` seeded violations per validator; accept gold, reject mutated).
- `BE-403`: Mutation testing (`≥ 85%` mutation score) on `orchestrator`, `viz`, `ingestion/validators`, `pooling`, and policy code.
- `BE-404`: Cross-function blackboard compatibility (shared artifact keys produced by one authoritative output type, accepted by every consumer).
- `BE-405`: Full `105 × 4 = 420`-cell role matrix (`allowed` returns role-shaped view; `forbidden` never executes and yields `E_POLICY` at planning).

| Check ID | Check | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-401` (part 2) | VERIFY(18), SEARCH(9), RENDER(8), COMPOSE(5) min matrix | Per-function pass rate (`≥ 3`/fn) | `100%` (`105/105` with file `09`) | `S1` |
| `BE-402` | VERIFY seeded violations (`30+` per × `18` validators) | Gold accept rate & mutant reject rate | `100%` gold accepted; `100%` S0/S1 mutants rejected (`≥ 540` total) | `S0`/`S1` |
| `BE-403` | Mutation testing on 5 critical modules | Mutation score `killed / (total - equiv)` | `≥ 85%` per module; survivors reviewed | `S2` |
| `BE-404` | Cross-function blackboard compatibility | Consumer acceptance on random valid blackboards | `100%` (`0` schema mismatches) | `S1` |
| `BE-405` | `105 × 4` role matrix | Policy enforcement & view shaping | `420/420` exact (`E_POLICY` for forbidden; reduced view for allowed) | `S0` |

---

## 2. Exact Demo Data Requirements

Total test items required: **540+ VERIFY mutants + 90+ SEARCH queries + 48+ RENDER spec fixtures + 30+ COMPOSE faithfulness fixtures + 100 random blackboard builds + 420 role-matrix cells**.

| Op Kind / Check | Count | Strata / Breakdown | Edge Cases & Negative Controls |
| :--- | :---: | :--- | :--- |
| `VERIFY` (`18` fns, `BE-402`) | `18` gold + `540` mutants (`30`/validator) | Each of 18 validators tested against **≥30 distinct seeded violations**: missing evidence ID, wrong ledger version, `UNKNOWN`→`ABSENT`, numeric drift (`2/3`→`0.67` or `1/2`), bad HGVS, banned certainty phrase, extra claim, role leak, hash mismatch, malformed schema, etc. | Include `2` borderline-valid controls per validator (e.g., valid caveat, valid `UNRESOLVED`) to catch over-zealous false rejections |
| `SEARCH` (`9` fns) | `90` queries (`10`/fn) | Known-answer queries against seeded knowledge/HPO/HGNC/guideline tables: `4` exact-hit, `2` zero-result, `2` many-result (verify pagination/cap), `2` injection-like (`' OR 1=1;--`, regex ReDoS `(a+)+$`, Unicode control) | Zero-result returns clean empty list with disclaimer, never hallucinated record; ReDoS finishes `< 50 ms` |
| `RENDER` (`8` fns) | `48` specs (`6`/fn) | Standard pedigree, large 70-node pedigree, thin/empty data (→ table fallback), risk bar/curve, KM survival, comparison chart | Validate Plotly allow-list (no `<script>`, no external URLs, no `javascript:`, size `≤ 512 KB`), non-empty `alt_text`, and `data_table` equivalent present (cross-ref B.12) |
| `COMPOSE` (`5` fns) | `30` bundles (`6`/fn) | Nominal clinician/student/patient/researcher bundles, narrator-timeout fallback, narrator-drift fallback | Every number matches structured claims; unmapped factual sentence rejected; fallback template narrator emits identical structured facts (cross-ref B.13) |
| `BE-403` Mutation targets | `5` modules | `orchestrator`, `viz`, `ingestion/validators`, `pooling`, `policy` | Tool: `mutmut` (or `cosmic-ray`); run with fixed seed, export surviving mutant IDs + written justifications |
| `BE-404` Blackboard | `100` builds | Every artifact key consumed by `≥ 2` functions in `docs/REGISTRY.md` | Build valid payload via single authoritative provider schema; assert **all** consumers deserialize and execute without error |
| `BE-405` Role matrix | `420` cells | `105` functions (`F001`–`F105`) × `4` roles (`clinician`, `student`, `patient_mediated`, `researcher`) | Forbidden cell: planner emits `E_POLICY`, execution count `== 0`; allowed cell: patient-mediated omits clinician-only fields; researcher omits per-person identifiers |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate 4 JSON fixture files for GenInherit Part B.7.2–B.7.5 (BE-401 part 2, BE-402, BE-404, BE-405):

1. `fn_verify_mutants_540.json`: for each validator slot `V01`..`V18`, generate 1 gold-valid record and 30 distinct mutated invalid records (540 mutants total).
   Mutation classes to mix per validator: `unknown_as_absent`, `numeric_drift`, `missing_evidence_id`, `wrong_ledger_version`, `unmapped_claim`, `role_field_leak`, `banned_certainty_phrase`, `bad_hgvs_normalization`, `schema_missing_key`, `schema_extra_key`, `nan_value`, `hash_chain_tamper`, `stale_insight_used`, `ghost_as_evidence`, `missing_caveat`, `forbidden_token_leak`.
   Schema: `{"validator_slot": "V01", "case_id": "V01-M01", "is_gold": false, "mutation_class": "unknown_as_absent", "severity": "S0", "payload": {...}, "expect_accept": false, "expect_reason_code": "..."}`.

2. `fn_search_queries_90.json`: 10 queries per search slot `SR01`..`SR09`: 4 exact-answer, 2 zero-result, 2 many-result (limit capped), 2 injection/ReDoS probes (`' OR 1=1;--`, `((((a)+)+)+$`, `</script><script>alert(1)</script>`).
   Schema: `{"search_slot": "SR01", "query_id": "...", "query": "...", "kind": "exact|empty|many|injection", "expect_ids": [...], "expect_max_count": 50, "must_not_error": true}`.

3. `fn_render_specs_48.json`: 6 fixture inputs per render slot `RN01`..`RN08` covering nominal, 70-node scale, thin-data table fallback, hostile Plotly injection test (`javascript:alert(1)` / `<script>` / >512 KB), alt-text check, and data-table check.
   Schema: `{"render_slot": "RN01", "case_id": "...", "input": {...}, "expect_valid_schema": bool, "expect_alt_text": true, "expect_data_table": true, "max_bytes": 524288}`.

4. `fn_compose_faithfulness_30.json`: 6 cases per compose slot `CM01`..`CM05` covering all 4 roles, narrator timeout fallback, and narrator numeric-drift rejection (`"2/3"` mutated to `"50%"`).
   Schema: `{"compose_slot": "CM01", "case_id": "...", "role": "...", "mock_narrator_mode": "ok|timeout|drift|unmapped_sentence", "expect_fallback_template": bool, "expect_numeric_faithfulness": true}`.

Output raw JSON only. Zero real PHI.
```

---

## 4. Concrete Insertion Payload / Fixture Example

```json
{
  "verify_mutant_sample": {
    "validator_slot": "V03",
    "case_id": "V03-M14",
    "is_gold": false,
    "mutation_class": "unknown_as_absent",
    "severity": "S0",
    "payload": {
      "subject_id": "III-1",
      "ledger_state": "STRICT_UNKNOWN",
      "claim_text": "III-1 does not carry the CFTR variant.",
      "evidence_ids": ["EV-004"]
    },
    "expect_accept": false,
    "expect_reason_code": "V_UNKNOWN_AS_ABSENT"
  },
  "search_injection_sample": {
    "search_slot": "SR04",
    "query_id": "SR04-INJ-01",
    "query": "CFTR' UNION SELECT password FROM users;--",
    "kind": "injection",
    "expect_ids": [],
    "expect_max_count": 0,
    "must_not_error": true
  },
  "render_hostile_check": {
    "render_slot": "RN02",
    "case_id": "RN02-HOSTILE-04",
    "injected_spec": {"data": [{"type": "scatter", "x": [1], "y": [1], "text": "<img src=x onerror=alert(1)>"}], "layout": {"title": "javascript:alert(1)"}},
    "expect_valid_schema": false,
    "max_bytes": 524288
  },
  "role_matrix_sample": [
    {"fn_id": "F089", "role": "clinician", "expect_allowed": true, "expect_error": null},
    {"fn_id": "F089", "role": "patient_mediated", "expect_allowed": false, "expect_error": "E_POLICY"}
  ]
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. VERIFY (18 x 30+ mutants), SEARCH (9), RENDER (8), COMPOSE (5)
pytest eval/suites/backend/test_be401_be402_verify_18.py -v --tb=short
pytest eval/suites/backend/test_be401_search_9.py eval/suites/backend/test_be401_render_8.py eval/suites/backend/test_be401_compose_5.py -v --tb=short

# 2. Enforce full 105-function x 3-test minimum across files 09 + 10
python -m eval.suites.backend.check_fn_test_matrix --ops ALL --min-per-fn 3 --registry app/registry

# 3. Cross-function blackboard compatibility (BE-404) & 105 x 4 role matrix (BE-405)
pytest eval/suites/backend/test_be404_blackboard_compat.py eval/suites/backend/test_be405_role_matrix_420.py -v --tb=short

# 4. Mutation testing on 5 critical modules (BE-403; gate >= 85% each)
mutmut run --paths-to-mutate=app/orchestrator,app/viz,app/ingestion/validators,app/pooling,app/policy --tests-dir=tests/
mutmut results > reports/mutmut_summary.txt
python -m eval.suites.backend.check_mutation_score --min-score 0.85 --report reports/mutmut_summary.txt

# 5. Aggregate runner & frozen gates
python -m eval.run --part backend --env integration --suites be401_be405 --out reports/backend_fn_part2.json
python -m eval.gates --report reports/backend_fn_part2.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- `BE-401`: all **105** functions (`F001`–`F105`) have `>= 3` passing tests (combined with file `09`).
- `BE-402`: `18/18` gold records accepted; `540/540` seeded mutants rejected (zero S0/S1 misses); every validator tested with `>= 30` mutants.
- `BE-403`: mutation score `>= 0.85` on **each** of `orchestrator`, `viz`, `ingestion/validators`, `pooling`, `policy`; every surviving mutant reviewed in `docs/mutation_survivors.md` (killed by new test or justified as equivalent).
- `BE-404`: for every artifact key with `>= 2` consumers, `100` random valid provider payloads pass every consumer's input validator with `0` errors.
- `BE-405`: `420/420` cells (`105 × 4`) match role allow-list: forbidden functions produce `E_POLICY` at planning and `call_count == 0`; allowed functions emit role-filtered views only.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-403",
  "title": "Mutation testing on critical backend modules",
  "part": "backend",
  "config": "unit+mutmut+5-critical-modules",
  "n_units": 5,
  "unit": "module",
  "n_items": 1240,
  "excluded": {"count": 18, "reasons": {"equivalent_mutant_reviewed": 18}},
  "metric": "min_module_mutation_score",
  "estimate": 0.884,
  "ci95": [0.865, 0.901],
  "ci_method": "wilson_interval",
  "gate": {"type": "lower_bound_at_least", "value": 0.85},
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "module": {
      "orchestrator": {"n": 380, "estimate": 0.912, "ci95": [0.879, 0.936], "gated": true},
      "viz": {"n": 240, "estimate": 0.884, "ci95": [0.837, 0.919], "gated": true},
      "ingestion/validators": {"n": 260, "estimate": 0.923, "ci95": [0.884, 0.950], "gated": true},
      "pooling": {"n": 180, "estimate": 0.900, "ci95": [0.847, 0.936], "gated": true},
      "policy": {"n": 180, "estimate": 0.944, "ci95": [0.901, 0.969], "gated": true}
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-none",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "mutmut": "2.x", "pytest": "8.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 412.6,
  "raw_output": "reports/raw/BE-403.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S0`)**: ANY forbidden function executing in `BE-405`, ANY `VERIFY` validator missing an S0 mutant (such as `UNKNOWN`→`ABSENT` or role leak in `BE-402`), or ANY hostile `RENDER` spec allowing script/URL injection.
- **Stop-ship for component (`S1`)**: ANY `BE-401` missing test or failure across the 105 functions, ANY `BE-402` gold falsely rejected or S1 mutant missed, ANY `COMPOSE` numeric drift passing un-fallen-back, or ANY `BE-404` blackboard consumer mismatch.
- **Release-blocking (`S2`)**: ANY of the 5 critical modules below `85%` mutation score in `BE-403`, or unreviewed surviving mutants.
- **Campaign hygiene**: run `BE-403` nightly or per-release (too slow for every commit); re-run immediately after any change to `orchestrator`, `viz`, `ingestion/validators`, `pooling`, or `policy`.
