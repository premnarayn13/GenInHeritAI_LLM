# GenInherit Backend API Reference

All application endpoints (except `/v1/health/*` and `/metrics`) are mounted under `/v1`. Unknown JSON fields are rejected (`extra="forbid"`), all free text undergoes Unicode NFKC normalization and control-character rejection, and PHI-bearing routes emit `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, and `X-Request-ID`.

Frozen OpenAPI snapshot: [openapi.snapshot.json](../openapi.snapshot.json) (validated by `tools/check_openapi.py`).

## 1. REST Endpoints

| Method & Path | Auth / Role | Request / Query | Response / Purpose |
| :--- | :--- | :--- | :--- |
| `POST /v1/auth/token` | Public (throttled after 5 failures) | `{email, password}` | `TokenResponse` (15m RS256 access JWT + opaque refresh token) |
| `POST /v1/auth/refresh` | Public | `{refresh_token}` | Atomically rotates refresh token; returns fresh `TokenResponse` |
| `GET /v1/me` | Bearer | — | `MeResponse` (`user_id`, `role`, `family_scopes`, `cohort_scopes`, feature flags) |
| `GET /v1/registry` | Bearer | — | Role-filtered visible `RegistryEntryOut` list |
| `GET /v1/families` | Bearer | — | Accessible family summaries (de-identified for `RESEARCHER`, synthetic-only for `STUDENT`) |
| `GET /v1/families/{family_id}` | Bearer + Scope | — | Family metadata & completeness (`individual_count: "<5"` suppressed for `RESEARCHER`) |
| `GET /v1/families/{family_id}/ledger` | Bearer + Scope | `?version=` | Role-filtered ledger snapshot (pooled counts for `RESEARCHER`, redacted for released `PATIENT_MEDIATED`) |
| `GET /v1/families/{family_id}/versions` | Bearer + Scope | — | Immutable version history hashes |
| `GET /v1/families/{family_id}/pedigree` | Non-Researcher | `?version=&focus=` | NSGC deterministic `PedigreeSpec` JSON |
| `GET /v1/families/{family_id}/insights` | Non-Patient/Researcher | `?type=&status=` | Active `P01-P16` relationship pattern insights |
| `GET /v1/families/{family_id}/graph` | Non-Patient/Researcher | `?center=&radius=2` | Bounded property subgraph (capped at `MAX_SUBGRAPH_NODES` / `MAX_SUBGRAPH_EDGES`) |
| `GET /v1/families/{family_id}/graph/explain` | Non-Patient/Researcher | `?src=&dst=` | Shortest provenance path across property graph |
| `POST /v1/families/{family_id}/ingestions` | Clinician / Admin | JSON (`JsonIngestionRequest`) or `multipart/form-data` (`file`, `format`, `csv_table_type`) | `202` SHA-256 idempotent staged ingestion (`uploaded` / `needs_review` / `needs_data`) |
| `GET /v1/ingestions/{ingestion_id}` | Clinician / Admin | — | Staged ingestion status, issues, stage history, structural diff |
| `GET /v1/ingestions/{ingestion_id}/events` | Clinician / Admin | — | SSE progress stream (`ingestion.status`) |
| `POST /v1/ingestions/{ingestion_id}/commit` | Clinician / Admin | `{expected_parent_version}` | Optimistic-locked commit to immutable `version + 1` (`409` on mismatch); enqueues jobs |
| `POST /v1/ingestions/{ingestion_id}/reject` | Clinician / Admin | — | Reject staged ingestion |
| `POST /v1/conversations` | Bearer + Scope | `{family_id, title}` | `201` encrypted conversation |
| `GET /v1/conversations` | Bearer + Scope | `?family_id=&limit=50` | List user's accessible conversations |
| `GET /v1/conversations/search` | Bearer + Scope | `?family_id=&q=` | Metadata-token search (`entities_json` index) |
| `GET /v1/conversations/{conversation_id}` | Owner | — | Conversation details |
| `DELETE /v1/conversations/{conversation_id}` | Owner | — | `204` soft/scoped delete |
| `GET /v1/conversations/{conversation_id}/messages` | Owner | `?cursor=0&limit=50` | Cursor-paginated decrypted messages |
| `POST /v1/conversations/{conversation_id}/runs` | Owner + `Idempotency-Key` | `{question, options}` | `202` `{run_id, status, status_url, events_url, replayed}`; `422` `E_IDEMPOTENCY` on body mismatch |
| `GET /v1/runs/{run_id}` | Owner | — | Run status, `plan_hash`, `plan` DAG |
| `GET /v1/runs/{run_id}/events` | Owner | `?after_seq=0`, `Last-Event-ID` | Persist-first SSE replay + live tail + heartbeats |
| `GET /v1/runs/{run_id}/answer` | Owner | — | Decrypted role-filtered `AnswerBundle` with disclaimer & citations |
| `POST /v1/runs/{run_id}/clarify` | Owner | `{choice}` | Resumes `awaiting_clarification` run |
| `POST /v1/runs/{run_id}/cancel` | Owner | — | Cooperative cancellation (`cancelled` or `cancelling`) |
| `POST /v1/runs/{run_id}/exports` | Owner | `{format: json\|csv\|fhir}` | Exports JSON, formula-neutralized CSV, or FHIR R4 Bundle |
| `GET /v1/claims/{claim_id}/provenance` | Owner | — | Claim text, confidence basis, plan hash, and `ClaimEvidenceRow` links |
| `GET /v1/admin/audit/verify` | Admin | — | Verifies entire BLAKE2b hash-chained `audit_log` |
| `GET /v1/admin/jobs` | Admin | — | Lists background queue jobs (`insight_recompute`, `cache_invalidate`, `audit_verify`) |
| `GET /v1/health/live` | Public | — | `{"status": "alive"}` |
| `GET /v1/health/ready` | Public | — | DB connectivity, downstream health (`healthy`/`degraded`), knowledge snapshot ID |
| `GET /metrics` | Internal network | — | Prometheus exposition (`text/plain; version=0.0.4`) |

## 2. SSE Streaming & Replay Contract

Every event emitted during a run is committed to `run_events(run_id, seq)` first under `event_lock_for(run_id)` and streamed in canonical single-line JSON framing:

```text
id: 1
event: run.started
data: {"conversation_id":"cnv_...","role":"CLINICIAN"}
```

All 16 event types defined in `EventType`:
- Lifecycle: `run.started`, `phase.started`, `entities.resolved`, `clarification.requested`, `plan.created`, `answer.ready`, `run.completed`, `run.failed`, `run.cancelled`, `heartbeat`
- Step trace (strictly redacted; never includes inputs/outputs): `step.started`, `step.completed`, `step.failed`, `step.skipped`
- Output deltas: `visual.ready`, `narrative.delta`

## 3. RFC 9457 Error Taxonomy

All errors serialize as `application/problem+json` without stack traces or ledger PHI (`E_INTERNAL` suppresses `detail` and `extra`):

| Code | HTTP | Code | HTTP |
| :--- | :-: | :--- | :-: |
| `E_AUTH` | 401 | `E_RATE` | 429 (`Retry-After`) |
| `E_POLICY` | 403 | `E_TIMEOUT` | 504 |
| `E_SCOPE` | 404 | `E_CONTRACT` | 500 |
| `E_VALIDATION` | 422 | `E_TIER1` / `E_TIER2` / `E_LLM` | 502 |
| `E_IDEMPOTENCY` | 422 | `E_RESOURCE` | 413 |
| `E_CONFLICT` | 409 | `E_BUDGET` | 504 |
| `E_SLOT` / `E_DATA` | 200 | `E_INTERRUPTED` | 503 |
| `E_INTERNAL` | 500 | | |

## 4. Downstream Tier 2 Model HTTP Contract (`serve_model.py`)

When `MODEL_MODE=http`, `HttpModelClient` (`app/clients/mock_model.py`) calls the Phase-2 FastAPI service (`Phase-2_Model_Training/serve_model.py`) with optional `Authorization: Bearer <MODEL_API_KEY>`:

| Method & Path | Purpose |
| :--- | :--- |
| `GET /health` | Returns `{"healthy": true, "rung": "152M", "loaded_adapters": N}` |
| `POST /adapters/load` | Loads/caches family adapter handle (`family_id`, `version`, `handle_id`, `cached`) |
| `POST /generate` | Runs real `GenInheritBase` forward pass with forbidden-token masking; returns `Draft` (`deduction.posteriors` as JSON array) |
| `POST /repair` | Applies Tier 1 BIE `deterministic_overrides` to `draft.deduction.conclusion` |
