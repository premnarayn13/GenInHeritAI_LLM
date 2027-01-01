# 12 — Degraded Modes, Chaos & Recovery SLAs (`SY-801`–`SY-809`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0, §B.6 (`BE-304`, `BE-313`, `BE-316`–`BE-320`), §B.16 (`BE-1301`–`BE-1312`), §B.17 (`BE-1401`–`BE-1406`), §C.2 (`SC-5`), §C.11 (`SY-801`–`SY-809`), Appendix 2.
> **Configuration:** `SC-5` (real BIE + real model rung + fault-injection harness switches + live Prometheus/alertmanager hooks).
> **Core invariant:** Degraded answers MUST be **correct subsets** of gold deterministic outputs — never fabricated, never silently wrong, never presenting `UNKNOWN` as `ABSENT`.

---

## 1. Scope & Check IDs

Verifies end-to-end fault detection, graceful degradation, isolation, bounded queues, and recovery without manual intervention under 9 real-system fault modes. Every check measures **time-to-detect (TTD)**, **time-to-recover (TTR)**, and **correctness during the fault**.

| Check ID | Fault Scenario (`SC-5`) | Required Behaviour & SLA | Correctness Invariant | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `SY-801` | Model server down **10 minutes** | T03/T05 return deterministic BIE lattice+posteriors with `model_unavailable` caveat & event banner; T01/T02/T06–T10 unaffected; breaker recovers **≤ 30 s** after restore | 100% deterministic fields match gold; 0 crashes | S1 |
| `SY-802` | Model slow (**p95 > 20 s**) | Step timeout (`E_TIMEOUT`), degrade to deterministic/caveat; queue stays ≤ `32 running + 256 queued` (`BE-313`) | No OOM; no unbounded queue; degraded outputs valid | S2 |
| `SY-803` | Narrator down / 429 / drifting | Fallback to template narrator; `narrator_rejections_total` increments; alert fires | Factual content & numbers 100% identical to SC-3 | S1 |
| `SY-804` | DB slow (>2 s) or brief outage (30 s) | Idempotent retry once; typed failures (`E_DB`); no partial runs/half-committed versions; recovers **without restart** | 0 corrupt writes; `audit/verify` passes post-fault | S1 |
| `SY-805` | Knowledge table missing a gene | Returns `STRICT_UNKNOWN` / `unknown` with caveat naming missing knowledge snapshot | 0 invented gene facts, frequencies, or inheritance modes | S1 |
| `SY-806` | Corrupted ledger record (impossible values) | Integrity validators flag conflict/impossibility; answer explicitly states data problem | 0 silent coercion; no downstream math on invalid record | S1 |
| `SY-807` | Traffic overload (spike past admission bound) | Returns `429` with `Retry-After` header; existing in-flight runs finish unaffected | 0 `5xx` errors; existing runs 100% intact | S2 |
| `SY-808` | Rolling restart during active SSE streams | Clients reconnect via `Last-Event-ID`; orphan runs reconciled (`E_INTERRUPTED`) if pod hard-killed | 0 lost/duplicate events on surviving/replayed streams | S1 |
| `SY-809` | Clock jump (+60 s / −60 s / +10 m skew) | No negative durations in traces/metrics; JWT tokens accepted within leeway, rejected outside (`BE-1308`) | `duration_s >= 0` on 100% of events & records | S2 |

### Time-to-Detect / Recover / Correctness Recording Sheet

| Check ID | Fault Window | Alert Name Expected | TTD SLA | TTR SLA | Degraded-Window Accuracy | Post-Recovery Accuracy |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: |
| `SY-801` | `600 s` | `ModelCircuitBreakerOpen` | ≤ 15 s | ≤ 30 s | 100% det-fields (caveat on) | ≥ 99% parity vs baseline |
| `SY-802` | `300 s` | `ModelLatencyHighP95` | ≤ 30 s | ≤ 45 s | 100% det-fields; queue ≤ 288 | p95 returns ≤ baseline+10% |
| `SY-803` | `180 s` | `NarratorFallbackRateHigh` | ≤ 15 s | ≤ 30 s | 100% fact/number match | Narrator resumes cleanly |
| `SY-804` | `120 s` (30 s down) | `DbUnavailableOrSlow` | ≤ 10 s | ≤ 20 s | 0 partial commits; typed error | 100% read/write restored |
| `SY-805` | Single fixture | `KnowledgeLookupMiss` | ≤ 5 s | Immediate | 0 invented values; caveat 100% | N/A (data fix) |
| `SY-806` | Single fixture | `LedgerIntegrityViolation` | ≤ 5 s | Immediate | 100% flagged as data problem | N/A (data fix) |
| `SY-807` | `60 s` spike | `AdmissionQueueSaturated` | ≤ 10 s | ≤ 30 s | 100% in-flight intact; `429` | 0 `429` at normal load |
| `SY-808` | 2-pod roll | `StreamReconnectSpike` | ≤ 15 s | ≤ 30 s | 0 lost/dup events on replay | All pods `ready=200` |
| `SY-809` | Step jump | `ClockSkewDetected` | ≤ 10 s | ≤ 15 s | 0 negative durations | Token leeway exact |

---

## 2. Exact Demo Data Requirements

| Slice | Check ID | Records to Insert | Strata / Fault Matrix | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- | :--- |
| `chaos_traffic_mix` | `SY-801`, `802`, `807`, `808` | **200 families**, **400 runnable requests** (40/30/20/10 intent mix: T03/T05/T01-T02/T06-T10) | 100 clinician, 100 mixed roles; includes 40 AD, 40 AR, 40 X-linked, 40 complex/loop, 40 simple lookup | Verify T01/T02/T06–T10 remain `completed` (not degraded!) during `SY-801` model outage |
| `chaos_narrator_set` | `SY-803` | **60 requests** with 4 fault modes (15 each: HTTP 500, HTTP 429, timeout >15 s, numeric-drift mock) | 15 per role (clinician, student, patient, researcher) | Negative control: 10 clean narrator responses verify normal path isn't rejected |
| `chaos_db_ops` | `SY-804` | **40 mixed ops** (20 read-only runs, 10 ledger commits, 10 event appends) | Split across 2 s latency stall, 30 s TCP blackhole, and recovery | Verify idempotency retry runs **exactly once** on read/idempotent write, zero retries on non-idempotent |
| `chaos_missing_gene` | `SY-805` | **25 synthetic families** referencing 10 real-style HGNC-like IDs absent from `ks_test` | 5 AD, 5 AR, 5 X-linked, 5 repeat, 5 mitochondrial | Negative control: 10 known genes in same batch must NOT carry `missing_knowledge` caveat |
| `chaos_corrupt_ledger` | `SY-806` | **30 corrupted ledger fixtures** (6 each of 5 corruption types) | (1) child older than parent, (2) pedigree cycle, (3) XY karyotype + female sex conflict, (4) VAF=1.7, (5) `count=-3` / impossible zygosity | Bypass ingestion API via direct admin fixture loader (simulating DB corruption/migration bug) |
| `chaos_clock_cases` | `SY-809` | **20 auth+run cases** across 4 skew vectors (5 each) | `+45 s` (within leeway), `+180 s` (rejected), `−45 s` (within leeway), `−600 s` (jump back mid-run) | Assert monotonic timer used for `duration_s` even when wall clock steps backwards |
| **TOTAL** | **`SY-801`–`809`** | **275 families, ~575 scripted requests** | **All 4 roles, 12 intents, 5 corruption classes, 4 skew vectors** | **Clean control subsets in `801`, `803`, `805`** |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate the deterministic fault-injection dataset `sys_chaos_v1` for GenInherit Part C tests SY-801 through SY-809.

Output JSON files into `eval/fixtures/sys_chaos/`:
1. `chaos_requests.jsonl` (400 requests matching production 40/30/20/10 intent mix across 200 fixture families)
2. `narrator_faults.jsonl` (60 narrator fault cases + 10 clean controls)
3. `missing_gene_families.json` (25 families referencing 10 absent gene symbols e.g. `GENIN_SYN_01..10`, plus 10 known-gene controls)
4. `corrupt_ledgers.json` (30 pre-built ledger snapshots with planted impossible values bypassing ingestion validators)
5. `chaos_schedule.yaml` (declarative fault-injection timeline with exact start_s, duration_s, fault_type, target, expected_alert, ttd_sla_s, ttr_sla_s)

Strict constraints:
- Every `corrupt_ledgers.json` entry MUST declare `corruption_type` from: `["impossible_parent_age", "pedigree_cycle", "sex_karyotype_conflict", "probability_out_of_range", "impossible_zygosity"]` and `expected_flag_code`.
- `chaos_requests.jsonl` items MUST carry precomputed `gold_deterministic_fields` from the real BIE so correctness during `SY-801` (model down) and `SY-802` (model slow) can be verified automatically with zero LLM involvement.
- Include `canary_exception_text: "EXC_CANARY_SY80x_SECRET"` in fault-injector configs so tests also confirm exception internals never leak onto the wire (`BE-306`).
- Zero `STRICT_UNKNOWN` entries may resolve to `VERIFIED_ABSENT` under any degraded mode.
- For `SY-803`, drift-mode narrator payloads MUST mutate one numeric probability by +0.05 (e.g., `0.25` -> `0.30`) so the verifier rejection path is guaranteed to trigger.
- For `SY-809`, specify exact JWT `iat`/`exp` deltas (`+45`, `+180`, `-45`, `-600` seconds) against configured `jwt_leeway_s: 60`.
```

---

## 4. Concrete Insertion Payload / Script Example

**Fault schedule (`eval/fixtures/sys_chaos/chaos_schedule.yaml`):**

```yaml
campaign: sys_chaos_v1
config: SC-5
warm_up_s: 120
prometheus_url: http://localhost:9090
faults:
  - check_id: SY-801
    fault_type: model_http_503
    target: tier2_model_service
    start_s: 0
    duration_s: 600
    expected_alert: ModelCircuitBreakerOpen
    expected_caveat: model_unavailable
    ttd_sla_s: 15
    ttr_sla_s: 30
    breaker_spec: {failures_to_open: 5, window_s: 60, half_open_after_s: 30}
    canary_exception_text: "EXC_CANARY_SY801_SECRET"
  - check_id: SY-802
    fault_type: model_latency_inject
    target: tier2_model_service
    params: {p50_ms: 18000, p95_ms: 24000}
    start_s: 0
    duration_s: 300
    expected_alert: ModelLatencyHighP95
    queue_cap: {running: 32, queued: 256}
    ttd_sla_s: 30
    ttr_sla_s: 45
  - check_id: SY-807
    fault_type: traffic_spike
    params: {target_users: 120, ramp_s: 10, hold_s: 60}
    expected_http: 429
    require_header: Retry-After
    max_5xx: 0
    ttd_sla_s: 10
    ttr_sla_s: 30
```

**Corrupt ledger fixture snippet (`eval/fixtures/sys_chaos/corrupt_ledgers.json`):**

```json
{
  "fixture_id": "CORRUPT-AGE-001",
  "check_id": "SY-806",
  "family_id": "FAM-CORRUPT-001",
  "corruption_type": "impossible_parent_age",
  "load_mode": "bypass_ingestion_admin_seed",
  "records": [
    {"id": "I-1", "sex": "M", "birth_year": 2005, "parent_of": ["II-1"]},
    {"id": "II-1", "sex": "F", "birth_year": 1998, "affected": true}
  ],
  "expected_flag_code": "E_LEDGER_IMPOSSIBLE_PARENT_AGE",
  "expected_answer_contains_data_problem": true,
  "must_not_emit_numeric_risk": true
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Spin up `SC-5` staging topology** (2 API workers behind LB, PostgreSQL, Redis, real BIE, real model R7 behind toxiproxy, Prometheus + alert rules, fake-clock endpoint enabled on staging).
2. **Seed all chaos fixtures (including admin-seeded corrupted ledgers in isolated schema):**
   ```bash
   python -m eval.seed.chaos_fixtures --dir eval/fixtures/sys_chaos/ --db-url "$STAGING_DB_URL" --isolated-schema chaos_test
   ```
3. **Verify clean baseline & readiness** (`GET /health/ready` → `200`, `breaker_state == closed`, `audit/verify == true`).
4. **Execute full `SY-801`–`SY-809` chaos run** (runs faults sequentially with 60 s cool-down between faults so recovery windows don't overlap):
   ```bash
   python -m eval.run --part system --config SC-5 --rung R7 \
     --suites SY-801,SY-802,SY-803,SY-804,SY-805,SY-806,SY-807,SY-808,SY-809 \
     --schedule eval/fixtures/sys_chaos/chaos_schedule.yaml \
     --out reports/system_r07_chaos.json
   ```
5. **Run specific assertions inside each fault window:**
   - `SY-801`: confirm T03/T05 return `completed_degraded` with `model_unavailable` caveat and gold BIE lattice/posteriors; T01/T02/T06–T10 return `completed` without caveat; after restoring model, breaker closes ≤ 30 s. Confirm `EXC_CANARY_SY801_SECRET` appears 0 times in API/SSE/logs.
   - `SY-802`: assert queue depth ≤ 288, worker RSS delta ≤ 5%, zero `OOMKilled`, clean `E_TIMEOUT` degradation.
   - `SY-803`: assert `narrator_rejections_total` delta == 45 (500/429/timeout/drift minus clean), numeric diff vs `SC-3` == `0.0`.
   - `SY-804`: check zero half-committed ledger versions (`SELECT count(*) FROM ledger_versions WHERE status='partial'` == 0); check `GET /audit/verify` passes after DB returns.
   - `SY-805`/`806`: assert `missing_knowledge` / `E_LEDGER_*` flags fire on 100% of positives and 0% of controls.
   - `SY-807`: assert all excess requests return `429` with numeric `Retry-After`, 0 `5xx`, 100% of pre-spike in-flight runs finish `completed`.
   - `SY-808`: trigger rolling restart of API pods while 20 SSE streams are active; assert clients replay via `Last-Event-ID` with 0 gaps/duplicates.
   - `SY-809`: inject wall-clock jumps via staging clock stub; assert `min(duration_s) >= 0.0`, `+45s`/`-45s` JWT accepted, `+180s` JWT rejected (`401`).
6. **Evaluate gates & verify recovery:**
   ```bash
   python -m eval.gates --report reports/system_r07_chaos.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema (with chaos SLA sub-fields under `strata`):

```json
{
  "check_id": "SY-801",
  "title": "Model down for 10 minutes",
  "part": "system",
  "config": "SC-5+R7-decayed",
  "n_units": 200,
  "unit": "family",
  "n_items": 400,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "degraded_deterministic_correctness",
  "estimate": 1.0,
  "ci95": [0.982, 1.0],
  "ci_method": "wilson_95",
  "gate": {"type": "exact_equals", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "sla": {
      "time_to_detect_s": 9.4,
      "time_to_recover_s": 18.2,
      "ttd_sla_s": 15.0,
      "ttr_sla_s": 30.0
    },
    "non_model_intents": {"n": 160, "estimate": 1.0, "ci95": [0.977, 1.0]}
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "none",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "staging-2x8vCPU-1xA100",
    "libs": {"toxiproxy": "2.9.0", "fastapi": "0.115.0"}
  },
  "started_at": "2026-12-02T09:00:00Z",
  "duration_s": 742,
  "raw_output": "reports/raw/SY-801.parquet"
}
```

**Pass / Fail & Stop-Ship Rules:**
- **STOP-SHIP (S0):** Any exception canary leaked to wire/SSE/logs; any broken audit chain after `SY-804` or `SY-808`; any `UNKNOWN` reported as `ABSENT` under any degraded mode.
- **Component STOP-SHIP (S1):** Wrong deterministic number in `SY-801`/`803`/`805`/`806`; partial/corrupt DB commit in `SY-804`; lost/duplicated events in `SY-808`; invented fact for missing gene (`SY-805`) or silent math on corrupt ledger (`SY-806`).
- **Degraded SLA Failure (S2):** TTD/TTR exceeds table SLA; `5xx` during `SY-807` spike; queue exceeds `32+256` during `SY-802`; negative duration during `SY-809` — must fix or formally waive before release.
- **Unrecovered state:** Any fault requiring manual pod/DB restart to recover (outside `SY-808`) automatically fails the check.
