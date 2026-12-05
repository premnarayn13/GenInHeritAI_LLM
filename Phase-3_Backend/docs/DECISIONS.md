# ADR-001: Technology Stack Confirmation

**Date:** 2024-01-01  
**Status:** Accepted  
**Author:** Backend Build Agent

## Context

The Master Build Prompt specifies an approved technology stack. This ADR records
the confirmed choices and their rationale, as required by Part 0.2 of the spec.

## Decision

The following stack is used exactly as specified:

| Concern | Choice | Rationale |
|---|---|---|
| Web framework | FastAPI | Async-native, Pydantic v2 integration, OpenAPI auto-gen |
| ASGI server | uvicorn[standard] | Production-proven, supports graceful shutdown |
| Database ORM | SQLAlchemy 2.0 async | Async-native, type-safe, Alembic migrations |
| DB driver (prod) | asyncpg | Fastest PostgreSQL async driver |
| DB driver (test) | aiosqlite | Zero-setup, SQLite compatible |
| Migrations | Alembic | Official SQLAlchemy migration tool |
| Data validation | Pydantic v2 | Required by spec; faster than v1 |
| Settings | pydantic-settings | Env-var + .env file loading |
| Auth | PyJWT + RS256/ES256 | Per spec; HS256 and 'none' explicitly banned |
| Password hashing | argon2-cffi | OWASP recommended; argon2id variant |
| Encryption | cryptography (AES-256-GCM) | Standard library; envelope encryption pattern |
| Logging | structlog | JSON structured logging with PHI scrubbing |
| IDs | python-ulid | ULID = time-ordered + unique; prefixed per entity |
| Retries | tenacity | Declarative retry with backoff |
| HTTP client | httpx | Async-native, connection pooling |
| SSE | sse-starlette | FastAPI-compatible SSE streaming |
| Testing | pytest + pytest-asyncio | Async test support |
| Coverage | pytest-cov | ≥90% required |
| Type checking | mypy --strict | Per spec |
| Linting | ruff | Fast, comprehensive |
| Security scan | bandit | SAST for Python |
| Dependency audit | pip-audit | CVE scanning |
| Import rules | import-linter | Enforce strict layering |
| Property tests | hypothesis | Plan/planner fuzz testing |
| Dependency mgmt | uv | Per spec |

## Rejected Alternatives

| Alternative | Reason for rejection |
|---|---|
| Celery/Redis | Not in approved stack; spec bans it |
| WebSockets | Not in scope; SSE is specified |
| GraphQL | Not in scope; REST is specified |
| langchain | Not in approved stack |
| pydantic.v1 | Banned by spec |
| HS256 JWT | Banned by spec (symmetric → key compromise = all tokens compromised) |
| sklearn at runtime | Banned; numpy-only inference after offline training |
| lifelines at runtime | Banned; own Kaplan-Meier implementation required |
| pickle for persistence | Banned by spec; use JSON/SQLite/Parquet |

## Consequences

- All new dependencies require a new ADR proving no stdlib/approved alternative exists.
- pyproject.toml is the single source of truth for dependencies.
- uv.lock pins exact versions for reproducibility.

---

# ADR-002: Determinism via Injected Providers

**Date:** 2024-01-01  
**Status:** Accepted

## Context

The spec requires that same inputs always produce same outputs (Part 0.1 §6).
Time, IDs, and randomness are sources of non-determinism.

## Decision

- `datetime.now()`, `time.time()`: banned inline; use injected `Clock`.
- `uuid.uuid4()`, `ulid.new()`: banned inline; use injected `IdProvider`.
- `random.*`, `secrets.*` for business logic: banned inline; use injected `RngProvider`.
- Injected providers are singletons in production, frozen/sequential in tests.

## Consequences

- Every service/function that needs time/IDs must accept provider as parameter or DI.
- Tests can pass `FrozenClock` and `SequentialIdProvider` for determinism.

---

# ADR-003: Family Isolation in Data Access Layer

**Date:** 2024-01-01  
**Status:** Accepted

## Context

Privacy requires that users only see families they are authorised for.
The spec requires this be enforced in the data-access layer, not only the API layer.

## Decision

All repository methods that return family data accept `accessible_family_ids: list[str]`
and add a `WHERE family_id IN (...)` clause. Attempting to fetch a family not in this
list returns `FAMILY_NOT_FOUND` (not `FORBIDDEN`), to avoid enumeration attacks.

## Consequences

- API layer `authorize()` extracts family_ids from JWT and passes to repositories.
- Repositories never return data for families outside the authorized set.
- Cross-family cohort queries are limited to intersection of authorized families.

---

# ADR-004: SQLite WAL Mode and Per-Run EventLock Atomic Commits

**Status:** Accepted  

## Context

During 20-way concurrent run execution against local SQLite (`aiosqlite`), parallel DAG steps calling `EventSink.emit` concurrently raced on `run_events(run_id, seq)` primary keys, and concurrent writers caused SQLite locking errors or premature SSE stream termination when terminal `runs.status` committed before terminal `run_events` rows.

## Decision

- Configure SQLite connections with `timeout=30.0`, `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`, `PRAGMA busy_timeout=30000`, and `PRAGMA foreign_keys=ON` in `app/store/database.py`.
- Enforce strict FK insertion flush ordering across `LedgerRepository` (`create_family`, `commit_version`) and `RunRepository` (`create_run`, `save_answer`).
- Serialize per-run event persistence via `AppContainer.event_lock_for(run_id)` and commit terminal `runs.status` updates atomically inside the same DB transaction as `answer.ready` / `run.completed` / `run.failed` / `run.cancelled` / `clarification.requested` events.

## Consequences

- Eliminates `IntegrityError` and SQLite lock races under 20+ concurrent runs with zero lost SSE events.

---

# ADR-005: Pure-Stdlib Multipart Ingestion Parsing

**Status:** Accepted  

## Context

`POST /v1/families/{family_id}/ingestions` supports `multipart/form-data` file uploads (e.g., `.ped`, `.vcf`, `.csv`), while `python-multipart` is not in the pinned Part 3 Approved Stack.

## Decision

Parse `multipart/form-data` payloads in `app/api/routers/ingestions.py` using Python standard library `email.parser.BytesParser(policy=email.policy.default)` after enforcing `max_upload_bytes` on the raw request body.

## Consequences

- Zero unapproved third-party dependencies added while supporting both JSON and multipart file ingestions cleanly.


---

# ADR-004: Concurrency Serialization & Atomic Terminal Commits

**Date:** 2026-11-29  
**Status:** Accepted

## Context

Under 20+ concurrent runs with parallel DAG node execution (`F018`–`F065`), independent DB sessions appending `run_events` computed colliding `max(seq)+1` values, SQLite hit lock contention in default rollback journal mode, and committing terminal `runs.status="completed"` before appending `answer.ready`/`run.completed` could cause an SSE listener polling `cur_run.status` to close before reading the final two events.

## Decision

1. Configure SQLite engines with `connect_args={"timeout": 30.0}`, `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`, `PRAGMA busy_timeout=30000`, and `PRAGMA foreign_keys=ON`.
2. Flush parent ORM entities (`FamilyRow`, `RunRow`, `AnswerRow`, `ClaimRow`) explicitly before dependent child rows (`FamilyAccessRow`, `IdempotencyKeyRow`, `ClaimEvidenceRow`) and assign unique ULIDs to versioned SQL index rows while preserving domain IDs inside encrypted `LedgerVersionRow` snapshots.
3. Protect `run_events` writes with per-run `asyncio.Lock` (`AppContainer.event_lock_for(run_id)`) and commit terminal `update_run_state` + terminal `append_event` atomically in one transaction before `Condition.notify_all()`.

## Consequences

- Eliminates `IntegrityError` races across parallel step execution and multi-version ledger commits.
- Guarantees every SSE consumer sees `answer.ready` and `run.completed`/`run.failed` deterministically on first stream or `Last-Event-ID` reconnect.

---

# ADR-005: Semantic Color Token Enum (`UiToken`) Without Bandit False Positives

**Date:** 2026-11-29  
**Status:** Accepted

## Context

Declarative visual specifications use semantic UI tokens (`neutral_primary`, `state_verified_present`, etc.) rather than raw hex colors. Passing string literals to `token=` arguments triggered false-positive Bandit `B105`/`B106` alerts in `app/viz/`.

## Decision

Centralize semantic color tokens in `SemanticColorToken(StrEnum)` inside `app/viz/specs.py` rather than suppressing security rules globally.

## Consequences

- Preserves strict Bandit security scanning across `app/` with zero `# nosec` bypasses.


