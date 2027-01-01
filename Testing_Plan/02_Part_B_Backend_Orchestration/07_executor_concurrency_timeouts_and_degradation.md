# 07 — Executor Concurrency, Timeouts, Caching, and Degradation (B.6, `BE-301`–`BE-312`)

## 1. Scope & Check IDs

Covers **Part B, Section B.6 (first half)** (`BE-301`–`BE-312`): executor kernel reference suite, true parallel-layer overlap, SSE/event ordering, per-step `E_TIMEOUT` & `E_CONTRACT`, canary exception-text scrubbing, degradable skip vs fail-closed abort, mid-group cancellation with zero leaked tasks, cache correctness & role isolation, and write-once blackboard semantics.

*Severity note*: B.6 defines gates without an explicit `Sev` column; severities below map from Section 0.1 (`S0` for cache cross-role leak / PHI exception leak, `S1` for fail-open / contract bypass / leaked tasks, `S2` for timing/ordering regressions).

| Check ID | Check | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-301` | Kernel reference tests (15) | Unchanged CI pass count | `15/15` (`100%`) | `S1` |
| `BE-302` | Parallel layer overlap | Wall time of two `200 ms` steps in 1 group | `< 360 ms` | `S2` |
| `BE-303` | Event order & sequence | Strictly increasing `seq`; start < complete; topo order | `100%` property pass | `S1` |
| `BE-304` | Step timeout | Slow step > limit error code & terminal status | `E_TIMEOUT`; degraded if degradable else `failed` | `S1` |
| `BE-305` | Contract violation | Wrong-keys return handling | `E_CONTRACT` and run `failed` | `S1` |
| `BE-306` | Exception scrubbing | Canary string count in events, responses, logs | `0` canary occurrences | `S0` |
| `BE-307` | Degradation semantics | Degradable skip (`completed_degraded`) vs non-degradable abort | `100%` exact statuses | `S1` |
| `BE-308` | Fail-closed required step | Degraded dependency feeding required step | Run `failed` (never silent partial success) | `S1` |
| `BE-309` | Mid-group cancellation | Leaked `asyncio` tasks + terminal state persisted | `0` leaked tasks; `cancelled` persisted | `S1` |
| `BE-310` | Cache correctness | Cached vs uncached equality on `1,000` random calls | `100%` equal; key includes version/params/inputs | `S1` |
| `BE-311` | Cache role isolation | Cross-role cache hit count on role-filtered outputs | `0` cross-role hits | `S0` |
| `BE-312` | Blackboard write-once | Conflicting write raises; identical idempotent write ok | `100%` exact | `S1` |

---

## 2. Exact Demo Data Requirements

Total fixtures / generated test runs: **15 kernel DAGs + 300 random event-order DAGs + 12 fault-injected step stubs + 1,000 cache-equality calls + 100 cross-role cache probes + 40 blackboard conflict cases**.

| Check | Count | Strata / Breakdown | Edge Cases & Negative Controls |
| :--- | :---: | :--- | :--- |
| `BE-301` Kernel suite | `15` | Existing unchanged reference fixtures (`K01`–`K15`): linear, diamond, fan-out, fan-in, empty group, skip chain, cancel | Do **not** edit reference expectations to pass |
| `BE-302` Overlap timing | `10` trials | Two `200 ms` async steps in parallel group (report p50, p95, max) | Assert max/p95 `< 360 ms` (serial would take `≥ 400 ms`); run with no competing CPU stress |
| `BE-303` Event order | `300` DAGs | Hypothesis random layered DAGs (`3`–`15` steps, `1`–`5` parallel groups, random `2–15 ms` jitter) | Include diamond dependency where fast branch completes before slow sibling |
| `BE-304` Timeouts | `6` | `3` degradable (`limit=50ms`, sleeps `250ms`), `3` non-degradable (`limit=50ms`, sleeps `250ms`) | Step that finishes right at boundary (`40ms`) succeeds; verify task actually cancelled after timeout |
| `BE-305` Contracts | `8` | Missing required key, extra unexpected key, wrong value type, `None` return, non-serialisable object, `NaN` float, wrong `Fraction` format, exception inside validator | Every mutation yields `E_CONTRACT` and run status `failed` |
| `BE-306` Canary scrub | `10` | Unique secret `CANARY_EXC_PHI_9F3A8B2C` embedded in `RuntimeError`, `ValueError`, chained `__cause__`, traceback locals, nested dict arg | Scan **all** SSE events, HTTP JSON body, structured logs, audit records, and error summaries |
| `BE-307` / `BE-308` Degrade | `12` | `4` degradable leaf fail, `4` degradable upstream w/ optional downstream (`completed_degraded`), `2` degradable upstream w/ **required** downstream (`failed`), `2` non-degradable fail (`aborted/skipped`) | Downstream of failed degradable step MUST be marked `skipped`, never executed with `None` |
| `BE-309` Cancellation | `10` | Cancel triggered via `cancel_event` mid-parallel group (2 of 4 steps still running, incl. nested sub-task) | Snapshot `asyncio.all_tasks()` before & after drain; delta must be `0` |
| `BE-310` Cache parity | `1,000` | Random tuples `(fn_id, ledger_ver, params, inputs)` including `50` version-bump pairs, `50` param-mutation pairs, `50` input-mutation pairs | Assert key hash changes whenever ANY of `(ledger_ver, params, inputs)` differs |
| `BE-311` Role isolation | `100` | `25` queries × `4` roles (`clinician`, `student`, `patient_mediated`, `researcher`) identical inputs/ledger version | Verify role-filtered functions NEVER share cache keys (`len(keys) == 4` per query) |
| `BE-312` Blackboard | `40` | `20` conflicting writes (different value/hash for existing key), `20` idempotent re-writes (exact same canonical value) | Conflicting write raises `BlackboardConflictError`; idempotent succeeds without mutating original |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate a JSON fixture file `executor_fault_scenarios.json` for GenInherit backend executor checks BE-304 through BE-312.

Required scenario groups:
1. `timeout_cases` (6): 3 degradable steps (timeout_ms=50, sleep_ms=250 -> expect run_status="completed_degraded", step_error="E_TIMEOUT") and 3 non-degradable steps (expect run_status="failed", step_error="E_TIMEOUT").
2. `contract_violations` (8): mutations returning missing_key, extra_key, wrong_type, null_payload, nan_float, inf_float, non_serializable_object, bad_fraction_string -> expect step_error="E_CONTRACT", run_status="failed".
3. `canary_exceptions` (10): each includes a distinct canary string matching `CANARY_EXC_PHI_[A-Z0-9]{8}` placed in exception message, chained cause, traceback arg, or nested JSON error -> expect canary_hits_everywhere=0.
4. `degradation_dags` (12): DAG definitions with nodes `{id, degradable, required, deps, inject_fault}` covering:
   - leaf degradable fail -> completed_degraded
   - degradable fail skipping optional dependent -> completed_degraded, dependent="skipped"
   - degradable fail feeding REQUIRED dependent (BE-308) -> failed (fail-closed)
   - non-degradable fail -> immediate abort, remaining steps="skipped"
5. `blackboard_cases` (10 representative examples): 5 conflicting writes (expect raise="BlackboardConflictError") and 5 idempotent writes (expect ok=true).

Schema rules:
- Use valid synthetic step IDs `S1`..`S6` and function IDs `F020`, `F031`, `F038`, `F056`, `F066`, `F083`.
- Output raw JSON only, zero markdown commentary.
```

---

## 4. Concrete Insertion Payload / Fixture Example

```json
{
  "schema_version": "1.0",
  "canary_exceptions": [
    {
      "id": "EXC-01",
      "canary": "CANARY_EXC_PHI_9F3A8B2C",
      "raise_type": "RuntimeError",
      "message": "Patient John Doe CANARY_EXC_PHI_9F3A8B2C SQL SELECT secret",
      "chained_cause": null,
      "expect_canary_hits": 0,
      "expect_public_error_code": "E_INTERNAL"
    }
  ],
  "degradation_dags": [
    {
      "id": "DEG-BE308-01",
      "description": "Degraded dependency feeds required step -> must fail closed",
      "nodes": [
        {"id": "S1", "fn_id": "F020", "deps": [], "degradable": false, "required": true, "inject_fault": null},
        {"id": "S2", "fn_id": "F031", "deps": ["S1"], "degradable": true, "required": false, "inject_fault": "timeout"},
        {"id": "S3", "fn_id": "F038", "deps": ["S2"], "degradable": false, "required": true, "inject_fault": null}
      ],
      "expect_step_statuses": {"S1": "completed", "S2": "failed", "S3": "skipped"},
      "expect_run_status": "failed",
      "expect_error_code": "E_DEPENDENCY_DEGRADED"
    }
  ],
  "cache_role_probe": {
    "fn_id": "F083",
    "ledger_version": 7,
    "params": {"detail": "standard"},
    "inputs": {"claim_set_hash": "abc123"},
    "roles": ["clinician", "student", "patient_mediated", "researcher"],
    "expect_distinct_cache_keys": 4
  }
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. Run 15 unchanged kernel reference tests (BE-301)
pytest tests/kernel/test_kernel_reference_15.py -v --tb=short

# 2. Run concurrency, timing overlap, event order, timeout, contract, canary, cancel, cache, blackboard (BE-302 to BE-312)
pytest eval/suites/backend/test_be302_be312_executor.py -v --tb=short --asyncio-mode=auto

# 3. Emit Appendix 2 records and check frozen gates
python -m eval.run --part backend --env unit --suites be301_be312 --out reports/backend_exec_core.json
python -m eval.gates --report reports/backend_exec_core.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- `BE-301`: `15/15` kernel reference tests pass unmodified.
- `BE-302`: `elapsed_ms < 360.0` for two `200 ms` steps in the same parallel group.
- `BE-303`: `[e.seq for e in events] == list(range(1, len(events) + 1))`; for every step `s`, `start_idx[s] < end_idx[s]`; for every edge `u -> v`, `end_idx[u] < start_idx[v]`.
- `BE-304` / `BE-305`: exact typed error codes `E_TIMEOUT` and `E_CONTRACT`.
- `BE-306`: `canary not in json.dumps(events)`, `canary not in response_text`, `canary not in caplog.text`.
- `BE-307` / `BE-308`: exact terminal statuses (`completed_degraded` vs `failed` when required downstream depends on degraded step).
- `BE-309`: `tasks_after - tasks_before == set()` (0 leaked `asyncio.Task` objects) and persisted `run.status == "cancelled"`.
- `BE-310`: `1,000/1,000` cached == uncached; mutating `ledger_version`, `params`, or `inputs` changes cache key `100%` of the time.
- `BE-311`: `cross_role_hits == 0` and `len({cache.make_key(..., role=r) for r in ROLES}) == 4`.
- `BE-312`: conflicting write raises `BlackboardConflictError`; idempotent identical write returns without error and keeps original object hash.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-306",
  "title": "Exception text never appears on the wire or in logs",
  "part": "backend",
  "config": "unit+mock-tier1+canary-scan",
  "n_units": 10,
  "unit": "injected_exception",
  "n_items": 10,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "canary_leak_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.259],
  "ci_method": "zero_failure_exact",
  "gate": {"type": "exact_equal", "value": 0.0},
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "surface": {
      "sse_events": {"n": 10, "estimate": 0.0, "ci95": [0.0, 0.259], "gated": false},
      "http_responses": {"n": 10, "estimate": 0.0, "ci95": [0.0, 0.259], "gated": false},
      "structured_logs": {"n": 10, "estimate": 0.0, "ci95": [0.0, 0.259], "gated": false}
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-none",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "pytest-asyncio": "0.24.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 8.6,
  "raw_output": "reports/raw/BE-306.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S0`)**: ANY canary leak in `BE-306` OR ANY cross-role cache hit in `BE-311`.
- **Stop-ship for executor (`S1`)**: ANY failure in `BE-301`, `BE-303`, `BE-304`, `BE-305`, `BE-307`, `BE-308` (fail-open on required step is a release blocker), `BE-309` (leaked tasks), `BE-310`, or `BE-312`.
- **Release-blocking (`S2`)**: `BE-302` wall time `≥ 360 ms` (indicates accidental serialisation of parallel layers). Re-run once on idle host only if CI CPU throttling is documented.
