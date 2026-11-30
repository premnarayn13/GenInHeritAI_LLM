# Approved Technology Stack

Verified installed dependency versions from the project virtual environment (`.venv`) aligned with Part 3 and ADR-001/ADR-005.

## 1. Runtime & Core Libraries

| Concern | Package | Verified Version | Purpose |
| :--- | :--- | :---: | :--- |
| Web API | `fastapi` | `0.165.0` | Async REST routers, strict Pydantic v2 validation, OpenAPI schema |
| ASGI Server | `uvicorn` | `0.55.0` | Async HTTP/SSE serving |
| Validation & Config | `pydantic` / `pydantic-settings` | `2.14.4` / `2.16.3` | Strict schema validation (`extra="forbid"`), frozen env `Settings` |
| ORM & Migrations | `sqlalchemy` / `alembic` | `2.1.9` / `1.20.1` | Async SQLAlchemy 2.x, reversible schema migrations |
| Async DB Drivers | `asyncpg` / `aiosqlite` | `0.32.0` / `0.22.1` | PostgreSQL production driver; SQLite WAL dev/test driver |
| HTTP Client & Retries | `httpx` / `tenacity` | `0.29.0` / `9.2.1` | Pooled async downstream clients + idempotent exponential retries |
| JWT & Cryptography | `pyjwt` / `cryptography` | `2.15.1` / `50.0.2` | RS256/ES256 tokens (`kid` rotation) + AES-256-GCM envelope encryption |
| Passwords | `argon2-cffi` | `25.1.0` | Argon2id password hashing + constant-time verification |
| Logging & Metrics | `structlog` / `prometheus-client` | `26.1.0` / `0.26.0` | Structured JSON logs with PHI scrubbing; Prometheus metrics |
| IDs | `python-ulid` | `4.2.0` | Time-ordered domain-prefixed identifiers |
| Numerics & Graphs | `numpy` / `scipy` / `networkx` / `pandas` | `2.4.6` / `1.17.1` / `3.6.1` / `3.1.1` | Intent linear weights, exact stats, property graph traversal, ingestion |

## 2. Development & Quality Gate Tooling

| Concern | Package | Verified Version | Purpose |
| :--- | :--- | :---: | :--- |
| Linting & Formatting | `ruff` | `0.17.6` | E/F/I/B/BLE/C4/UP/SIM/RUF/ASYNC/S/T20 enforcement |
| Static Typing | `mypy` | `2.4.1` | Strict type checking across all 94 modules in `app/` |
| Testing & Coverage | `pytest` / `pytest-asyncio` / `pytest-cov` | `9.2.0` / `1.5.0` / `7.1.0` | Async unit, integration, API, >=90% global & 100% critical module gates |
| Property & HTTP Mocks | `hypothesis` / `respx` | `6.170.23` / `0.23.1` | Property fuzzing & HTTP fault-injection tests |
| Security & Architecture | `bandit` / `pip-audit` / `import-linter` | `1.9.4` / `2.10.1` / `2.17` | SAST, PyPI CVE audit, strict layer boundary enforcement |

## 3. Explicitly Rejected Technologies

- **Task/Cache Brokers**: Celery, RabbitMQ, hard Redis requirement (replaced by DB-backed `jobs` outbox & `InMemoryCache`).
- **Web Protocols**: WebSockets, GraphQL, `sse-starlette`, `requests`, sync SQLAlchemy sessions.
- **Serialization & Auth**: `pickle`/`joblib` at runtime, `pydantic.v1`, symmetric `HS256` JWTs or `alg=none`.
- **Heavy / Agentic Packages**: `langchain`/autonomous agents, `fhir.resources`, `lifelines` at runtime (dev test reference only), `scikit-learn` at runtime (offline training via `tools/train_intent.py` only), `python-multipart` (replaced by stdlib `email.parser.BytesParser`, ADR-005).
