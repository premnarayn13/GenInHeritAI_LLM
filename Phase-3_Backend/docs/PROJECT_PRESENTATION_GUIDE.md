# GenInherit Backend — Complete Project & Presentation Guide

This guide explains **what was built**, **why it was designed this way**, **how every layer works end to end**, and **how to answer tough technical questions** during a project presentation or review.

---

## 1. What Is This Backend? (The Big Picture)

**GenInherit** is a **clinical genomics & pedigree inheritance decision-support backend**.  
It lets clinicians, researchers, students, and patients (with care-team release) ask questions about a family's genetic history, inspect pedigree trees, ingest lab files, discover hidden inheritance patterns, and export standards-compliant reports — **without ever letting an AI model invent or hallucinate biological facts.**

> **Core Rule:** *Decision support only — never diagnosis, never treatment or dosing.* Every answer carries a mandatory disclaimer, verified citations, and strict separation between **observed facts**, **inferred hypotheses**, and **unknowns**.

---

## 2. The Three-Tier Intelligence Model (How Truth Is Protected)

Most AI apps send raw user data to one large LLM and hope it gets the math right. GenInherit splits intelligence into **three strict tiers** so neural models **can never override biological or mathematical truth**:

| Tier | What It Is | What It Does | Example |
| :--- | :--- | :--- | :--- |
| **Tier 1: Biology Engine (BIE)** | Deterministic algorithms (`BieClient`: `InProcessBieClient` process pool / `MockBieClient`) | Computes exact kinship ($\phi$), inbreeding ($F$), Mendelian probabilities, genotype peeling posteriors, de novo gates (`G1–G5`), and falsification lattices (`F047–F060`). | Computes $\phi(\text{cousins}) = 1/16$ and flags `AUTOSOMAL_DOMINANT` as `IMPOSSIBLE` if both parents are `VERIFIED_ABSENT`. |
| **Tier 2: Specialist Model** | Fine-tuned GenInherit neural model over HTTP (`ModelClient` + per-family cached LoRA adapter) | Generates structured deduction drafts (`F063`) using BioDSL tokens + side channels (`F062`), constrained by forbidden-token masks (`F064`). | Drafts structured reasoning favoring `DE_NOVO` or `AUTOSOMAL_RECESSIVE` with calibrated confidence. |
| **Tier 3: Orchestrator & Optional Narrator** | Deterministic DAG Planner + Auditor (`F065–F066`, `F099–F105`) | **Overwrites** any Tier 2 deterministic mismatch using Tier 1 truth, enforces role rules (`F099`), scrubs PHI (`F006`), optionally calls an external narrator LLM (`F100`), audits numbers & reading level (`F103`), or falls back to safe templates (`F101`). | If Tier 2 says `"confidence 0.99"` or treats an untested parent as `VERIFIED_ABSENT`, `F065/F066` **rejects and overwrites** it with Tier 1's exact value before the user ever sees it. |

### Concrete Example: What Happens If the AI Model Fails or Lies?
1. **Scenario A (Model lies about an untested person):** Suppose `I-2` was never tested (`STRICT_UNKNOWN`). If a buggy/compromised model treats `I-2` as negative (`VERIFIED_ABSENT`), `F065` (`self_verify_audit`) catches the epistemic violation and `F066` (`repair_pass`) overwrites the claim with Tier 1 output.
2. **Scenario B (Model server crashes or times out):** Because `F063` is marked `degradable=True`, the run **does not crash**. Tier 1 still returns the exact inheritance lattice, probabilities, and a `model_unavailable` caveat (`completed_degraded`).

---

## 3. Clean Layered Architecture

The codebase under `app/` enforces **strict one-way downward imports**, tested automatically on every run by `import-linter` (`tests/architecture/test_layers.py`):

```text
app/api/           FastAPI routes, Pydantic v2 schemas, RFC 9457 errors, SSE streaming, JWT auth
   │
   ▼
app/services/      Use-case workflows (RunService, ConversationService, IngestionService, FamilyService, JobWorker)
   │
   ▼
app/orchestrator/  DAG Executor, Blackboard, Planner, Intent Classifier, Entity/Follow-up Resolver, Narration
   │
   ▼
app/functions/     105 registered domain functions (F001–F105) — NEVER imports orchestrator
   │
   ├──► intelligence/   Property graph, bounded subgraphs, 16 pattern detectors (P01–P16)
   ├──► viz/            Chart selector, 4-sweep NSGC pedigree layout, Plotly/Mermaid specs, k>=5 pooling
   ├──► ingestion/      6 file parsers, R1–R9 biological rules, 8-stage ingestion pipeline
   ├──► fhir/           FHIR R4 Bundle + formula-safe CSV + JSON exporters
   └──► clients/        Protocols + real/mock adapters (BIE, Model, Narrator, Knowledge)
   │
   ▼
app/store/         SQLAlchemy 2.x async ORM (28 tables), Alembic migrations, scope-enforcing repositories
   │
   ▼
app/core/          Frozen Settings, Clock, ULID IDs, AES-256-GCM encryption, BLAKE2b hashing, JWT/Argon2id, SSRF, Circuit Breaker
```

**Why this matters:** No SQL query can bypass `AccessScope`, no domain function can hijack execution planning, and sibling modules (`viz`, `ingestion`, `intelligence`, `fhir`) stay decoupled via structural Python `Protocol`s.

---

## 4. End-to-End Flow: Tracing a Real Question Step by Step

Suppose a **Clinician** asks:  
> **"How did II-1 inherit BRCA1 c.5266dup?"**

1. **API Admission & Idempotency (`POST /v1/conversations/{id}/runs`)**
   - Requires a `Bearer` RS256 JWT and an `Idempotency-Key` header.
   - Same key + same question -> replays existing `run_id` safely.
   - Same key + **different** question -> fails closed with `422 E_IDEMPOTENCY`.
   - Saves the encrypted user message and a `queued` run, immediately returning `202 Accepted` with `events_url`.

2. **Understand Phase (Intent + Entities + Follow-Up Memory)**
   - **3-Stage Intent Classifier** (`app/orchestrator/intents.py`): Safe-redirect rules (`OUT_OF_SCOPE` for clinical prescribing/dosing) -> deterministic domain regex rules -> pure-NumPy TF-IDF + Logistic Regression weights (`intent_weights.json`, `macro-F1 >= 0.95`). Classifies this as **`T03`** (Deduce inheritance mode).
   - **Entity Extraction** (`app/orchestrator/entities.py`): Extracts `individuals=["II-1"]`, `genes=["BRCA1"]`, `variants=["c.5266dup"]`.
   - **Ambiguity Gate**: If someone types `"hmm"`, low confidence triggers `awaiting_clarification` and emits `clarification.requested` with quick-reply chips (`T01`, `T03`, `T05`), pausing until `POST /v1/runs/{id}/clarify`.
   - **Follow-up Memory Example**: If the next message is **"What about II-2?"**, `resolve_followup()` (Rule 3 ellipsis) pulls the prior run's `T03` intent and `BRCA1 c.5266dup` context from `SessionEntityRow` salience — no clarification needed!

3. **Plan Phase (`PlanSelector` + `plans.yaml`)**
   - Property graph + 16 detectors compute `insight_flags` (e.g., `has_consanguinity`, `has_untested`, `mitochondrial`).
   - `PlanSelector` selects from the **105-function registry**:
     - Always runs the **14 envelope functions** (`F001–F005`, `F007–F010`, `F012`, `F099`, `F102`, `F103`, `F105`).
     - Picks `T03` base functions + conditional overlays (`C01–C17`, e.g., adds `F057` if mitochondrial, `F031` if consanguinity), capped at 8 functions (or 12 in `deep_mode`).
   - `build_plan()` computes dependency closure, verifies every role permission, checks for cycles, hashes the plan (`plan_hash`), and emits **`plan.created`** (powering the frontend's "Pondering / Reasoning Steps" UI before execution starts).

4. **Execute Phase (Parallel DAG + Persist-then-Stream SSE)**
   - `Executor` runs independent layers concurrently using `asyncio.gather`, backed by a write-once **8 MB `Blackboard`** and content-hashed `InMemoryCache`.
   - Each step emits `step.started` -> `step.completed` (redacted: **never leaks inputs or outputs**, only `title`, `op`, `duration_ms`, `cached`).
   - Every event is persisted to `run_events` under a per-run `event_lock_for(run_id)` **before** waking SSE listeners. If the user's browser disconnects and reconnects with `Last-Event-ID: 4`, the server replays events `5..N` seamlessly without losing a single frame or cancelling the run.

5. **Visualise & Compose Phase**
   - `select_visuals()` (`app/viz/selector.py`) selects up to 3 declarative specs (`PedigreeSpec`, `PlotlySpec`, Mermaid/ReactFlow `GraphSpec`, `TableSpec`). Raw hex colors (`#ff0000`) and script URLs (`javascript:`, `http://`) are rejected at schema validation time (`app/viz/specs.py`), using semantic UI tokens (`state_verified_present`, `status_impossible`) instead.
   - `F099` (`role_policy_filter`) strips forbidden fields per role.
   - `F102` attaches `[claim_1_...]` provenance citations.
   - If `narrator_enabled` AND the family is **synthetic**, `F006` replaces person IDs with `PERSON_1..N` slots and removes free text before calling `F100`.
   - `F103` (`uncertainty_language_enforcer`) verifies every number in the narrative exists in structured claims, checks hedging words (`"consistent with"`, `"estimated"`), blocks prescriptive phrases (`"definitely"`, `"prescribe"`), and enforces Flesch-Kincaid Grade $\le 9.0$ for `PATIENT_MEDIATED`. If `F100` fails any check, **`F101` (`template_narrator`)** takes over deterministically.
   - Terminal status, `AnswerRow`, `ClaimRow`, `AuditLogRow` (BLAKE2b hash-chained), `answer.ready`, and `run.completed` commit **atomically in one DB transaction**.

---

## 5. Key Capabilities Beyond Q&A

### A. 4-Role Access Control (With Concrete Examples)
| Role | What They Can See | Concrete Example |
| :--- | :--- | :--- |
| **`CLINICIAN`** | Full individual records, evidence provenance, VAF, variants, insights, pedigree, FHIR/CSV/JSON exports. | Sees `II-1 BRCA1 c.5266dup HET (VAF 0.49, Lab L1)` and cascade testing plan (`F086`). |
| **`STUDENT`** | Same clinical/educational tools, **sandbox/synthetic families ONLY**. | Trying to open a real patient family returns `403 PolicyError`. |
| **`RESEARCHER`** | **De-identified aggregate views ONLY** (`k >= 5` small-cell suppression with complementary suppression). | `/ledger` returns pooled counts (`<5` suppressed); `/pedigree` and `/graph` return `403`. |
| **`PATIENT_MEDIATED`** | Simplified plain-language view (`FK grade <= 9.0`) **only after care-team release** (`released_view=True`), VAF & lab internals hidden. | Before release, asking a question returns `"Your care team has not released this result yet"`. |

### B. 8-Stage Family Data Ingestion (`app/ingestion/`)
- Supports **6 formats**: `GENINHERIT_JSON`, `PHENOPACKET`, `PED`, `CSV` (`individuals`/`variants`/`phenotypes`), `VCF` ($\le 5000$ records), and `FHIR_R4`.
- Rejects XML/XXE, JSON depth $> 20$, uploads $>$ `max_upload_bytes`, and **neutralizes CSV formula injection** (`=CMD|...` prefixed with `'`).
- Runs biological rules `R1–R9` (DAG cycles, sex-parent consistency, duplicate IDs, Minimum Viable Context gate) and tags epistemic states (`STRICT_UNKNOWN` never silently becomes `VERIFIED_ABSENT`).
- `POST /ingestions/{id}/commit` uses optimistic locking (`expected_parent_version`), returning `409 Conflict` on concurrent edits, creates immutable `version + 1`, and enqueues `insight_recompute` + `cache_invalidate` background jobs.

### C. Relationship Intelligence (`P01–P16`)
Constructs an in-memory property graph (`Individual`, `Variant`, `Phenotype`, `Evidence`) and runs 16 deterministic detectors: e.g., `P01` vertical transmission, `P03` male-to-male transmission (falsifies X-linked), `P05` consanguinity loops, `P07` anticipation in repeat genes, `P11` phenotype-genotype discordance, `P12` untested relative gaps, and `P16` Mendelian discrepancies.

---

## 6. Tech Stack Choices: Why This & Why Not That?

| Concern | Chosen Tech | Why We Chose It (and Why Not Alternatives) |
| :--- | :--- | :--- |
| **Web & Validation** | **FastAPI + Pydantic v2** | Async-native, strict `extra="forbid"` schemas, auto-OpenAPI (`openapi.snapshot.json` diff-checked). Chosen over Flask (no native async/typing) and Django (heavyweight ORM mismatch). |
| **Background Queue & Live Streams** | **SQLAlchemy DB Outbox + Starlette `StreamingResponse`** | Zero external Redis/Celery/RabbitMQ dependency! Persist-then-stream `run_events` works across workers, survives reconnects via `Last-Event-ID`, and keeps ops simple. |
| **Database** | **SQLAlchemy 2.x Async + Alembic (`asyncpg` prod / `aiosqlite` WAL dev)** | Single codebase runs identically on PostgreSQL 16 (with Row-Level Security) and local SQLite WAL (`busy_timeout=30000`, `foreign_keys=ON`). |
| **Auth & Encryption** | **PyJWT (`RS256`/`ES256`) + `argon2-cffi` + `AESGCM`** | Asymmetric JWTs with `kid` key rotation (`HS256` & `alg=none` banned so one leaked verifier key can't forge tokens); per-family DEKs with AAD bound to `(table, column, row_id)`. |
| **ML & Survival Math** | **Pure NumPy JSON weights + own Kaplan-Meier** | **No `pickle` at runtime** (prevents deserialization RCE) and no heavy runtime `scikit-learn` or `lifelines` dependencies (`lifelines` used only in tests to prove exact numerical match). |
| **Multipart Uploads** | **Stdlib `email.parser.BytesParser`** | Avoided adding unpinned `python-multipart` while still supporting `.ped`/`.vcf`/`.csv` file uploads safely (ADR-005). |
| **Orchestration** | **Custom Deterministic Kernel (`105` functions)** | Chosen over `langchain` / autonomous agents: medical decision support must be **100% reproducible** (`plan_hash`), policy-checked, and auditable. |

---

## 7. Presentation Q&A Cheat Sheet (Likely Questions & Strong Answers)

1. **"How do you prevent the AI from hallucinating medical or genetic facts?"**
   - Three safeguards: (1) Deterministic biology comes only from **Tier 1 (`BieClient`)**, which overwrites any deterministic field from Tier 2 (`F065`/`F066`); (2) **`F103`** audits every number in the final text against stored claim numbers and enforces uncertainty wording; (3) **`STRICT_UNKNOWN`** is an explicit first-class state that can never be coerced into `VERIFIED_ABSENT`.
2. **"Why build 105 small functions instead of letting an LLM write Python or SQL?"**
   - Small typed functions allow static role allow-listing (`CRSP`), canonical JSON caching, parallel DAG execution, per-function timeouts, exact provenance citations (`claim_evidence`), and deterministic `plan_hash` auditing.
3. **"What happens if the user closes their browser tab during a long analysis?"**
   - Runs execute in decoupled background `asyncio` tasks bounded by a semaphore and persist every event to `run_events` first. Reconnecting with `Last-Event-ID` replays missed events and seamlessly tails the rest of the stream.
4. **"How do you protect patient privacy (PHI)?"**
   - Field-level `AES-256-GCM` encryption with per-family keys, `structlog` PHI scrubbing on all logs, `inputs`/`outputs` stripped from SSE events, `ScopeError (404)` to block IDOR enumeration, `k >= 5` small-cell suppression for researchers, and slot-only de-identification (`F006`) if the external narrator is enabled for synthetic families.
5. **"Why did you use SQLite WAL + `event_lock_for(run_id)`?"**
   - Parallel DAG steps emit events concurrently via `asyncio.gather`. Without `event_lock_for(run_id)` and atomic commit of terminal status + terminal event, concurrent writes race on `(run_id, seq)` or let SSE readers exit before `run.completed` is written (ADR-004).
6. **"How do you verify nothing broke when making changes?"**
   - A strict 7-part CI gate: `ruff` (lint + format), `mypy --strict` across all 94 app modules, `import-linter` layer checks, `bandit` + `pip-audit`, `check_registry.py` (105 functions + acyclic DAG), `check_openapi.py` (frozen schema match), and `pytest --cov` ($\ge 90\%$ global, $100\%$ on security/kernel/validators/pooling).

---

## 8. Verified Impact & Metrics Summary

- **105 registered domain functions** (`READ: 13`, `COMPUTE: 50`, `INFER: 2`, `VERIFY: 18`, `SEARCH: 9`, `RENDER: 8`, `COMPOSE: 5`), **48 role $\times$ intent golden plans**, and **16 relationship pattern detectors** (`P01–P16`).
- **92.45% total test coverage** (exceeding the 90% floor) with **100% coverage** on `core/security.py`, `orchestrator/{planner,executor,audit,canon,events}.py`, `ingestion/validators.py`, and `viz/pooling.py`.
- **Zero security/lint/type findings** (`ruff`, `mypy --strict`, `bandit`, `pip-audit`, `import-linter`).
- **Performance verified against Part 16.2 budgets**: Registry load `79.14 ms` (<500 ms), Planner p95 `2.058 ms` (<50 ms), Kaplan-Meier 5,000 obs `13.95 ms` (<100 ms), 70-node pedigree layout `21.16 ms` (<150 ms), and **20 concurrent E2E runs** completing with **0 lost events** and **0 5xx errors**.

