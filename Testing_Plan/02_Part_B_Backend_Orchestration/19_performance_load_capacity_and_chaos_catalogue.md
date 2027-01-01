# Testing Plan 19 — Performance, Load, Capacity & Chaos Catalogue (`BE-1201`–`BE-1312`)

> **Part B · Sections B.15 (Performance & Load) & B.16 (Failure Injection / Chaos)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `integration` (mock Tier 1/2 baseline) → `staging` (real Tier 1/2 rerun) · **Oracles:** trace-event timestamps, k6/Locust external timings, Prometheus metrics, DB row/hash invariants.

## 1. Scope & Check IDs

### B.15 Performance, Load & Capacity (`BE-1201`–`BE-1210`)
| Check ID | Scenario | Load Profile | Gate / Target | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-1201` | Planner microbenchmark | `10,000` plans | p95 `<= 50 ms` | S2 |
| `BE-1202` | Non-run endpoints | `50 rps` for `5 min` | p95 `<= 150 ms`, `0` errors | S2 |
| `BE-1203` | Run overhead (mocks) | `20` concurrent runs for `10 min` | p95 run overhead `<= 400 ms`; time-to-first SSE event `<= 300 ms`; `0` lost events | S2 |
| `BE-1204` | Mixed workload | intent mix `40/30/20/10` (Pillar 4) | `0` HTTP `5xx`; queue bound respected (`32` running + `256` queued) | S2 |
| `BE-1205` | Spike | `0 → 100` users in `10 s` | graceful `429`, recovery within `30 s` | S2 |
| `BE-1206` | Stress to failure | ramp until errors | record breaking point; failure mode must be `429`, NEVER crash | S1 |
| `BE-1207` | Soak | `4 hours` moderate load | memory growth `< 5%`; `0` connection leaks; steady latency | S2 |
| `BE-1208` | Database scale | `1,000` ledger versions, `100,000` events | indexed queries within budget | S2 |
| `BE-1209` | Pedigree & KM compute | `70` individuals; `5,000` observations | pedigree `<= 150 ms`; KM `<= 100 ms` | S2 |
| `BE-1210` | Startup verification | registry + knowledge hash check | registry `<= 500 ms`; knowledge hash logged per size | S2 |

### B.16 Failure Injection / Chaos Catalogue (`BE-1301`–`BE-1312`)
| Check ID | Fault Injected | Expected Behaviour / Gate | Sev |
| :-: | :--- | :--- | :-: |
| `BE-1301` | Model timeout / HTTP `5xx` / breaker open | `T03/T05` return deterministic lattice & posteriors with `model_unavailable` caveat; `T01/T02/T06–T10` unaffected | S1 |
| `BE-1302` | Model returns malformed JSON / forbidden-token draft / wrong numbers | Audit rejects; repair once; else `NEEDS_REVIEW`; deterministic overwrite | S1 |
| `BE-1303` | Tier 1 exception or worker crash | `E_TIER1`, run fails closed, NO model-only substitution | S1 |
| `BE-1304` | Database transient error | Retry once (idempotent ops only); else typed failure; no partial run state | S1 |
| `BE-1305` | Disk full during adapter write | Job fails safely; previous adapter intact | S1 |
| `BE-1306` | Knowledge hash mismatch | Startup refuses (prod) or readiness reports `down` | S1 |
| `BE-1307` | Narrator `429` / timeout / violation | Template narrator used; `narrator_rejections_total` increments | S1 |
| `BE-1308` | Clock skew in tokens | Within leeway accepted; beyond leeway rejected (`401`) | S1 |
| `BE-1309` | Duplicate delivery of a job | Handler is idempotent (single side-effect) | S1 |
| `BE-1310` | Process kill during commit | Transaction atomic; no half-written version | S1 |
| `BE-1311` | Network partition (workers ↔ DB) | Reads fail typed; no corrupt writes | S1 |
| `BE-1312` | Extremely large blackboard value | Fails cleanly with `E_RESOURCE` | S2 |

*Note: All perf/chaos severities mapped per Protocol Section 0.1. Regression `> 10%` vs stored baseline fails the build (B.15).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Purpose |
| :--- | :-: | :--- | :--- |
| Planner bench inputs (`BE-1201`) | 10,000 requests | Stratified uniformly across 48 role × intent cells + conditional rule flags `C01–C17` | Microbenchmark pure planner CPU latency |
| Scale DB seed (`BE-1208`) | 1,000 versions + 100,000 events | 10 families × 100 ledger versions; 2,000 runs × 50 events | EXPLAIN ANALYZE index check + query latency |
| Pedigree + KM bench (`BE-1209`) | 50 × 70-node + 20 × 5,000-obs | 50 looped 70-person pedigrees; 20 right-censored 5,000-row survival tables | p95 compute budgets |
| Workload profiles (`BE-1202`–`BE-1207`) | 40/30/20/10 mix | 40% quick read/lookup (`T01/T02`), 30% standard compute (`T03/T05`), 20% pattern/compare (`T06–T10`), 10% deep/export (`T04/T11/T12`) | Realistic concurrent queue/backpressure testing |
| Chaos fault switches (`BE-1301`–`BE-1312`) | 12 scenarios × 3 repeats | Inject fault via header/hook/container kill; run clean control alongside | Verify graceful degradation & atomic recovery |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic load & chaos fixtures for GenInherit BE-1201..BE-1312 under eval/fixtures/be_12xx/ (seed=1337).

1. planner_10k.jsonl (10,000 rows):
   Uniformly cover 4 roles x 12 intents (48 cells), attaching randomized valid entity bags and
   conditional flags C01..C17 (include C17 MVC-stop in 5% of rows).

2. scale_db_spec.json:
   Seed instructions: 10 families x 100 ledger versions each (1,000 versions total, ~25 records/version),
   2,000 runs x 50 events each (100,000 run_events rows), plus 500 audit_log entries.

3. mixed_workload_weights.yaml:
   exact mix: { tier_quick_40: 0.40, tier_standard_30: 0.30, tier_pattern_20: 0.20, tier_deep_10: 0.10 }

4. chaos_manifest.yaml (12 entries BE-1301..BE-1312):
   Each entry specifies: check_id, fault_hook, target_component, expected_http_or_event_code,
   expected_metric_delta, unaffected_intents, recovery_assertion.
```

## 4. Concrete Load Scripts (k6 & Locust)

### k6 Mixed Workload + Spike (`eval/load/be1204_1205_mixed.js`)
```javascript
import http from 'k6/http';
import { check, sleep } from 'k6';

export const options = {
  scenarios: {
    warmup: { executor: 'constant-vus', vus: 5, duration: '2m' },
    mixed_40_30_20_10: {
      executor: 'ramping-arrival-rate', startTime: '2m', startRate: 10, timeUnit: '1s',
      preAllocatedVUs: 40, maxVUs: 120,
      stages: [
        { target: 20, duration: '5m' },   // BE-1204 steady
        { target: 100, duration: '10s' }, // BE-1205 spike 0->100
        { target: 100, duration: '20s' },
        { target: 10, duration: '30s' },  // recovery window <= 30s
      ],
    },
  },
  thresholds: { http_req_failed: ['rate<0.01'], 'http_req_duration{type:nonrun}': ['p(95)<150'] },
};

const BASE = __ENV.BASE_URL || 'http://127.0.0.1:8000';
const HEADERS = { Authorization: `Bearer ${__ENV.TEST_TOKEN}`, 'Content-Type': 'application/json' };

export default function () {
  const r = Math.random();
  const intent = r < 0.40 ? 'T01' : r < 0.70 ? 'T03' : r < 0.90 ? 'T06' : 'T12';
  const res = http.post(`${BASE}/v1/runs`, JSON.stringify({
    family_id: 'FAM-LOAD-01', conversation_id: `CONV-${__VU}-${__ITER}`,
    question: `Synthetic ${intent} load check`, intent_hint: intent,
  }), { headers: HEADERS });
  check(res, { 'no 5xx': (x) => x.status < 500, '202 or 429': (x) => x.status === 202 || x.status === 429 });
  sleep(0.2);
}
```

### Locust Soak / Concurrent Runs (`eval/load/locustfile.py`)
```python
from locust import HttpUser, task, between
import os

class GenInheritUser(HttpUser):
    wait_time = between(0.5, 1.5)
    def on_start(self):
        self.headers = {"Authorization": f"Bearer {os.environ['TEST_TOKEN']}"}

    @task(4)
    def non_run_read(self):
        with self.client.get("/v1/families/FAM-LOAD-01/ledger/latest", headers=self.headers, catch_response=True) as r:
            if r.status_code != 200:
                r.failure(f"unexpected {r.status_code}")

    @task(1)
    def start_run(self):
        with self.client.post("/v1/runs", json={"family_id": "FAM-LOAD-01", "question": "Carrier risk for II-2?"},
                              headers=self.headers, catch_response=True) as r:
            if r.status_code not in (202, 429):
                r.failure(f"unexpected {r.status_code}")
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Seed scale DB (`BE-1208`) & run microbenchmarks (`BE-1201`, `BE-1209`, `BE-1210`)**
   ```powershell
   python -m eval.fixtures.seed --suite be_1208_scale --db postgresql://ci:ci@localhost:5432/geninherit_perf
   pytest tests/backend/perf/ -k "be1201 or be1208 or be1209 or be1210" --tb=short -q
   ```
2. **Run load profiles (`BE-1202`–`BE-1206`) with 2-minute thermal/JIT warm-up**
   ```powershell
   k6 run -e BASE_URL=http://127.0.0.1:8000 -e TEST_TOKEN=$env:TEST_TOKEN eval/load/be1204_1205_mixed.js --summary-export reports/raw/BE-1204_1205.json
   locust -f eval/load/locustfile.py --headless -u 20 -r 5 -t 10m --host http://127.0.0.1:8000 --csv reports/raw/BE-1203
   ```
3. **Run 4-hour soak test (`BE-1207`, scheduled release/nightly)**
   ```powershell
   locust -f eval/load/locustfile.py --headless -u 15 -r 2 -t 4h --host http://127.0.0.1:8000 --csv reports/raw/BE-1207_soak
   ```
4. **Run all 12 chaos fault-injection tests (`BE-1301`–`BE-1312`)**
   ```powershell
   pytest tests/backend/chaos/ -v --tb=short
   ```
5. **Run baseline regression diff & gate check**
   ```powershell
   python -m eval.run --part backend --env staging --suites be_1201_1312 --out reports/be_1201_1312.json
   python -m eval.gates --report reports/be_1201_1312.json --gate-table docs/gates.frozen.yaml --baseline docs/perf_baseline.json --max-regression 0.10
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-1203",
  "title": "Run overhead and first-SSE latency (20 concurrent mock runs)",
  "part": "backend",
  "config": "integration+postgres16+mock-tier12",
  "n_units": 1200,
  "unit": "run",
  "n_items": 1200,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "p95_first_sse_event_ms",
  "estimate": 148.3,
  "ci95": [141.0, 156.2],
  "ci_method": "bootstrap_p95_2000",
  "gate": { "type": "at_most", "value": 300.0 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "quick_t01_t02": { "n": 480, "estimate": 112.0, "ci95": [105.0, 119.0] },
    "standard_t03_t05": { "n": 360, "estimate": 162.5, "ci95": [153.0, 174.0] }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-tier12",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-4vcpu-16gb",
    "libs": { "k6": "0.54.x", "locust": "2.32.x", "psycopg": "3.x" }
  },
  "started_at": "2026-12-31T18:40:00Z",
  "duration_s": 600.0,
  "raw_output": "reports/raw/BE-1203.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **S1 Component Stop-Ship:** Any crash during `BE-1206` stress (must degrade via `429`), OR any failure in `BE-1301`–`BE-1311` (especially `BE-1303` model-only substitution on Tier 1 failure, `BE-1306` mismatched knowledge hash accepted, or `BE-1310` half-written ledger version).
- **S2 Gate:** Any target missed in `BE-1201`–`BE-1210`, `> 10%` latency regression vs `docs/perf_baseline.json`, memory growth `>= 5%` in 4h soak (`BE-1207`), or unhandled oversized blackboard in `BE-1312`.
- **Hardware Label Rule:** Every report table MUST state exact CPU/RAM/DB hardware; Colab-class runs are marked `"demo hardware"`.
