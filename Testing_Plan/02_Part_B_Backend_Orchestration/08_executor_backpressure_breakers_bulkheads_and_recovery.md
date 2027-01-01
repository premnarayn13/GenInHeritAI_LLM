# 08 — Executor Backpressure, Breakers, Bulkheads, and Recovery (B.6, `BE-313`–`BE-320`)

## 1. Scope & Check IDs

Covers **Part B, Section B.6 (second half)** (`BE-313`–`BE-320`): global admission control & backpressure (`32` running + `256` queued), per-user run/SSE caps, `60 s` run budget (`E_BUDGET`), graceful shutdown, startup orphan reconciliation, circuit breaker (`5` failures/`60 s`, `30 s` half-open), model bulkhead (`cap = 4`), and worker-pool crash recovery on `F027`.

*Severity note*: B.6 defines gates without an explicit `Sev` column; severities below map from Section 0.1 (`S1` for lost audit/corrupt run state/model-only fallback/unbounded memory, `S2` for tuning/limit regressions).

| Check ID | Check | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-313` | Backpressure (`300` submits) | Admitted (`32` running + `256` queued) vs `429` rejections | `288` admitted, `12` get `429` + `Retry-After`; `0` unbounded growth | `S1` |
| `BE-314` | Per-user concurrency limits | 4th concurrent run & 7th concurrent SSE stream | Rejected with typed errors (`429`/`E_USER_LIMIT`) | `S2` |
| `BE-315` | Run budget (`60 s`) | Slow plan exceeding `60 s` budget | `E_BUDGET` event emitted + terminal state persisted | `S1` |
| `BE-316` | Graceful shutdown | Drain/interrupt under load + audit durability | In-flight finish OR `failed(E_INTERRUPTED)`; pools closed; `0` lost audit | `S1` |
| `BE-317` | Startup orphan reconciliation | Orphan runs after abrupt process kill + restart | `100%` reconciled to `failed(E_INTERRUPTED)` with event | `S1` |
| `BE-318` | Circuit breaker (fake clock) | `5` fails/`60 s` → `OPEN`; `30 s` → `HALF_OPEN`; probe → `CLOSED` | `100%` exact state transitions | `S1` |
| `BE-319` | Model bulkhead (`cap = 4`) | Peak concurrent model calls under burst | `max_in_flight <= 4` strictly; 5th waits or fails per policy | `S1` |
| `BE-320` | Process-pool crash (`F027`) | Worker `SIGKILL`/terminate mid-`F027` | `E_TIER1` for crashed run; pool recovers; sibling runs unaffected | `S1` |

---

## 2. Exact Demo Data Requirements

Total load/fault profiles required: **300 concurrent submissions + 20 per-user limit scenarios + 3 slow-budget plans + 4 shutdown/orphan kill scenarios + 18 circuit-breaker clock sequences + 16 bulkhead burst calls + 6 worker-crash scenarios**.

| Check | Exact Count | Parameters / Breakdown | Edge Cases & Negative Controls |
| :--- | :---: | :--- | :--- |
| `BE-313` Backpressure | `300` submits | Gate held open on `32` running workers; queue depth cap `256`; barrier released after all 300 responses recorded | Verify `Retry-After` header is positive integer on all `12` HTTP `429` responses; verify releasing slots drains queue down to `0` |
| `BE-314` Per-user limits | `2` users × (`5` runs + `8` SSE) | User A submits 5 runs (runs 1–3 admitted, 4–5 rejected) and opens 8 SSE streams (1–6 admitted, 7–8 rejected) | **Negative control**: User B's quota is unaffected by User A hitting caps |
| `BE-315` Run budget | `3` plans | Plan sleeps via fake clock to `t=59.9s` (completes ok), `t=60.0s` (`E_BUDGET`), `t=60.5s` (`E_BUDGET` mid-group) | Verify remaining steps are marked `skipped` and wall budget is injected (never real 60 s sleep in unit CI) |
| `BE-316` Graceful shutdown | `2` scenarios | (a) `10` fast runs (`50 ms`) finish during grace window; (b) `5` stuck runs (`30 s`) become `failed(E_INTERRUPTED)` at grace expiry | Verify `audit_chain.verify()` passes and zero orphan worker subprocesses remain |
| `BE-317` Orphan reconcile | `4` orphan DB rows | Seed `2` runs in `running`, `1` in `queued`, `1` in `awaiting_clarification` (not expired) + `1` completed control | Restart app: ONLY `running`/`queued` transition to `failed(E_INTERRUPTED)` + event appended; `completed` & valid `awaiting_clarification` untouched |
| `BE-318` Circuit breaker | `18` timed steps | Injected clock: `4` fails in `59s` (stays `CLOSED`), `5th` fail at `59.5s` (`OPEN`), fail outside window (`4` at `0s`, `1` at `61s` → stays `CLOSED`), `+29s` still `OPEN`, `+30s` `HALF_OPEN`, probe fails → back to `OPEN`, `+30s` probe succeeds → `CLOSED` | Also confirm `OPEN` breaker short-circuits immediately without invoking downstream mock |
| `BE-319` Bulkhead | `16` concurrent calls | Mock model holds semaphore for `100 ms`; track atomic `in_flight` & `peak_in_flight` | Test both `wait` policy (all succeed, `peak == 4`) and `fail_fast` policy (calls `> 4` get `E_BULKHEAD`, `peak == 4`) |
| `BE-320` Worker crash | `6` concurrent runs | `2` runs execute `F027` on worker PID killed via `os.kill(pid, SIGTERM/SIGKILL)` (Windows: `proc.terminate()`); `4` runs execute normal `F027` on surviving/respawned workers | Crashed runs emit `E_TIER1` (fail closed, **no** model-only substitution); pool accepts fresh `F027` run after recovery |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate a JSON configuration file `executor_resilience_matrix.json` driving GenInherit backend checks BE-313 through BE-320.

Include these exact keys and values:
1. `backpressure`: `{"total_submits": 300, "max_running": 32, "max_queue": 256, "expect_admitted": 288, "expect_429": 12, "require_retry_after_header": true}`.
2. `per_user_limits`: `{"max_concurrent_runs": 3, "attempt_runs": 5, "expect_run_ok": 3, "expect_run_rejected": 2, "max_concurrent_sse": 6, "attempt_sse": 8, "expect_sse_ok": 6, "expect_sse_rejected": 2, "second_user_isolated": true}`.
3. `run_budget`: 3 scenarios (`elapsed_s`: 59.9 -> completed, 60.0 -> failed/E_BUDGET, 60.5 -> failed/E_BUDGET).
4. `orphan_reconcile_rows`: 5 DB run rows (`running`, `running`, `queued`, `awaiting_clarification`, `completed`) with `expect_after_restart` status and `expect_interrupted_event` boolean.
5. `circuit_breaker_traces`: 3 complete event sequences using integer `t_s`:
   - `CB-OPEN-RECOVER`: 5 fails inside 60s -> OPEN -> t+29s OPEN -> t+30s HALF_OPEN -> success -> CLOSED.
   - `CB-WINDOW-EXPIRE`: 4 fails at t=0..20, 1 fail at t=61 -> stays CLOSED.
   - `CB-HALFOPEN-REOPEN`: OPEN -> t+30s HALF_OPEN -> probe fail -> OPEN again.
6. `bulkhead`: `{"cap": 4, "concurrent_calls": 16, "hold_ms": 100, "policies": ["wait", "fail_fast"]}`.
7. `worker_crash`: `{"target_fn": "F027", "total_runs": 6, "kill_count": 2, "expect_crashed_error": "E_TIER1", "expect_survivors_completed": 4, "expect_recovery_probe_ok": true}`.

Output raw JSON only. No prose.
```

---

## 4. Concrete Insertion Payload / Fixture Example

```json
{
  "schema_version": "1.0",
  "orphan_reconcile_rows": [
    {"run_id": "RUN-ORPH-1", "status_before": "running", "family_id": "FAM-1", "expect_after": "failed", "expect_error": "E_INTERRUPTED", "expect_event": true},
    {"run_id": "RUN-ORPH-2", "status_before": "running", "family_id": "FAM-2", "expect_after": "failed", "expect_error": "E_INTERRUPTED", "expect_event": true},
    {"run_id": "RUN-ORPH-3", "status_before": "queued", "family_id": "FAM-1", "expect_after": "failed", "expect_error": "E_INTERRUPTED", "expect_event": true},
    {"run_id": "RUN-ORPH-4", "status_before": "awaiting_clarification", "family_id": "FAM-3", "expect_after": "awaiting_clarification", "expect_error": null, "expect_event": false},
    {"run_id": "RUN-ORPH-5", "status_before": "completed", "family_id": "FAM-1", "expect_after": "completed", "expect_error": null, "expect_event": false}
  ],
  "circuit_breaker_traces": [
    {
      "trace_id": "CB-OPEN-RECOVER",
      "failure_threshold": 5,
      "window_s": 60,
      "reset_timeout_s": 30,
      "events": [
        {"t_s": 0, "outcome": "fail", "expect_state": "CLOSED"},
        {"t_s": 10, "outcome": "fail", "expect_state": "CLOSED"},
        {"t_s": 20, "outcome": "fail", "expect_state": "CLOSED"},
        {"t_s": 30, "outcome": "fail", "expect_state": "CLOSED"},
        {"t_s": 59, "outcome": "fail", "expect_state": "OPEN"},
        {"t_s": 88, "outcome": "call_blocked", "expect_state": "OPEN"},
        {"t_s": 89, "outcome": "probe_ok", "expect_state": "CLOSED"}
      ]
    }
  ]
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. Backpressure, per-user limits, budget, breaker, bulkhead (unit/integration w/ fake clock)
pytest eval/suites/backend/test_be313_be315_be318_be319_resilience.py -v --tb=short --asyncio-mode=auto

# 2. Shutdown drain, startup orphan reconciliation (SQLite + PostgreSQL CI container)
pytest eval/suites/backend/test_be316_be317_lifecycle.py -v --tb=short --env integration

# 3. Real worker subprocess kill & recovery on F027 (BE-320)
pytest eval/suites/backend/test_be320_worker_crash.py -v --tb=short

# 4. Aggregate runner & gate evaluation
python -m eval.run --part backend --env integration --suites be313_be320 --out reports/backend_exec_resilience.json
python -m eval.gates --report reports/backend_exec_resilience.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- `BE-313`: `admitted == 288`, `rejected_429 == 12`, `all(int(r.headers["Retry-After"]) >= 1 for r in rejected)`, `peak_queue <= 256`, `peak_running <= 32`.
- `BE-314`: User A run #4 and SSE #7 rejected with typed error codes; User B run #1 and SSE #1 succeed (`200/202`).
- `BE-315`: `budget_event.error_code == "E_BUDGET"` and `run.status == "failed"` when elapsed `>= 60.0s`.
- `BE-316`: `all(r.status in {"completed", "failed"} for r in inflight)`, `all(r.error_code == "E_INTERRUPTED" for r in failed_inflight)`, `audit_chain.verify() is True`.
- `BE-317`: exact reconciliation of `RUN-ORPH-1..3` → `failed(E_INTERRUPTED)` with appended event; `RUN-ORPH-4..5` unchanged.
- `BE-318`: exact match on all 3 state-machine traces (`CLOSED → OPEN → HALF_OPEN → CLOSED/OPEN`).
- `BE-319`: `peak_in_flight <= 4` strictly across all 16 concurrent calls in both policies.
- `BE-320`: crashed runs end with `E_TIER1` (never fall back to model-only!), surviving 4 runs complete, subsequent fresh `F027` run succeeds cleanly.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-313",
  "title": "Backpressure under 300 concurrent submissions (32 running + 256 queued)",
  "part": "backend",
  "config": "integration+sqlite+bound-32-256",
  "n_units": 300,
  "unit": "submission",
  "n_items": 300,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "exact_admission_and_429_compliance",
  "estimate": 1.0,
  "ci95": [0.987, 1.0],
  "ci_method": "wilson_interval",
  "gate": {"type": "exact_equal", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "outcome": {
      "admitted": {"n": 288, "estimate": 1.0, "ci95": [0.987, 1.0], "gated": true},
      "rejected_429_with_retry_after": {"n": 12, "estimate": 1.0, "ci95": [0.758, 1.0], "gated": false}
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
  "duration_s": 14.5,
  "raw_output": "reports/raw/BE-313.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S1`)**: unbounded queue/memory growth (`BE-313`), missing `E_BUDGET` (`BE-315`), lost audit records on shutdown (`BE-316`), un-reconciled orphan runs (`BE-317`), broken breaker state transitions (`BE-318`), `peak_in_flight > 4` (`BE-319`), or model-only substitution / poisoned pool after `F027` crash (`BE-320`).
- **Release-blocking (`S2`)**: per-user limits failing to isolate or emit typed errors (`BE-314`).
- **Platform note (Windows)**: `BE-320` uses `Process.terminate()` rather than POSIX `SIGKILL`; verify CI Linux container also runs true `SIGKILL` to prove OS-level abrupt kill recovery.
