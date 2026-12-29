# Operations Runbook

## 1. Environment Configuration (`Settings`)

All configuration loads via `pydantic-settings` from environment variables into frozen `Settings` (`app/core/config.py`). Production startup (`ENV=prod`) fails closed if `DATABASE_URL` uses SQLite, `JWT_PRIVATE_KEY`/`JWT_PUBLIC_KEYS` are missing, `CORS_ALLOWED_ORIGINS` contains `*`, or `MASTER_DATA_KEY` is ephemeral.

| Variable | Meaning | Default |
| :--- | :--- | :--- |
| `ENV` | `dev`, `test`, `prod` | `dev` |
| `DATABASE_URL` | Async SQLAlchemy URL (`postgresql+asyncpg://...` in prod) | `sqlite+aiosqlite:///./dev.db` |
| `JWT_PRIVATE_KEY`, `JWT_PUBLIC_KEYS`, `JWT_KEY_ID`, `JWT_ALGORITHM` | RS256/ES256 PEM keys + active `kid` | Ephemeral RSA in dev/test only |
| `JWT_ISSUER`, `JWT_AUDIENCE`, `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` | Token claims & 15m TTL | `geninherit`, `geninherit-api`, `15` |
| `MASTER_DATA_KEY`, `MASTER_DATA_KEY_ID` | Base64 32-byte KEK + key ID | Ephemeral in dev/test only |
| `KNOWLEDGE_MANIFEST` | Curated genetics knowledge snapshot path | Bundled fallback if unset |
| `BIE_MODE`, `MODEL_MODE`, `MODEL_URL` | `mock` / `inprocess` BIE; `mock` / `http` model service | `mock`, `mock` |
| `NARRATOR_ENABLED`, `NARRATOR_PROVIDER`, `NARRATOR_BASE_URL`, `NARRATOR_ALLOWED_HOSTS` | Optional de-identified narrator (`is_synthetic` gate) | `false` (`mock`) |
| `CORS_ALLOWED_ORIGINS` | Allowed frontend origins (no `*` in prod) | `()` |
| `MAX_CONCURRENT_RUNS`, `MAX_RUNS_PER_USER`, `RUN_QUEUE_SIZE`, `RUN_BUDGET_SECONDS` | Admission control & run time budgets | `32`, `3`, `128`, `60` |
| `LOG_LEVEL`, `JSON_LOGS` | Structured logging settings | `INFO`, `true` |

## 2. Health, Shutdown & Recovery

- **Liveness**: `GET /v1/health/live` -> `{"status": "alive"}`.
- **Readiness**: `GET /v1/health/ready` -> executes `SELECT 1` on the DB pool, checks `model.health()`, returns `"status": "ready"|"unavailable"`, `"model_status": "healthy"|"degraded"`, `"knowledge_snapshot_id"`.
- **Graceful Shutdown**: `AppContainer.shutdown()` sets `accepting_runs = False`, waits up to 30s for active run asyncio tasks, cancels stragglers, awaits cancellation, calls `mark_active_runs_aborted()` (`failed(E_INTERRUPTED)` + `run.failed` event), closes `InProcessBieClient` process pool and `httpx` clients, and disposes SQLAlchemy engine pools.
- **Startup Reconciliation**: FastAPI `lifespan` runs `reconcile_interrupted_runs()` at boot to transition any leftover `queued`/`planning`/`running` rows to `failed(E_INTERRUPTED)`.

## 3. Prometheus Observability (`GET /metrics`)

Defined in [app/core/metrics.py](../app/core/metrics.py):

- `runs_total{intent,role,status}`, `run_duration_seconds`
- `step_duration_seconds{function_id,op}`, `step_failures_total{function_id,error_code}`
- `cache_hits_total`, `breaker_state{client}` (`0=CLOSED, 1=HALF_OPEN, 2=OPEN`)
- `sse_connections`, `jobs_total{kind,status}`, `db_pool_in_use`, `plan_size`, `narrator_rejections_total`

### Recommended PromQL Queries

- **Error rate by function (5m)**:
  `sum by (function_id, error_code) (rate(step_failures_total[5m]))`
- **p95 step latency per operation (5m)**:
  `histogram_quantile(0.95, sum by (op, le) (rate(step_duration_seconds_bucket[5m])))`
- **p95 end-to-end run latency (5m)**:
  `histogram_quantile(0.95, sum by (le) (rate(run_duration_seconds_bucket[5m])))`
- **Downstream circuit breaker state**:
  `max by (client) (breaker_state)`
- **Active SSE connections & DB pool checkout saturation**:
  `sse_connections` and `db_pool_in_use`

## 4. Operational Commands

- **Run Alembic migrations**: `uv run alembic upgrade head`
- **Start locally with mocks**: `uv run uvicorn app.main:create_app --factory --host 127.0.0.1 --port 8000`
- **Start Tier 2 152M Model Server (Terminal 1)**: `..\Phase-2_Model_Training\scripts\start_model_server.ps1` (uses system Python with PyTorch; listens on `http://127.0.0.1:9000`)
- **Start Backend wired to live 152M Model (Terminal 2)**: `.\scripts\start_backend.ps1` (sets `MODEL_MODE=http`, `MODEL_URL=http://127.0.0.1:9000`, and `NO_PROXY=127.0.0.1,localhost`)
- **Run combined live E2E test**: `.\.venv\Scripts\python.exe scripts/combined_e2e_test.py --model-url http://127.0.0.1:9000`
- **Verify hash-chained audit log**: `GET /v1/admin/audit/verify` (Admin JWT)
- **Run 20-concurrent load benchmark**: `uv run python scripts/load_test.py --concurrency 20`

> **Proxy note:** If your shell sets `HTTP_PROXY` / `HTTPS_PROXY`, keep `NO_PROXY=127.0.0.1,localhost` so `httpx` does not route local Tier 2 calls through a proxy. See [../../PERFORMANCE_REPORT.md](../../PERFORMANCE_REPORT.md) for measured `152M` CPU latencies (`~311 ms` forward pass, `~2.47 s` full E2E run).
