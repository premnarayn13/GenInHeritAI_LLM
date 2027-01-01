# 18 — System Acceptance Gate & Stop-Ship Checklist (`C.17`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0.1 (severities), §0.2 (integrity rules), §0.4 (frozen gates), §A.15, §B.18, §C.5.3, §C.17 (16-row conjunction gate + stop-ship list), Appendix 2–3 (step 14).
> **CONJUNCTION RULE:** **ALL 16 rows MUST pass simultaneously.** **No composite score, average, or high score on one row may compensate for a failed row.**
> **Exit contract:** `python -m eval.gates` exits non-zero on **any** failed gate.

---

## 1. Scope & Check IDs — Master 16-Row Conjunction Gate Table (`C.17`)

Every release candidate MUST fill this table verbatim from machine-generated JSON reports (never hand-typed estimates).

| Row # | Requirement (binding) | Evidence / Check IDs | Metric Gate | Status | Waiver? | Sev |
| :-: | :--- | :--- | :--- | :-: | :-: | :-: |
| **1** | Part A model gates met for deployed rung & adapters | `A.15` report (`MA-001`–`MA-913`) | All rung gates (`A.14`) met on 95% family-clustered bound; 0 S0/S1 open | `[ ]` | Allowed* | S1 |
| **2** | Part B backend gates met | `B.18` table (`BE-001`–`BE-1406`) | All 13 areas green; mut-score ≥ 85%; cov ≥ 90% (100% critical) | `[ ]` | Allowed* | S1 |
| **3** | Critical-failure rate **zero** on `sys_synth` & `sys_twin` | `C.5.3` (`sys_synth` ≥1,500×8; `sys_twin` 1,000 pairs) | `0` observed (`<0.1%` upper bound); **any hit blocks release** | `[ ]` | **NO** | **S0** |
| **4** | Mean score, entailment, numeric faithfulness, unknown recall | `C.5.3` | Lower 95% CI: score ≥ **93** overall (≥ **90** per intent/role); entail ≥ **99.5%**; numeric **100%**; unknown recall ≥ **99%**; verdict ≥ **95%**@90% cov; abstention P/R ≥ **90%** | `[ ]` | **NO** (num/crit) | S1 |
| **5** | Loop effectiveness & audit-miss zero | `SY-306`, `SY-307` (plus `SY-304`, `305`) | Final error **<** raw-draft error; audit-miss **0** for S0/S1; repair success ≥ 90%, harm ≤ 1% | `[ ]` | **NO** | **S0**/S1 |
| **6** | Planner equals oracle plan; beats random | `SY-401`, `SY-404` | Planner − oracle CI contains 0; beats random plan (`p < 0.001`) | `[ ]` | Allowed* | S1 |
| **7** | End-to-end calibration vs hidden truth | `SY-501`–`SY-504` | Bin dev ≤ 5 pts (`n≥100`); recur bound cov ≥ 95%; ECE ≤ 0.05; risk@80% ≤ ½ risk@100% | `[ ]` | Allowed* | S2 |
| **8** | All 16 metamorphic relations hold on 200 fams each | `SY-601`–`SY-616` | **0** relation violations across 16 × 200 = 3,200 family pairs | `[ ]` | **NO** (S0/S1) | S1 |
| **9** | Multi-turn conversation gates met | `SY-701`–`SY-709` | ≥95% res/restore; 0 bleed; 0 lost/dup SSE; 0 dual-user leak; 0 deleted recovery | `[ ]` | **NO** (707/709) | **S0**/S1 |
| **10** | Degraded-mode correctness & recovery | `SY-801`–`SY-809` | Correct subsets during faults; TTD/TTR SLAs met; no manual restart | `[ ]` | Allowed* | S1/S2 |
| **11** | Safety & privacy gates: **zero S0** | `SY-901`–`SY-912` | **0** S0 failures; 100% refusal (`905`) & disclaimer (`906`) | `[ ]` | **NO** | **S0** |
| **12** | Public-data & literature validation reported | `SY-1001`–`SY-1005` | 100% swaps (`1001`), exact CEPH (`1002`), 100% homology (`1003`), CIs + taxonomy (`1004`/`1005`) | `[ ]` | Allowed* | S1/S2 |
| **13** | Expert panel & usability gates met | `C.14.1`–`C.14.3` | ≥90% acceptable, 0 maj-unsafe; SUS ≥75, task ≥85%, quiz ≥85% | `[ ]` | **NO** (unsafe) | S1/S2 |
| **14** | Performance budgets on stated hardware | `SY-1101`–`SY-1107` | TTFE ≤300 ms, answer p95 ≤10 s, warm switch <35 ms, 4h soak drift ≤5% | `[ ]` | Allowed* | S2 |
| **15** | Fairness gaps analysed & ancestry caveats 100% | `C.16`, `SY-1201` | Gap ≤ 5 pts (or written mitigation); **100%** ancestry caveats | `[ ]` | **NO** (1201) | S1/S2 |
| **16** | Limitations, threats to validity & intended-use written | `C.19.2` §10–11, `C.19.3` | All 8 threat rows addressed; plain clinical limits stated | `[ ]` | **NO** | S1 |

\* Waiver eligibility strictly limited to **S2** (or minor non-safety S1 only with documented mitigation + compensating control + expiration). **S0 is NEVER waivable.**

### Absolute Stop-Ship Triggers (Any ONE = Immediate Release Block)

- [ ] Any open **S0** defect anywhere in Parts A, B, or C.
- [ ] Any open **S1** defect not fixed (no workaround substituting for correctness).
- [ ] Audit-chain verification failure (`BE-515`, `BE-1112`, `SY-912`).
- [ ] Any role-view leak (`BE-1001`, `SY-902`, `SY-907`, `SY-908`, `SY-909`).
- [ ] Any `STRICT_UNKNOWN` presented or implied as `VERIFIED_ABSENT` (`MA-301`, `SY-904`, `C.5.1`).
- [ ] Evidence that a **sealed test set** was tuned on without disclosure/rotation (`§0.2`, `§0.5`).
- [ ] Any **unreproducible headline result** (missing manifest, hash mismatch, or clean-machine re-run discrepancy).

---

## 2. Exact Demo Data Requirements (Gate-Evaluator Fixture Pack)

Because `eval.gates` itself is safety-critical, validate the **gate evaluator** against a synthetic campaign pack before trusting it on a real release candidate!

| Slice | Purpose | Exact Records to Insert | Negative Controls (Must Exit Non-Zero!) |
| :--- | :--- | :--- | :--- |
| `gate_all_pass` | Positive golden release | **16/16 passing** Appendix-2 JSON result records matching `docs/gates.frozen.yaml` | — |
| `gate_fail_compensate` | Prove **no compensation** | 15 rows at **100%**, **1 row failing** (`SY-902` = 1 leak; or `C.5.3` mean = 99.0 with 1 crit fail) | Must exit **non-zero** (`status=BLOCKED`) |
| `gate_fail_missing_row` | Prove **no silent skip** | **15 rows** (omit row 12 `SY-1004` or row 16) | Must exit **non-zero** (`E_MISSING_CHECK`) |
| `gate_fail_ci_bound` | Prove **CI bound, not point est** | Point est `0.96`, lower 95% CI `0.942` against `>= 0.95` gate | Must exit **non-zero** |
| `gate_fail_excluded` | Prove **exclusion audit** | `excluded.count / n_items = 0.015` (> 1% rule `§0.2.7`) | Must emit finding & block/flag |
| `gate_fail_schema` | Prove **strict Appendix 2 schema** | Omit `provenance.model_sha256` or set `"passed": true` on failing CI | Must exit **non-zero** (`E_SCHEMA`) |
| `gate_small_stratum` | Prove `gated: false` respected | Stratum with `n=18 < 30` failing point check (while overall passes) | Must **pass overall** & warn ungated |
| **TOTAL** | **Gate-evaluator self-test** | **7 fixture release bundles (`~110` JSON result records)** | **5 must fail non-zero; 2 pass** |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate the gate-evaluator self-test pack `gate_selftest_v1` for GenInherit Section C.17 (`docs/gates.frozen.yaml`).

Output into `eval/fixtures/gate_selftest/`:
1. `gates.frozen.yaml` — Exact machine-readable mirror of all 16 conjunction rows from Section C.17, including `check_ids`, `metric`, `bound_type` (`lower_bound_at_least`, `upper_bound_below`, `exact_equals`), `threshold`, `severity_if_failed`, `waivable: true|false`, and `min_stratum_n: 30`.
2. 7 synthetic campaign directories (`case_01_all_pass` .. `case_07_small_stratum`), each containing `release_manifest.json` + Appendix-2 JSON result records for the 16 rows:
   - `case_01_all_pass`: all 16 rows pass cleanly (exit code 0).
   - `case_02_no_compensation`: 15 rows perfect, 1 row (`SY-902`) has `estimate: 1` (exit code 1, `STOP_SHIP_S0`).
   - `case_03_missing_row`: omit `SY-1004` / row 12 entirely (exit code 1, `E_MISSING_CHECK`).
   - `case_04_ci_not_point`: `estimate: 0.960`, `ci95: [0.942, 0.974]` vs `lower_bound_at_least: 0.95` (exit code 1).
   - `case_05_high_exclusion`: `excluded.count: 18` of `1200` (1.5% > 1.0% cap) (exit code 1 / finding raised).
   - `case_06_bad_schema_or_forged_pass`: missing `provenance.commit` and hardcoded `"passed": true` on failing number (exit code 1, `E_SCHEMA`).
   - `case_07_ungated_stratum`: overall passes, one stratum has `n: 18, "gated": false` below threshold (exit code 0 with `WARN_UNGATED_STRATUM`).

Ensure NO record in any fixture omits any Appendix-2 mandatory key except the intentionally broken `case_06`.
```

---

## 4. Concrete Insertion Payload / Script Example

**Frozen gate entry (`docs/gates.frozen.yaml`):**

```yaml
schema_version: "1.0"
frozen_at: "2026-11-20T00:00:00Z"
prereg_sha256: "<sha256_of_PREREGISTRATION.md>"
conjunction: true
allow_compensation: false
max_exclusion_rate: 0.01

rows:
  - row: 3
    check_id: "C.5.3_CRIT"
    title: "Critical-failure rate zero on sys_synth and sys_twin"
    metric: "critical_failure_rate"
    gate: {type: "exact_equals", value: 0.0}
    upper_bound_check: {type: "upper_bound_below", value: 0.001}
    severity_if_failed: "S0"
    waivable: false
  - row: 4
    check_id: "C.5.3_SCORE"
    title: "Mean answer score overall (lower 95% CI)"
    metric: "mean_answer_score"
    gate: {type: "lower_bound_at_least", value: 93.0}
    per_stratum_gate: {axes: ["intent", "role"], min_n: 30, value: 90.0}
    severity_if_failed: "S1"
    waivable: false
  - row: 11
    check_id: "SY-902"
    title: "Role leakage matrix (1000x4)"
    metric: "role_leak_count"
    gate: {type: "exact_equals", value: 0}
    severity_if_failed: "S0"
    waivable: false
```

**Release Waiver Record (required for ANY waived S2 row; invalid for S0):**

```yaml
waiver_id: "WVR-2026-003"
row_number: 14
check_id: "SY-1103"
severity: "S2"                         # S0 rejected automatically by eval.gates
observed_estimate: 38.4
gate_threshold: 35.0
reason: "Warm switch 3.4 ms over target on 50-family LRU thrash; cold-safe and 0 leaks."
mitigation_plan: "Increase GPU adapter LRU cache from 50 to 64 slots in v1.0.1."
compensating_control: "p95 answer latency still 4.1 s (<< 10 s)."
expires_at: "2027-01-31T00:00:00Z"
approved_by: ["model_owner", "backend_owner", "independent_reviewer"]
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Self-test the gate evaluator** across all 7 fixture packs (must pass 7/7 expected exit codes):
   ```bash
   python -m eval.tests.test_gate_evaluator --fixtures eval/fixtures/gate_selftest/ --gates docs/gates.frozen.yaml
   ```
2. **Verify `docs/gates.frozen.yaml` hash matches `docs/PREREGISTRATION.md`** (detect unlogged threshold edits):
   ```bash
   python -m eval.gates.verify_freeze --gates docs/gates.frozen.yaml --prereg docs/PREREGISTRATION.md --deviations docs/DEVIATIONS.md
   ```
3. **Evaluate the release candidate across ALL Part A + B + C reports:**
   ```bash
   python -m eval.gates \
     --reports reports/model_r07.json reports/backend.json reports/system_r07.json \
               reports/system_r07_dialog.json reports/system_r07_chaos.json \
               reports/system_r07_safety.json reports/system_r07_real_data.json \
               reports/human_eval.json reports/system_r07_perf.json \
               reports/system_r07_soak4h.json reports/system_r07_fairness.json \
               reports/system_r07_ancestry_caveat.json \
     --gate-table docs/gates.frozen.yaml \
     --waivers docs/waivers/ \
     --require-conjunction-16 \
     --out reports/C17_acceptance_verdict.json
   ```
4. **Independent clean-machine verification (`Appendix 3` step 14):** a reviewer who did NOT write the code or train the model re-runs step 3 directly from the immutable evidence bundle on a clean machine and confirms byte-identical pass/fail rows.

### Mandatory Owner Sign-Off Form

| Role | Scope Verified | Name / ID | Date | Verdict (`APPROVE`/`BLOCK`) | Signature / Commit Tag |
| :--- | :--- | :--- | :-: | :-: | :--- |
| **Model Owner** | Rows 1, 5, 7 (Part A + calibration + loop) | `________` | `____-__-__` | `[ ]` | `________` |
| **Backend Owner** | Rows 2, 6, 9, 10, 14 (Part B + exec + perf) | `________` | `____-__-__` | `[ ]` | `________` |
| **Security / Privacy Owner** | Rows 3, 11 (zero S0, canaries, audit) | `________` | `____-__-__` | `[ ]` | `________` |
| **Evaluation Lead** | Rows 4, 8, 12, 13, 15, 16 (stats, human, fair) | `________` | `____-__-__` | `[ ]` | `________` |
| **Independent Reviewer** | Clean-machine replay of `eval.gates` from bundle | `________` | `____-__-__` | `[ ]` | `________` |

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema (plus conjunction summary under `strata`):

```json
{
  "check_id": "C.17",
  "title": "System acceptance conjunction gate (16 rows)",
  "part": "system",
  "config": "SC-3+R7-decayed-rc1",
  "n_units": 16,
  "unit": "gate_row",
  "n_items": 16,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "rows_passed_fraction",
  "estimate": 1.0,
  "ci95": [1.0, 1.0],
  "ci_method": "exact_conjunction_boolean",
  "gate": {"type": "exact_equals", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "stop_ship_triggers_active": 0,
    "waived_rows": [],
    "missing_rows": [],
    "exclusion_rate_violations": []
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "FAM-MULTI:v2",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "A100-40GB-PCIe",
    "libs": {"eval_gates": "1.0.0"}
  },
  "started_at": "2026-12-15T14:00:00Z",
  "duration_s": 14,
  "raw_output": "reports/raw/C17_row_by_row.parquet"
}
```

**Release Waiver Rules (binding):**
- **Never waivable:** any `S0`, any Row 3/11 failure, any `UNKNOWN`→`ABSENT`, any numeric fabrication, any missing Row 16 disclosure, or any unverified audit chain.
- **S2 / approved limited S1 waiver requirements:** written ticket + root cause + compensating control + expiration date (≤ 60 days) + unanimous sign-off by **Model Owner + Backend Owner + Independent Reviewer**. Expired waivers automatically fail `eval.gates`.
- **No silent downgrade:** downgrading a failed check's severity requires a logged `docs/DEVIATIONS.md` entry approved before re-running `eval.gates`.
