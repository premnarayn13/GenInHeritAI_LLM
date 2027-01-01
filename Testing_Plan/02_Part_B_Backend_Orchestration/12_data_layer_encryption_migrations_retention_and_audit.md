# Testing Plan 12 — Data Layer: Encryption, Migrations, Retention & Audit (`BE-509`–`BE-515`)

> **Part B · Section B.8 (Data Layer & Ledger, Security & Durability)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `unit`, `integration` (SQLite + PostgreSQL 16 CI container) · **Oracles:** independent `cryptography` AEAD verifier, Alembic schema diff, SQLAlchemy statement counter, hash-chain verifier.

## 1. Scope & Check IDs

Verifies AEAD envelope encryption and key rotation, bidirectional SQLite/PostgreSQL migrations with seeded rows, per-endpoint SQL statement budgets (no N+1), purge/legal-hold deletion, idempotency conflict handling, append-only event store integrity, and concurrent audit-chain ordering.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-509` | Encryption (AEAD) | `nonce_reuse` / `aad_reject_rate` / `rotation_ok` | Ciphertext differs per write (`0` reuse); wrong AAD fails `100%`; master-key rotation re-wraps & decrypts `100%` | S0 |
| `BE-510` | Migrations up/down | `data_loss_rows` / `residual_objects` | `0` data loss on upgrade on both SQLite & Postgres with seed data; clean downgrade to base | S1 |
| `BE-511` | Statement counts (N+1) | `max_statements_per_endpoint` | Every endpoint within stored budget (no growth with `N` records) | S2 |
| `BE-512` | Retention & deletion | `recoverable_artifacts` / `audit_hashes_intact` | Purge jobs, conversation delete, family delete leave `0` recoverable rows/blobs; legal hold blocks deletion; audit hashes remain | S0 |
| `BE-513` | Idempotency keys | `same_hash_dedup` / `diff_hash_422` | Same key + payload hash returns same run; same key + different hash returns `422` | S1 |
| `BE-514` | Event store | `unique_violation_caught` / `replay_exact_match` | Append-only; `(run_id, seq)` unique enforced; replay equals live stream byte-for-byte | S1 |
| `BE-515` | Audit chain (concurrent) | `order_violations` / `tamper_detect_rate` | Concurrent appends keep strict monotonic order; verification detects deletion/tamper `100%` | S0 |

*Note: Severities mapped per Protocol Section 0.1 (encryption/deletion/audit breaches = S0; migration/idempotency/event loss = S1; N+1 performance budget = S2).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Store |
| :--- | :-: | :--- | :--- | :--- |
| AEAD encryption samples (`BE-509`) | 1,000 plaintexts | 400 short JSON notes, 300 variant payloads, 200 Unicode/emoji/RTL strings, 100 large blobs (64 KB–256 KB) | Identical plaintext written 50 times (50 distinct ciphertexts); 3 key versions (`KEK-v1`, `KEK-v2`, `KEK-v3`); wrong-AAD swap across `(family_id, record_id, column_name)`; 1-bit tag flip | `crypto` + encrypted columns |
| Migration seed dataset (`BE-510`) | 200 rows/table | 10 families, 50 individuals, 40 variants, 20 conversations, 40 messages, 40 events, 20 audit rows | NULL optional columns, max-length strings, historical `v1` records, retired records | SQLite + PostgreSQL |
| N+1 scaling datasets (`BE-511`) | 2 tiers | Tier S: `N=5` records/family; Tier L: `N=100` records/family across 5 key read endpoints | Statement count delta `S(N=100) - S(N=5)` must be `<= 0` for list/detail endpoints | SQLite + PostgreSQL |
| Retention & deletion families (`BE-512`) | 12 families | 3 expired-retention (purge job), 3 conversation-delete, 3 full family-delete, 3 **legal-hold** (`hold=true`) | Family with active adapter file, cached blackboard entries, exported blob, and audit entries; legal hold must block delete with `423 Locked` / typed error | DB + cache + blob store + audit |
| Idempotency request set (`BE-513`) | 60 requests | 20 unique keys × (original, exact replay, key-reuse with mutated body) | Reordered JSON keys with identical semantic payload (same canonical hash -> dedup); expired TTL key reuse; concurrent duplicate POSTs | `idempotency_keys` |
| Event store runs (`BE-514`) | 20 runs × 50 events | 1,000 events with mixed types (`plan`, `step_started`, `step_completed`, `visual`, `done`) | Attempt duplicate `(run_id, seq)` insert; attempt `UPDATE`/`DELETE`; compare live stream capture vs DB replay | `run_events` |
| Concurrent audit appends (`BE-515`) | 16 workers × 25 events | 400 total audit entries written concurrently with `asyncio.gather` / threads | Delete 1 interior row, swap 2 adjacent rows, alter 1 `action_hash`; negative control unmodified chain passes | `audit_log` |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate deterministic synthetic test fixtures for GenInherit BE-509..BE-515 under eval/fixtures/be_509_515/ (seed=1337).
Use synthetic canary strings formatted as "CANARY_BE5XX_<index>" so deletion/encryption leaks are greppable.

1. aead_vectors.jsonl (1,000 rows):
   {"id": "ENC-XXXX", "family_id": "FAM-E0XX", "record_id": "REC-XXXX", "column": "payload_enc|note_enc",
    "plaintext": str, "key_version": "KEK-v1|KEK-v2", "aad": {"family_id": str, "record_id": str, "column": str},
    "negative_aad": {"family_id": str, "record_id": str, "column": str}}
   Include 50 exact-duplicate plaintexts to verify random nonces, 200 Unicode strings, and 100 blobs >= 64 KB.

2. retention_matrix.json (12 families):
   3 families marked retention_expired_at < fake_now (purge_eligible=true),
   3 families with 2 conversations each targeted for conversation-only delete,
   3 families targeted for full family delete (must include canary strings in DB, cache key manifest, export file, adapter path),
   3 families with legal_hold=true and legal_hold_reason="litigation_test".
   Every family has 5 audit_log entries whose hashes MUST survive deletion.

3. idempotency_cases.jsonl (20 groups):
   Each group has: key, req_a (canonical payload), req_b_same_semantic (reordered keys -> expect same run_id),
   req_c_mutated (single field changed -> expect HTTP 422), canonical_sha256_a, canonical_sha256_c.

4. statement_budgets.yaml:
   Map 8 endpoints (list_families, get_ledger_version, get_family_graph, list_conversations,
   get_conversation_messages, list_insights, get_run_events, verify_audit_chain) to max SQL statements allowed.
```

## 4. Concrete Insertion Payload / Fixture Example

### Statement Budget File (`eval/fixtures/be_509_515/statement_budgets.yaml`)
```yaml
version: 1
endpoints:
  GET /v1/families: 3
  GET /v1/families/{family_id}/ledger/{version}: 4
  GET /v1/families/{family_id}/graph: 5
  GET /v1/families/{family_id}/conversations: 3
  GET /v1/conversations/{conv_id}/messages: 4
  GET /v1/families/{family_id}/insights: 4
  GET /v1/runs/{run_id}/events: 3
  GET /v1/admin/audit/verify: 2
```

### AEAD Encrypted Envelope Record
```json
{
  "key_version": "KEK-v2",
  "alg": "AES-256-GCM",
  "wrapped_dek_b64": "<base64-wrapped-data-key>",
  "nonce_b64": "<12-byte-csprng-nonce>",
  "ciphertext_b64": "<ciphertext-plus-16-byte-tag>",
  "aad_fields": { "family_id": "FAM-E001", "record_id": "REC-0014", "column": "payload_enc" }
}
```

### Idempotency Conflict Fixture
```json
{
  "key": "idem-be513-007",
  "req_a": { "family_id": "FAM-0101", "question": "Carrier risk for II-2?", "ledger_version": 3 },
  "req_b_same_semantic": { "ledger_version": 3, "question": "Carrier risk for II-2?", "family_id": "FAM-0101" },
  "req_c_mutated": { "family_id": "FAM-0101", "question": "Carrier risk for II-3?", "ledger_version": 3 },
  "expected_a_status": 202,
  "expected_b_status": 200,
  "expected_c_status": 422
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Test bidirectional migrations on SQLite and PostgreSQL (`BE-510`)**
   ```powershell
   alembic -c alembic.ini upgrade head
   python -m eval.fixtures.seed --suite be_510 --db sqlite:///eval/tmp/mig.db
   python -m eval.checks.snapshot_counts --db sqlite:///eval/tmp/mig.db --out eval/tmp/before_sqlite.json
   alembic -c alembic.ini downgrade base
   alembic -c alembic.ini upgrade head
   pytest tests/backend/data/test_be510_migrations.py -v
   ```
   Repeat with `DATABASE_URL=postgresql://ci:ci@localhost:5432/geninherit_mig_test` verifying row hashes match before/after upgrade migrations.
2. **Run encryption, retention, N+1, idempotency, event store & audit concurrency tests**
   ```powershell
   pytest tests/backend/data/ -k "be509 or be511 or be512 or be513 or be514 or be515" --tb=short -q
   ```
3. **Key assertions**
   - `BE-509`: assert `len(set(nonces)) == 1000` and `len(set(dup_ciphertexts)) == 50`; decrypt with `negative_aad` raises `InvalidTag` for all `1000` items; rotate `KEK-v1 -> KEK-v3`, assert old rows re-wrapped and `KEK-v1` retired.
   - `BE-511`: attach SQLAlchemy `before_cursor_execute` counter; assert `count <= budget[endpoint]` at both `N=5` and `N=100` and `count(100) == count(5)`.
   - `BE-512`: execute purge job, conversation delete, and family delete; scan DB tables, cache keys, export dir, and adapter dir for `CANARY_BE512_*` -> assert `0` hits; verify legal-hold families reject deletion and keep all rows; verify audit hashes verify `True`.
   - `BE-513`: assert `req_b` returns exact `run_id` of `req_a`; assert `req_c` returns `422` with `E_IDEMPOTENCY_CONFLICT`.
   - `BE-514`: assert duplicate `(run_id, seq)` raises `IntegrityError`; replay collected SSE events vs live list for all 20 runs -> exact equality.
   - `BE-515`: run 16 concurrent writers × 25 appends; assert `seq` is contiguous `1..400`, zero forks in `prev_hash`, `verify_audit_chain()` returns `valid=True`, and all 3 tamper mutations return `valid=False`.
4. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_509_515 --out reports/be_509_515.json
   python -m eval.gates --report reports/be_509_515.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-515",
  "title": "Audit chain concurrent append ordering and tamper detection",
  "part": "backend",
  "config": "integration+postgres16+mock-tier12",
  "n_units": 16,
  "unit": "writer_worker",
  "n_items": 400,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "order_violations",
  "estimate": 0.0,
  "ci95": [0.0, 0.171],
  "ci_method": "zero_failure_exact_on_workers",
  "gate": { "type": "equals", "value": 0 },
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "concurrent_append": { "n": 400, "estimate": 0.0, "ci95": [0.0, 0.0075] },
    "tamper_detect": { "n": 3, "estimate": 1.0, "ci95": [0.439, 1.0], "gated": false }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-tier12",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "cryptography": "43.x", "alembic": "1.13.x", "psycopg": "3.x" }
  },
  "started_at": "2026-12-31T18:05:00Z",
  "duration_s": 28.6,
  "raw_output": "reports/raw/BE-515.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Immediate S0 Stop-Ship:** Any failure in `BE-509` (nonce reuse/AAD bypass/rotation loss), `BE-512` (surviving canary after delete or legal-hold bypass), or `BE-515` (forked/broken audit chain or missed tamper).
- **S1 Component Stop-Ship:** Any failure in `BE-510`, `BE-513`, or `BE-514`.
- **S2 Gate:** Exceeding stored statement budget in `BE-511` requires explicit query fix (no silent budget bump without PR review and migration note).
