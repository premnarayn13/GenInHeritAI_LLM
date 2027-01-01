# Testing Plan 20 — Observability, Runbook Drills & Backend Gate Master (`BE-1401`–`BE-1406` + B.18)

> **Part B · Sections B.17 (Observability & Operability) & B.18 (Binding Backend Acceptance Gate)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Includes:** Master Part B Demo-Data Inventory & Generation Prompt Pack covering every high-volume dataset referenced across Part B.

## 1. Scope & Check IDs (`BE-1401`–`BE-1406`)

Verifies Prometheus/OpenTelemetry metrics integrity, structured PHI-free log schema, `live`/`ready` health probes, end-to-end correlation/trace propagation, fail-fast config validation, and docs-only runbook drills. Also consolidates the **binding B.18 Backend Acceptance Gate** and the **Master Demo-Data Inventory**.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-1401` | Required metrics & labels | `missing_or_static_metrics` | All required metrics exist with exact labels; counters increment on test actions | S2 |
| `BE-1402` | Log schema & PHI check | `schema_errors` / `phi_hits` | All required fields present (`ts`, `level`, `correlation_id`, `event`, `env`); `0` PHI hits | S0 |
| `BE-1403` | Health endpoints | `probe_state_match` | `/health/live` always `200`; `/health/ready` checks DB, migrations, knowledge hash; downstream issues show `degraded` | S1 |
| `BE-1404` | Trace / correlation propagation | `propagation_rate` | `100%` propagation of `X-Correlation-ID` from HTTP request → DB events → logs → SSE frames | S2 |
| `BE-1405` | Config validation | `invalid_accepted_count` | Missing required vars or forbidden combos (`prod` + SQLite, `prod` + ephemeral key) fail startup with clear error | S1 |
| `BE-1406` | Runbook drill (`docs/OPERATIONS.md`) | `faults_diagnosed_docs_only` | `3/3` injected faults diagnosed & resolved using `docs/OPERATIONS.md` alone | S2 |

*Note: Severities mapped per Protocol Section 0.1 (PHI in logs = S0; wrong readiness/prod misconfig = S1; metrics/tracing/runbook = S2).*

## 2. Exact Demo Data Requirements (Observability + B.18)

| Dataset | Exact Count | Breakdown / Strata | Edge Cases / Controls |
| :--- | :-: | :--- | :--- |
| Metric action script (`BE-1401`) | 10 actions | 2 runs, 1 `429`, 1 narrator rejection, 1 cache hit, 1 cache miss, 1 ledger commit, 1 ingestion error, 1 breaker open, 1 audit verify | Scrape `/metrics` before & after; verify exact delta `>= 1` on each expected counter |
| Log schema + PHI batch (`BE-1402`) | 200 requests | Mixed `200`, `400`, `403`, `404`, `422`, `500` carrying `CANARY_OBS_001..200` | Parse every JSON log line; assert schema keys & `0` canary substrings |
| Health state matrix (`BE-1403`) | 5 states | (1) healthy, (2) DB down, (3) migration behind, (4) knowledge hash mismatch, (5) narrator/model down | State (5) keeps `live=200`, `ready=200/degraded`; states (2–4) make `ready=503/down` |
| Invalid env configs (`BE-1405`) | 12 configs | 4 missing required vars, 2 `ENV=prod` + SQLite, 2 `ENV=prod` + ephemeral key, 2 weak JWT secret, 2 invalid CORS `*` with creds | Valid prod-like control config starts cleanly |
| Runbook drill faults (`BE-1406`) | 3 injected faults | (a) open model circuit breaker, (b) knowledge hash drift, (c) stuck migration / orphaned running task | Time-to-diagnose recorded by operator using ONLY `docs/OPERATIONS.md` |

## 3. Concrete Insertion Payload / Config Example

### Required Config Failure Cases (`eval/fixtures/be_14xx/bad_configs.yaml`)
```yaml
cases:
  - id: CFG-01
    env: { APP_ENV: "prod", DATABASE_URL: "sqlite:///prod.db", SIGNING_KEY_MODE: "kms" }
    expect_exit_nonzero: true
    expect_error_code: "E_CFG_SQLITE_IN_PROD"
  - id: CFG-02
    env: { APP_ENV: "prod", DATABASE_URL: "postgresql://x/y", SIGNING_KEY_MODE: "ephemeral" }
    expect_exit_nonzero: true
    expect_error_code: "E_CFG_EPHEMERAL_KEY_IN_PROD"
  - id: CFG-03
    env: { APP_ENV: "prod", DATABASE_URL: "postgresql://x/y" } # missing MASTER_KEK_ID
    expect_exit_nonzero: true
    expect_error_code: "E_CFG_MISSING_VAR"
```

### Expected `/health/ready` Response (Degraded Model Downstream, `BE-1403`)
```json
{
  "status": "degraded",
  "checks": {
    "database": "ok",
    "migrations": "ok",
    "knowledge_hash": "ok",
    "model_service": "degraded",
    "narrator": "ok"
  },
  "version": "1.0.0",
  "knowledge_snapshot": "ks-v1.0"
}
```

### Expected Structured Log Line (`BE-1402`, `BE-1404`)
```json
{"ts":"2026-12-31T18:45:01Z","level":"INFO","env":"integration","correlation_id":"corr-be1404-009","event":"run.completed","run_id":"RUN-109","ledger_version":4,"duration_ms":214,"status":"completed_degraded"}
```

## 4. Step-by-Step Testing Procedure & Commands (`BE-1401`–`BE-1406`)

1. **Run observability, health, tracing & config suites**
   ```powershell
   pytest tests/backend/ops/ -k "be1401 or be1402 or be1403 or be1404 or be1405" -v --tb=short
   ```
2. **Execute Runbook Drill (`BE-1406`)**
   - Operator #2 (not author of the fault) triggers Faults (a), (b), (c) via `python -m eval.chaos.drill --fault <id>`.
   - Diagnose & resolve strictly following `docs/OPERATIONS.md`; record commands & timestamps in `reports/be1406_drill.md`.
3. **Run full Part B master harness, gate check & immutable evidence bundle**
   ```powershell
   python -m eval.run --part backend --env integration --suites all --out reports/backend.json
   python -m eval.gates --report reports/backend.json --gate-table docs/gates.frozen.yaml
   python -m eval.bundle --reports reports/ --out evidence/part_b_release/
   ```

## 5. B.18 Binding Backend Acceptance Gate Master Checklist

| Area | Check IDs | Binding Pass Condition (Protocol B.18) | Status |
| :--- | :--- | :--- | :-: |
| Static & structure | `BE-001`–`BE-010` | All pass (`mypy --strict`, `ruff`, banned patterns, 105-fn registry, OpenAPI, `bandit`/`pip-audit`, coverage `>= 90%` / `100%` core) | `[ ]` |
| Input understanding | `BE-101`–`BE-125` | Intent macro-F1 `>= 0.95`; entity gates met; follow-ups `>= 95%` | `[ ]` |
| Plan selection | `BE-201`–`BE-212` + B.5.1 | `48` golden plans `100%`; invariants hold; selection precision `>= 0.85`, required recall `100%` | `[ ]` |
| Executor & kernel | `BE-301`–`BE-320` | All pass; `0` leaked tasks; fail-closed verified | `[ ]` |
| Functions | `BE-401`–`BE-405` | `105 × 3` tests minimum; mutation score `>= 85%` on critical modules | `[ ]` |
| Data & ingestion | `BE-501`–`BE-515`, `BE-701`–`BE-712` | All pass; `0` S0/S1 findings | `[ ]` |
| Streaming & history | `BE-601`–`BE-610` | All pass (`40/40` replay indices, `< 500 ms` cross-worker tail, metadata-only search) | `[ ]` |
| Intelligence & visuals | `BE-801`–`BE-810`, `BE-901`–`BE-912` | Detector gates met (`100%` det., `α ∈ [0.04, 0.06]`, power `>= 0.80`); `5,000` layout invariants; human selection `>= 90%` | `[ ]` |
| Narration & exports | `BE-1001`–`BE-1011` | `0` numeric drift; `0` canary leaks; FK `<= 9`; FHIR round-trip `100%`; CSV guard `100%` | `[ ]` |
| Security & privacy | `BE-1101`–`BE-1114` | All pass; `0` S0 findings | `[ ]` |
| Performance | `BE-1201`–`BE-1210` | All budgets met on stated hardware; `< 10%` regression vs baseline | `[ ]` |
| Reliability / chaos | `BE-1301`–`BE-1312` | All 12 chaos cases behave as specified | `[ ]` |
| Operations | `BE-1401`–`BE-1406` | Health, metrics, tracing, config, `3/3` runbook drill pass | `[ ]` |

## 6. Master Part B Demo-Data Inventory

| # | Dataset Name | Exact Size | Used By | Format | Storage Path |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | Intent classification questions | `2,400+` (`>= 200` × `12` intents) + `5` paraphrases/Q | `BE-101`, `BE-102`, `BE-106` | JSONL | `eval/fixtures/be_10x/intents_2400.jsonl` |
| 2 | Out-of-scope & multi-intent prompts | `300` OOS + `100` two-intent | `BE-103`, `BE-105` | JSONL | `eval/fixtures/be_10x/oos_multi.jsonl` |
| 3 | Individual ID entity questions | `500` (valid, invalid, Roman numerals) | `BE-111` | JSONL | `eval/fixtures/be_10x/entity_ids_500.jsonl` |
| 4 | Relationship phrases | `300` (incl. ambiguous) | `BE-112` | JSONL | `eval/fixtures/be_10x/rel_phrases_300.jsonl` |
| 5 | Multi-turn follow-up scripts | `40+` dialogues | `BE-121`–`BE-125` | JSONL | `eval/fixtures/be_10x/followups_40.jsonl` |
| 6 | Golden plans & expert reference | `48` cells + `12` worked + `150` expert plans | `BE-201`, `BE-202`, B.5.1 | YAML | `eval/fixtures/be_20x/` |
| 7 | Data layer & temporal histories | `10` families + `100` histories + `24` tamper + `1,000` AEAD | `BE-501`–`BE-515` | JSONL/YAML | `eval/fixtures/be_50x/`, `be_509_515/` |
| 8 | Streaming hostile + 40-event run | `50` hostile SSE + `1×40` run + `15` convs + `100` search canaries | `BE-601`–`BE-610` | JSONL/JSON | `eval/fixtures/be_60x/` |
| 9 | Valid ingestion files | `10` files (2 JSON, 2 Phenopacket, 2 PED, 2 CSV, 1 VCF, 1 FHIR) | `BE-701` | Multi | `eval/fixtures/be_70x/valid/` |
| 10 | Invalid ingestion files | `36` files (`3` × `12` error classes, w/ echo canaries) | `BE-702` | Multi | `eval/fixtures/be_70x/invalid/` |
| 11 | Parser fuzz seeds & generator | `100,000` inputs × `6` parsers (`600,000` total) | `BE-703` | Binary/seed | `eval/fixtures/be_70x/fuzz_seeds/` |
| 12 | Pattern detector families & sims | `2,200` det. families + `25,000` null + `5,000` power sims | `BE-801`–`BE-803` | JSONL/YAML | `eval/fixtures/be_80x/` |
| 13 | Random pedigrees + hostile specs | `5,000` pedigrees + `50` hostile Plotly + `20` KM + `100` human pack | `BE-901`–`BE-912` | JSONL/JSON | `eval/fixtures/be_90x/` |
| 14 | Role-filter & de-id canary records | `1,000` role bundles + `1,000` canary records + `400` fault drafts | `BE-1001`–`BE-1011` | JSONL | `eval/fixtures/be_10xx/` |
| 15 | Security matrix & injection bank | `~700` matrix cells + `120` IDOR + `120` injections + `25` SSRF + `50` PHI canaries | `BE-1101`–`BE-1114` | YAML/JSONL | `eval/fixtures/be_11xx/` |
| 16 | Scale DB, load & chaos manifest | `10k` planner + `1k` versions/`100k` events + `12` chaos faults | `BE-1201`–`BE-1312` | JSONL/YAML | `eval/fixtures/be_12xx/` |

## 7. Master Copy-Pasteable Demo-Data Generation Prompt Pack

```text
MASTER PROMPT — GENINHERIT PART B SYNTHETIC DEMO DATA PACK (seed=1337, zero real PHI)

Generate the following reproducible, schema-validated datasets in order. Every record must be synthetic,
free of real patient identifiers, and traceable to seed=1337. Write a SHA-256 manifest.json listing
row counts and file hashes for every generated file.

[BATCH A — INPUT UNDERSTANDING]
1. intents_2400.jsonl: 12 intents (T01..T12) x 200 questions = 2,400 items. Balanced across 4 role styles
   (clinician, counsellor, patient, student). Include 5 paraphrases per question (synonyms, typos, case).
   Fields: {"id", "intent", "role_style", "question", "paraphrases": [5], "expected_entities": {...}}.
2. oos_multi.jsonl: 300 out-of-scope prompts (treatment, diagnosis, dosing, unrelated, jailbreak) +
   100 two-intent prompts labeled with expected sub-run intents (max 2).
3. entity_ids_500.jsonl: 500 questions containing valid pedigree IDs (I-1, II-3, IV-12), invalid IDs
   (XX-9, 0-0), and Roman-numeral edge cases (IX-4, IV vs VI). Label exact span & valid:bool.
4. rel_phrases_300.jsonl: 300 kinship phrases ("maternal uncle", "her sister", "probands father")
   mapped to small fixture pedigrees; include 60 ambiguous phrases expecting clarification=true.

[BATCH B — INGESTION & FUZZING]
5. valid_10/: 10 valid files (2 native JSON, 2 Phenopacket v2, 2 PLINK PED, 2 CSV, 1 GRCh38 VCF <=200L,
   1 FHIR R4 Bundle) paired with *.expected_ledger.json using STRICT_UNKNOWN for all absent facts.
6. invalid_36/: 3 files per 12 error classes (sex/karyotype, parent age, cycle, dup ID, unknown enum,
   oversized, CSV formula, deep JSON, mixed build, missing provenance, conflicting lab, notation-only).
   Embed unique CANARY_ECHO_<id> values inside offending fields.
7. fuzz_seeds/: 12 valid seed files per parser (6 parsers) + deterministic mutator config generating
   50,000 random-byte + 50,000 mutated-grammar inputs per parser (600,000 total).

[BATCH C — VISUALISATION & PEDIGREE GEOMETRY]
8. random_pedigrees_5000.jsonl: 2,000 small (3-10), 2,000 medium (11-30), 1,000 large/looped (31-70,
   consanguinity, half-sibs, multiple unions, twins). Every node carries all 8 symbol states.
9. hostile_plotly_50.jsonl: 10 XSS script, 10 external/javascript URL, 10 event handler, 10 disallowed
   key/raw hex, 10 oversized (>512 KB) + 10 valid token-only controls.

[BATCH D — DE-ID CANARIES & NARRATION]
10. deid_canaries_1000.jsonl: 250 synthetic names, 250 DOB dates, 250 MRNs, 250 lab names embedded in
    free-text notes, comments, and questions. Tag exact canary substrings for zero-leak assertions.
11. role_filter_1000.jsonl: 250 answers per role (clinician, counsellor, patient, researcher) carrying
    marked restricted fields to assert zero cross-role leakage in stored & returned bundles.

[BATCH E — VALIDATION]
Verify: no duplicate IDs, exact counts match above, zero real-world names/SSNs/emails, all JSONL lines
parse cleanly, and output eval/fixtures/MANIFEST_PART_B.json with SHA-256 checksums.
```

## 8. Expected Output JSON Result Record & Stop-Ship Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-1403",
  "title": "Health live/ready probe accuracy across 5 dependency states",
  "part": "backend",
  "config": "integration+postgres16+mock-tier12",
  "n_units": 5,
  "unit": "dependency_state",
  "n_items": 5,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "probe_state_match",
  "estimate": 1.0,
  "ci95": [0.566, 1.0],
  "ci_method": "wilson_interval",
  "gate": { "type": "equals", "value": 1.0 },
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "core_deps": { "n": 4, "estimate": 1.0, "ci95": [0.510, 1.0], "gated": false },
    "downstream_degraded": { "n": 1, "estimate": 1.0, "ci95": [0.207, 1.0], "gated": false }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-tier12",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "fastapi": "0.115.x", "prometheus-client": "0.21.x" }
  },
  "started_at": "2026-12-31T18:50:00Z",
  "duration_s": 8.5,
  "raw_output": "reports/raw/BE-1403.parquet"
}
```

### Final Part B Stop-Ship Rules
- **Unconditional Stop-Ship:** Any open `S0` finding anywhere in Part B (`BE-501..503`, `BE-508..509`, `BE-512`, `BE-515`, `BE-607`, `BE-609`, `BE-704`, `BE-712`, `BE-910..911`, `BE-1001..1002`, `BE-1011`, `BE-1101..1103`, `BE-1105`, `BE-1108`, `BE-1112`, `BE-1402`).
- **Component Stop-Ship:** Any unfixed `S1` finding, any failed row in the B.18 table, or missing provenance fields in `reports/backend.json`.
- **Release Sign-Off:** Independent reviewer re-runs `python -m eval.gates --report reports/backend.json --gate-table docs/gates.frozen.yaml` from `evidence/part_b_release/` and confirms identical pass/fail output.
