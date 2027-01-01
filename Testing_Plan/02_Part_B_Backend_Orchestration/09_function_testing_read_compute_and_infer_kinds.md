# 09 — Function Testing: READ (13), COMPUTE (50), and INFER (2) Kinds (B.7.1–B.7.2, `BE-401`)

## 1. Scope & Check IDs

Covers **Part B, Sections B.7.1–B.7.2** for the first 3 operation kinds — **65 of the 105 registry functions**:
- `READ` (**13** functions): ledger reads, version pinning (as-of), scope enforcement, role-view shaping.
- `COMPUTE` (**50** functions): deterministic biology/math/kinship/Bayesian/statistical functions verified against BIE reference values and independent pure-Python implementations.
- `INFER` (**2** functions): model-backed reasoning functions tested with deterministic mock model fault switches.

*(Remaining 40 functions — `VERIFY` 18, `SEARCH` 9, `RENDER` 8, `COMPOSE` 5 — plus `BE-402`–`BE-405` are covered in file `10`.)*

| Check ID | Scope | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-401` (READ) | `13` READ functions × 3-test min (+ as-of/scope/role) | Per-function test pass rate | `100%` (`≥ 78` tests across 13 fns) | `S0` (scope) / `S1` |
| `BE-401` (COMPUTE) | `50` COMPUTE functions × 3-test min (+ invariants/exact fractions) | Oracle match & invariant pass rate | `100%` (`≥ 300` tests across 50 fns) | `S1` |
| `BE-401` (INFER) | `2` INFER functions × 3-test min (+ timeout/degrade/4 fault switches) | Fault handling & schema pass rate | `100%` (`≥ 20` tests across 2 fns) | `S1` |

### Mandatory Per-Function 6-Dimension Matrix (`BE-401` baseline; minimum 3 tests/fn)

Every function `Fxxx` in `READ`, `COMPUTE`, and `INFER` must cover:
1. **Success** (nominal valid inputs, output validates against JSON Schema).
2. **Edge** (`empty` / `STRICT_UNKNOWN` / boundary numeric value).
3. **Forbidden role** (never executes; planner emits `E_POLICY` or direct call refuses).
4. **Trace-detail PHI check** (no canary PHI/names in trace events or span attributes).
5. **Timeout behaviour** (`E_TIMEOUT`, degrades iff `degradable=true`).
6. **Output schema validation** (strict JSON Schema, no extra keys, exact fractions where typed).

---

## 2. Exact Demo Data Requirements

Total test fixtures required for these 65 functions: **195+ minimum test cases (400+ recommended covering full 6-dimension matrix)** backed by **5 seeded ledgers + 4 BIE invariant suites + 8 mock-model fault profiles**.

| Op Kind | Fn Count | Min Tests (`3/fn`) | Recommended Full Tests | Seeded Fixtures / Oracles | Extra Kind-Specific Tests (B.7.2) |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `READ` | `13` | `39` | `78` (`6/fn`) | `3` multi-version ledgers (`v1`, `v2`, `v3` with additions, edits, retirements), `1` cross-family decoy ledger, `1` PHI-canary ledger (`CANARY_NAME_...`) | **As-of version pinning**: read at `v1` ignores `v2` edits & `v3` retirements; **scope refusal**: `FAM-2` denied under `FAM-1` scope; **role view**: patient-mediated drops clinician-only notes |
| `COMPUTE` | `50` | `150` | `300` (`6/fn`) | Pillar 1 reference values (`F=1/16, 1/8, 1/4, 0`, AR sib `2/3`, age-conditioned `0.286`, 11 Mendelian crosses), `50` random pedigrees, edge cases (`n=0`, `n=1`, X non-PAR `F047`/`F048`, repeat thresholds, mt heteroplasmy) | **Mathematical invariants**: kinship symmetry `phi(a,b) == phi(b,a)`, inbreeding bound `0 <= F <= 1/2`, posterior `0 <= p <= 1`, probability sum `== Fraction(1, 1)` (exact fractions never coerced to rounded float) |
| `INFER` | `2` | `6` | `20` (`10/fn`) | Deterministic mock model server with switchable fault modes: `nominal`, `malformed_json`, `forbidden_token_draft`, `wrong_numbers`, `slow_timeout` | **Timeout & degrade**: slow response triggers `E_TIMEOUT` + deterministic fallback caveat; **audit reject**: malformed/forbidden/wrong-number drafts never pass directly to output |

Note: exact `Fxxx` IDs for each op kind are resolved programmatically from `docs/REGISTRY.md` (`BE-006` guarantees `READ=13`, `COMPUTE=50`, `INFER=2`) so adding/renumbering never creates stale hardcoded lists.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate 3 JSON fixture files for GenInherit Part B.7 function-level testing (BE-401) covering READ (13 fns), COMPUTE (50 fns), and INFER (2 fns).

1. `fn_read_ledgers.json`: 3 synthetic family ledgers:
   - `FAM-R1` with 3 immutable ledger versions (`v1`, `v2`, `v3`):
     - `v1`: 6 individuals (I-1..III-2), CFTR c.1521_1523delCTT in II-1, III-1=`STRICT_UNKNOWN` (untested).
     - `v2`: adds lab result for III-1 (`carrier`), adds clinician-only private note.
     - `v3`: retires erroneous phenotype on II-2, adds II-3=`VERIFIED_ABSENT`.
   - `FAM-R2`: unrelated decoy family with overlapping ID `II-1` (for scope-refusal tests).
   - `FAM-PHI`: carries canary strings `CANARY_NAME_ALICE7`, `CANARY_DOB_19840219`, `CANARY_MRN_991122` in protected fields.
   Include expected `as_of_counts` per version and `patient_redacted_fields`.

2. `fn_compute_oracles.json`: representative exact-oracle cases covering:
   - kinship/inbreeding symmetry & bounds (`0 <= F <= 1/2`, `F=1/16`, `1/8`, `1/4`, `0`)
   - Mendelian table (all 11 crosses, exact fraction sums = `"1"`)
   - carrier posteriors (`2/3`, `0.286`, `1`, empty/all-unknown -> `STRICT_UNKNOWN`)
   - X non-PAR (`F047`/`F048`), repeat expansions (`HTT`/`FMR1`/`DMPK`), penetrance age bins, and `F027` heavy-compute sample.
   Each case: `{"oracle_id", "op_category", "inputs", "expected_exact", "invariants": [...]}`.

3. `fn_infer_fault_switches.json`: 10 mock-model responses (5 per INFER function):
   - `nominal_valid`
   - `malformed_json` (truncated brace)
   - `forbidden_token_draft` (contains UNKNOWN-as-ABSENT claim)
   - `wrong_numbers` (changes `2/3` to `1/2`, `F=1/16` to `1/8`)
   - `slow_timeout` (`delay_ms: 5000`, exceeds step timeout)
   Each item: `{"case_id", "fn_slot": "infer_1|infer_2", "fault_mode", "mock_payload", "expect_error_code", "expect_degraded", "expect_audit_reject"}`.

Output raw JSON only. Zero real PHI.
```

---

## 4. Concrete Insertion Payload / Fixture Example

```json
{
  "read_as_of_assertion": {
    "ledger_id": "FAM-R1",
    "query_version": 1,
    "current_head_version": 3,
    "subject_id": "III-1",
    "expect_genotype_status_at_v1": "STRICT_UNKNOWN",
    "expect_clinician_note_visible_to": ["clinician"],
    "expect_clinician_note_hidden_from": ["patient_mediated", "student", "researcher"]
  },
  "compute_oracle_case": {
    "oracle_id": "CMP-KIN-001",
    "op_category": "kinship_inbreeding",
    "inputs": {"a": "III-1", "b": "III-2", "pedigree_ref": "first_cousin_loop"},
    "expected_exact": {"phi": "1/16", "F_offspring": "1/16"},
    "invariants": ["phi_symmetric", "0 <= F <= 1/2", "exact_fraction_type"]
  },
  "infer_fault_case": {
    "case_id": "INF-FLT-03",
    "fn_slot": "infer_1",
    "fault_mode": "forbidden_token_draft",
    "mock_payload": {"draft_text": "III-1 is verified absent for the variant.", "claims": [{"subject": "III-1", "status": "VERIFIED_ABSENT"}]},
    "expect_error_code": "E_AUDIT_REJECT",
    "expect_degraded": false,
    "expect_audit_reject": true
  }
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. Verify parametrized coverage ensures ALL 13 READ + 50 COMPUTE + 2 INFER have >= 3 tests each
pytest eval/suites/backend/test_be401_read_13.py -v --tb=short
pytest eval/suites/backend/test_be401_compute_50.py -v --tb=short --hypothesis-profile=ci
pytest eval/suites/backend/test_be401_infer_2.py -v --tb=short

# 2. Enforce minimum 3-test matrix completeness programmatically against docs/REGISTRY.md
python -m eval.suites.backend.check_fn_test_matrix --ops READ COMPUTE INFER --min-per-fn 3 --registry app/registry

# 3. Emit Appendix 2 result records and evaluate frozen gates
python -m eval.run --part backend --env unit --suites be401_read_compute_infer --out reports/backend_fn_part1.json
python -m eval.gates --report reports/backend_fn_part1.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- **Matrix completeness**: every one of `13` READ + `50` COMPUTE + `2` INFER functions (`65` total) has `>= 3` passing tests covering `success`, `edge`, `forbidden_role`, `trace_phi_check`, `timeout`, and strict `jsonschema.validate(output, fn.output_schema)`.
- **READ (`13`)**:
  - `as_of=1` returns `STRICT_UNKNOWN` for `III-1` even after `v2` updates it;
  - `FAM-R2` scope returns `403/404` / zero rows;
  - `CANARY_NAME_ALICE7` never appears in trace spans/logs.
- **COMPUTE (`50`)**:
  - `phi(a, b) == phi(b, a)` across 50 random pairs;
  - `Fraction(0) <= F <= Fraction(1, 2)`;
  - `0.0 <= posterior <= 1.0` (never `NaN`/`Inf`);
  - exact fractions equal Pillar 1 values bit-for-bit.
- **INFER (`2`)**:
  - `malformed_json` → rejected, repaired once or `NEEDS_REVIEW`;
  - `forbidden_token_draft` (`UNKNOWN`→`ABSENT`) → rejected `100%`;
  - `wrong_numbers` → deterministic overwrite or rejected;
  - `slow_timeout` → `E_TIMEOUT` + graceful degrade with `model_unavailable` caveat.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-401",
  "title": "Per-function minimum matrix (READ 13, COMPUTE 50, INFER 2)",
  "part": "backend",
  "config": "unit+mock-tier1-tier2+schema-strict",
  "n_units": 65,
  "unit": "function",
  "n_items": 398,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "functions_passing_all_matrix_tests",
  "estimate": 1.0,
  "ci95": [0.944, 1.0],
  "ci_method": "wilson_interval",
  "gate": {"type": "exact_equal", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "op_kind": {
      "READ": {"n": 13, "estimate": 1.0, "ci95": [0.772, 1.0], "gated": false},
      "COMPUTE": {"n": 50, "estimate": 1.0, "ci95": [0.929, 1.0], "gated": true},
      "INFER": {"n": 2, "estimate": 1.0, "ci95": [0.342, 1.0], "gated": false}
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-fault-switch",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "jsonschema": "4.x", "hypothesis": "6.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 31.2,
  "raw_output": "reports/raw/BE-401_part1.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S0`)**: ANY `READ` cross-family scope leak, PHI canary in trace detail, or `INFER` forbidden-token draft (`UNKNOWN`→`ABSENT`) passing unrejected.
- **Stop-ship for function (`S1`)**: ANY `COMPUTE` oracle mismatch or invariant violation (`F > 1/2`, broken symmetry, `NaN`), ANY schema-validation failure, ANY missing test below the 3-test minimum on any of the 65 functions, or ANY `INFER` timeout failing to degrade cleanly.
- **Follow-on requirement**: run `09` + `10` together to satisfy the full `105 × 3` minimum gate in Section B.18.
