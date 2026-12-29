# GenInherit Backend Traceability & Verification Report (Part 22.2)

## 1. Requirements Traceability Matrix (Parts 1-19)

| Part | Requirement Area | Implementing Modules | Verification Suites |
| :-: | :--- | :--- | :--- |
| **Part 1-2** | Strict layered architecture & run lifecycle state machine | `app/core/*`, `app/orchestrator/domain.py`, `app/services/run_service.py` | `tests/architecture/test_layers.py`, `tests/test_kernel_extensions.py` |
| **Part 3-4** | Approved stack, frozen `Settings`, injected `Clock`/`IdProvider`, AES-256-GCM, BLAKE2b | `app/core/{config,clock,ids,encryption,hashing}.py`, `docs/STACK.md` | `tests/test_core.py`, `tests/test_services_coverage.py` |
| **Part 5** | Async SQLAlchemy 28-table schema, Alembic up/down, scope-enforced repos, immutable snapshots | `app/store/{models,database}.py`, `app/store/repositories/*`, `alembic/` | `tests/test_store.py` |
| **Part 6** | Chat history, cursor pagination, 3-stage intent classifier, 5 follow-up rules, salience, clarify/resume | `app/orchestrator/{intents,entities}.py`, `app/services/conversation_service.py`, `app/services/run_service.py` | `tests/test_intent_entities.py`, `tests/test_api_e2e.py`, `tests/test_services_coverage.py` |
| **Part 7** | Property graph (`Individual`/`Variant`/`Phenotype`/`Evidence`), P01-P16 detectors, planner flags, job worker | `app/intelligence/{graph,detectors}.py`, `app/services/job_worker.py` | `tests/test_intelligence.py`, `tests/test_services_coverage.py` |
| **Part 8** | YAML base plans, conditional rules C01-C17, 48 role x intent cells, prerequisite DAG closure, cycle guard | `app/orchestrator/{planner,plan_selector}.py`, `app/orchestrator/plans/plans.yaml` | `tests/test_plans_48cells.py`, `tests/test_kernel.py`, `tests/test_kernel_extensions.py` |
| **Part 9** | Complete 105-function registry (`F001-F105`: READ 13, COMPUTE 50, INFER 2, VERIFY 18, SEARCH 9, RENDER 8, COMPOSE 5) | `app/functions/*.py`, `app/orchestrator/full_registry.py`, `docs/REGISTRY.md` | `tests/test_registry_all_105.py` (315+ cases), `tools/check_registry.py` |
| **Part 10** | BIE/Model/Narrator/Knowledge Protocols, process-pool BIE, HTTP clients, circuit breakers, bulkheads, Tier 1 overwrite | `app/clients/*`, `app/core/resilience.py`, `app/functions/model_ops.py` | `tests/test_clients.py`, `tests/test_registry_all_105.py` |
| **Part 11** | Declarative chart selector (12 rules), 4-sweep NSGC pedigree layout, `k>=5` pooling, Plotly/Mermaid safety | `app/viz/{selector,builders,pedigree_layout,pooling,specs}.py` | `tests/test_viz.py` (Hypothesis permutation + 70-node perf), `tests/test_services_coverage.py` |
| **Part 12** | 6 format parsers, CSV injection defense, R1-R9 biological validators, MVC gate, 8-stage pipeline, optimistic commit | `app/ingestion/{parsers,validators,pipeline}.py`, `app/services/ingestion_service.py` | `tests/test_ingestion.py` (100% validators), `tests/test_api_e2e.py`, `tests/test_services_coverage.py` |
| **Part 13** | Role filter (`F099`), slot de-id (`F006`), citations (`F102`), template/LLM narrator (`F100`/`F101`), numeric/FK<=9 audit (`F103`), FHIR/CSV/JSON | `app/orchestrator/narration.py`, `app/fhir/mappers.py` | `tests/test_narration_export.py` |
| **Part 14** | REST routes under `/v1/*`, OpenAPI snapshot, `Idempotency-Key`, persist-first SSE + `Last-Event-ID`, RFC 9457, security headers | `app/api/{deps,middleware,schemas}.py`, `app/api/routers/*`, `app/main.py` | `tests/test_api_e2e.py`, `tests/test_services_coverage.py`, `tools/check_openapi.py` |
| **Part 15** | RS256/ES256 JWT + rotation, Argon2id, `LoginThrottle`, SSRF DNS guard, PHI log scrubbing, BLAKE2b audit chain | `app/core/{security,ssrf,logging}.py`, `app/store/repositories/system.py` | `tests/test_core.py`, `tests/test_api_e2e.py`, `bandit`, `pip-audit` |
| **Part 16-18** | Timeouts, bounded queues, graceful shutdown, startup reconciliation, Prometheus metrics, `Settings` env validation | `app/services/{container,job_worker}.py`, `app/core/{config,metrics}.py` | `tests/test_api_e2e.py`, `tests/test_services_coverage.py`, `scripts/load_test.py` |
| **Part 19** | CI quality gates (`ruff`, `mypy --strict`, >=90% total coverage, 100% critical module floors, `import-linter`) | `pyproject.toml`, `tools/check_registry.py`, `tools/check_openapi.py` | Executed directly on final tree (Section 5 below) |

## 2. 105 Registered Functions

All 105 functions (`F001`-`F105`) are enumerated with exact operation types, role sets, `requires`/`provides` edges, and trace titles in [docs/REGISTRY.md](./REGISTRY.md) and validated end-to-end (success, empty/edge input, and unauthorized-role denial) in [tests/test_registry_all_105.py](../tests/test_registry_all_105.py). `tools/check_registry.py` enforces exact counts (`READ: 13`, `COMPUTE: 50`, `INFER: 2`, `VERIFY: 18`, `SEARCH: 9`, `RENDER: 8`, `COMPOSE: 5`), all 14 envelope functions, and an acyclic dependency graph.

## 3. Sixteen Relationship Pattern Detectors (`P01`-`P16`)

Tested in [tests/test_intelligence.py](../tests/test_intelligence.py) (`test_all_16_detectors_rich_and_sparse`, `test_extract_planner_flags`):

| ID | Detector Function | Fixture Coverage (`test_intelligence.py`) |
| :-: | :--- | :--- |
| `P01` | `detect_p01_vertical_transmission` | Active hit on `_rich_ledger()`; `insufficient_data` on empty ledger |
| `P02` | `detect_p02_skipped_generation` | Active hit on `_rich_ledger()`; `insufficient_data` on empty ledger |
| `P03` | `detect_p03_male_to_male` | Active hit (`GF1->F1->P1`) + sets `has_male_to_male` planner flag |
| `P04` | `detect_p04_sex_bias` | Active hit on `_rich_ledger()` |
| `P05` | `detect_p05_consanguinity_loop` | Active hit (`P1`/`HS1`) + sets `has_consanguinity` planner flag |
| `P06` | `detect_p06_maternal_line_only` | Active hit on `special_ledger` (maternal transmission path) |
| `P07` | `detect_p07_anticipation` | Active hit on `HTT` repeat gene (`repeat_gene=True`) |
| `P08` | `detect_p08_branch_clustering` | Active hit on `special_ledger` |
| `P09` | `detect_p09_cosegregation` | Active hit on `_rich_ledger()` |
| `P10` | `detect_p10_shared_variants` | Active hit on `_rich_ledger()` |
| `P11` | `detect_p11_discordance` | Active hit on `special_ledger` (unaffected carrier `C2` + affected non-carrier `GC1`) |
| `P12` | `detect_p12_testing_gap` | Active hit + sets `has_untested` planner flag |
| `P13` | `detect_p13_conflict_propagation` | Active hit + sets `has_conflicts` planner flag |
| `P14` | `detect_p14_fragile_inference` | Active hit on `_rich_ledger()` |
| `P15` | `detect_p15_cohort_shift` | Active hit on `_rich_ledger()` |
| `P16` | `detect_p16_mendelian_inconsistency` | Active hit on `special_ledger` (`C2` verified-present vs verified-absent `M0`/`F0`) |

## 4. Measured Performance vs Part 16.2 Budgets

| Measure | Part 16.2 Budget | Measured Result | Verification Command / Test |
| :--- | :-: | :-: | :--- |
| Registry load & validation at startup | 500 ms | **79.14 ms** | Inline Python microbenchmark against `build_full_registry()` + `PlanSelector` |
| Planner (`F012`) p95 (50 calls) | 50 ms | **2.058 ms** | Inline Python microbenchmark (`PlanSelector.select`) |
| Kaplan-Meier on 5,000 observations | 100 ms | **13.95 ms** (and <100 ms under coverage) | `kaplan_meier_estimator` benchmark + `tests/test_api_e2e.py` |
| Pedigree layout, 70 individuals | 150 ms | **21.16 ms** | `layout_pedigree` benchmark + `tests/test_viz.py` |
| Non-run API endpoint latency | < 150 ms | Passed (<150 ms) | `tests/test_api_e2e.py` (`GET /v1/families/{id}` assertion) |
| 20 concurrent runs end-to-end | 0 lost events / 0 5xx | **20/20 completed, 0 5xx (wall 16.49s)** | `scripts/load_test.py --concurrency 20` & `tests/test_api_e2e.py` |

## 5. Deviations & Open Risks

1. **Pure-stdlib multipart parser (`app/api/routers/ingestions.py`, ADR-005)**: Uses `email.parser.BytesParser` rather than adding unpinned `python-multipart`.
2. **PostgreSQL live service container**: Alembic migrations (`up`/`down`/`up`), dialect checks (`SET LOCAL app.family_ids` RLS hook), and asyncpg pool settings are implemented and verified on SQLite (`tests/test_store.py`), while live PostgreSQL execution awaits CI with a PostgreSQL 16 service container.
3. **OpenTelemetry SDK traces**: Optional `OTEL_ENABLED` config flag is exposed; active trace span exporters are left unmounted to avoid unapproved runtime overhead when disabled.
4. **Tier 2 Model & External Narrator HTTP paths**: Tier 2 is now **verified live** against the trained `geninherit_150m_infer.pt` (`152M`, 24-layer) PyTorch checkpoint served by `Phase-2_Model_Training/serve_model.py` (`scripts/combined_e2e_test.py` passed all checks in `2,466.72 ms` E2E on CPU; see [../../PERFORMANCE_REPORT.md](../../PERFORMANCE_REPORT.md)). External narrator remains verified against `MockNarratorClient` and `respx` mocks (`tests/test_clients.py`).
5. **SQLite concurrency wall time**: Local file-backed SQLite serializes writes under WAL (`16.49s` wall time for 20 parallel full runs); production targets PostgreSQL 16 with `asyncpg`.
6. **Latest full verification (2026-12-29)**: `pytest tests -q` (**759 passed, 0 failed**), `ruff check` (**All checks passed**), `tools/check_registry.py` (**105 functions OK**), `tools/check_openapi.py` (**55,667 bytes matched**), `benchmark_model.py` (**0 NaN/Inf, forbidden mask effective, auth/cache/repair OK**), and live combined backend + `152M` HTTP E2E (**PASS**).

## 6. Quickstart Commands

```bash
# 1. Start development server with mocks (from Phase-3_Backend/)
uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000

# 2. Run the full quality & security gate
uv run ruff check . && uv run ruff format --check .
uv run mypy --strict app
uv run pytest -q --cov=app --cov-report=term-missing --cov-fail-under=90
uv run pytest -q tests/architecture
uv run bandit -q -r app && uv run pip-audit
uv run python tools/check_registry.py
uv run python tools/check_openapi.py

# 3. Run the 20-concurrent-run load benchmark
uv run python scripts/load_test.py --concurrency 20
```

### Demo Curl Workflow (Synthetic Family & 6 Questions)

Assuming a seeded `CLINICIAN` account (`clinician@test.local`), `POST /v1/auth/token`, and family ID `$FAM_ID`:

```bash
# Authenticate
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/v1/auth/token \
  -H "Content-Type: application/json" \
  -d '{"email":"clinician@test.local","password":"StrongTestPass123!"}' | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

# Create conversation
CID=$(curl -s -X POST http://127.0.0.1:8000/v1/conversations \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  -d "{\"family_id\":\"$FAM_ID\",\"title\":\"Demo Session\"}" | python -c "import sys,json;print(json.load(sys.stdin)['id'])")

# Ask 6 questions across Retrieve, Deduce, Predict, Verify, Recommend, and Follow-up
for i in 1 2 3 4 5 6; do
  case $i in
    1) Q="What verified facts and provenance do we have for II-1?" ;;
    2) Q="How did II-1 inherit BRCA1 c.5266dup?" ;;
    3) Q="What is the recurrence risk for II-1 and II-2 offspring?" ;;
    4) Q="Are there any conflicts or untested individuals in BRCA1?" ;;
    5) Q="Which minimal discriminating test separates the remaining hypotheses?" ;;
    6) Q="What about II-2?" ;;
  esac
  curl -s -X POST "http://127.0.0.1:8000/v1/conversations/$CID/runs" \
    -H "Authorization: Bearer $TOKEN" -H "Idempotency-Key: demo-q-$i" -H "Content-Type: application/json" \
    -d "{\"question\":\"$Q\",\"options\":{\"want_visual\":true}}"
done
```

