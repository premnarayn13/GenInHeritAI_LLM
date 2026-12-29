# GenInherit Backend Architecture

## 1. Strict Layered Dependency Architecture

Dependencies point strictly downward, verified continuously by `import-linter` in [tests/architecture/test_layers.py](../tests/architecture/test_layers.py):

```text
app.api            FastAPI routers, schemas, RFC 9457 middleware, SSE streams, JWT dependencies
  |
  v
app.services       Use-case orchestration: RunService, ConversationService, IngestionService, FamilyService, JobWorker
  |
  v
app.orchestrator   Kernel (Appendix B), intent classifier, entity/follow-up resolver, YAML plan selector, narration
  |
  v
app.functions      105 registered functions (F001-F105 across 11 domain modules; never imports app.orchestrator)
  |
  +---> app.intelligence  Property graph builder, bounded subgraph queries, P01-P16 detectors
  +---> app.viz           Chart selector, 4-sweep NSGC pedigree layout, Plotly/Mermaid specs, k>=5 pooling
  +---> app.ingestion     6 format parsers, R1-R9 biological validators, 8-stage ingestion pipeline
  +---> app.fhir          FHIR R4 Bundle / FamilyMemberHistory / Observation / DiagnosticReport + CSV/JSON exports
  +---> app.clients       Protocols + mocks/adapters (BIE, Model HTTP client -> live 152M serve_model.py, Narrator HTTP client, Knowledge loader)
  |
  v
app.store          SQLAlchemy 2.x async ORM models, Alembic migrations, scope-enforcing repositories
  |
  v
app.core           Settings, clock, ULID IDs, AES-256-GCM encryption, BLAKE2b hashing, security/JWT, SSRF, resilience
```

Cross-sibling imports among `intelligence`, `viz`, `ingestion`, `fhir`, and `clients` are forbidden; structural `Protocol` definitions decouple `intelligence` and `orchestrator` from `clients`.

## 2. Run Execution Lifecycle State Machine

Validated in `app/orchestrator/domain.py`:

```text
queued -> planning -> awaiting_clarification <-> planning -> running -> completed | completed_degraded | failed | cancelled
```

1. `POST /v1/conversations/{id}/runs` requires `Idempotency-Key`, verifies `AccessScope`, stores the encrypted user message and a `queued` run, and spawns `_run_background_worker` bounded by `run_semaphore`.
2. **Admit & Understand**: Loads the encrypted `LedgerView`, prior completed run intent, prior assistant slots, and `SessionEntityRow` salience; executes 3-stage `IntentClassifier`, entity extraction, and 5-rule follow-up resolution. Unreleased `PATIENT_MEDIATED` views short-circuit safely; out-of-scope medical dosing/diagnosis requests redirect without executing genetics tools.
3. **Plan**: `build_property_graph` + `run_all_detectors` derive `insight_flags`; `PlanSelector` (`plans.yaml` + conditional rules C01-C17 + prerequisite closure + cycle detection + role policy check) produces an immutable `Plan` and `plan_hash`, emitting `plan.created`.
4. **Execute & Verify**: `Executor` runs parallel DAG groups on a write-once, 8 MB-capped `Blackboard` with per-function timeouts, `InMemoryCache`, cooperative cancellation, and `event_lock_for(run_id)` atomic `RunEventRow` persistence. Tier 1 (`BieClient`) deterministically overwrites model outputs (`F065`/`F066`).
5. **Visualise & Compose**: `select_visuals` emits up to 3 `VisualPlan` specs; core answer assembly runs `F099` role filtering -> `F102` citations -> optional de-identified `F100` LLM narrator with `F103` verification -> deterministic `F101` template fallback. Terminal status, `AnswerRow`, `ClaimRow`, `AuditLogRow`, and `answer.ready`/`run.completed` commit atomically.

## 3. Epistemic Integrity & Data Isolation

- **4 Epistemic States**: `VERIFIED_PRESENT`, `VERIFIED_ABSENT`, `STRICT_UNKNOWN`, and `CONFLICTING` remain strictly distinct; `STRICT_UNKNOWN` never collapses to `VERIFIED_ABSENT`.
- **Three-Layer Authorization**: (1) `PlanSelector` + `F099` role policy, (2) `security.authorize()` before any repository call, and (3) `scope: AccessScope` mandatory parameter and SQL family scoping in every repository (`ScopeError` 404 prevents family ID enumeration).
- **Cryptography**: Per-family 256-bit DEKs wrapped with `MASTER_DATA_KEY` (`AES-GCM`), field AAD bound to `(table, column, row_id)`, and SHA-256/BLAKE2b tamper-evident `audit_log` hash chaining.
