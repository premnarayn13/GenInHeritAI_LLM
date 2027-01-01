# Testing Plan 11 — Data Layer: Ledger Immutability & Temporal Views (`BE-501`–`BE-508`)

> **Part B · Section B.8 (Data Layer & Ledger, Core Integrity)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `unit`, `integration` (SQLite + PostgreSQL CI service container) · **Oracles:** fake clock, fake UUIDs, independent hash recomputer, reference `Scope` AST inspector.

## 1. Scope & Check IDs

Verifies tenant/family scope enforcement, append-only ledger immutability, bi-temporal version visibility, normalisation identity, optimistic concurrency, snapshot isolation, and content-hash chain tamper detection.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-501` | Repository scope introspection | `unscoped_public_methods` | `0` exceptions; every public method of every family-owned repository requires a `Scope` parameter | S0 |
| `BE-502` | Cross-family access attempts | `cross_family_rows_returned` / `status_match` | `0` rows leaked; `404` or `403` per route contract on every repo & route | S0 |
| `BE-503` | Ledger immutability | `mutation_succeeded_count` | Blocked on both app layer (no UPDATE/DELETE methods) and DB layer (PostgreSQL trigger raises error) | S0 |
| `BE-504` | Temporal views | `visibility_mismatch_count` | `0` mismatches: record visible at `V` iff `first_version <= V < retired_version` (property test) | S1 |
| `BE-505` | Commit-then-read identity | `roundtrip_diff_count` | `0` diffs: committed content equals normalised input (property test) | S1 |
| `BE-506` | Optimistic concurrency | `winner_count` / `loser_status` | Exactly `1` commit succeeds, loser returns `409 Conflict` | S1 |
| `BE-507` | Snapshot isolation | `version_drift_count` | `0` drifts: run reads its start version even after ledger advances mid-run | S1 |
| `BE-508` | Content-hash chain recompute | `valid_chain_ok` / `tamper_detected` | Unmodified chain verifies `100%`; any single-byte/row tamper detected `100%` | S0 |

*Note: Severities mapped from Protocol Section 0.1 (scope/isolation/immutability/hash-chain breaks = S0 stop-ship; silent temporal/concurrency/identity corruption = S1 component stop-ship).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Store |
| :--- | :-: | :--- | :--- | :--- |
| Family tenants (`families`) | 10 | 2 clinician orgs × 5 families (`FAM-0101`..`FAM-0110`), 1 research-cohort-only family, 1 student-sandbox synthetic family | `FAM-0109` empty ledger (`v0`); `FAM-0110` archived/read-only | `families` |
| Versioned ledger histories (`BE-504`, `BE-505`) | 100 histories | 50 simple linear (1–10 versions), 30 branching/retired-readded (10–30 versions), 20 high-churn (30–60 versions) | Records added and retired at exact same version `v`; record retired then re-inserted with new `record_id`; `retired_version = NULL` (active); `V = 0`, `V = first_version`, `V = retired_version - 1`, `V = retired_version`, `V = latest + 5` | `ledger_records`, `ledger_versions` |
| Cross-family probe matrix (`BE-502`) | 60 probes | 10 repos × 6 probe types (own, sibling-org, other-org, deleted, non-existent, forged `Scope`) | Forged `Scope` with mismatched `org_id` + valid `family_id`; SQL-wildcard `FAM-%`; case-variant `fam-0101` | API + repo layer |
| Concurrent commit pairs (`BE-506`) | 50 pairs | 25 disjoint-record commits, 25 conflicting-record commits on same `parent_version_hash` | 3-way race (1 winner, 2 `409`s); retry with updated `parent_version_hash` succeeds | `ledger_versions` |
| Snapshot isolation runs (`BE-507`) | 30 runs | 10 × 1-step advance, 10 × 5-step advance, 10 × record-retirement mid-run | Retiring the exact proband variant while run is between `F020` and `F040` | `runs` + `ledger_versions` |
| Tamper fixtures (`BE-508`) | 24 mutated chains | 4 × payload byte flip, 4 × `prev_hash` edit, 4 × middle version deleted, 4 × version reordered, 4 × `content_hash` recomputed locally without updating successor, 4 × genesis altered | Valid 50-version negative control chain (must verify `True`); empty `v0` chain | `ledger_versions` |
| Scope-introspection inventory (`BE-501`) | All repos | Every class inheriting `FamilyRepository` (target ≥ 8 repositories, ≥ 40 public methods) | Negative fixture: fake `UnsafeRepo.list_all(limit: int)` must fail the scanner | AST / unit |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating deterministic synthetic evaluation fixtures for GenInherit Part B data-layer tests (BE-501..BE-508).
Output JSONL files under eval/fixtures/be_50x/ using seed=1337. Do NOT include any real PHI.

1. families.jsonl (10 rows):
   Schema: {"family_id": "FAM-01XX", "org_id": "ORG-A|ORG-B", "tier": "clinical|sandbox|cohort",
            "status": "active|empty|archived", "owner_user_id": "USR-...", "members": [{"user_id": "...", "role": "clinician|counsellor|patient|researcher|student"}]}
   Include 1 empty family (FAM-0109) and 1 archived family (FAM-0110).

2. temporal_histories.jsonl (100 rows):
   Each row represents one synthetic family version timeline:
   {"history_id": "HIST-XXX", "family_id": "FAM-HXXX", "max_version": int (1..60),
    "records": [{"record_id": "REC-XXXX", "kind": "individual|relationship|variant|phenotype|assay",
                 "first_version": int, "retired_version": int|null,
                 "normalized_payload": {...}, "raw_input_variant": {...}}],
    "queries": [{"at_version": int, "expected_record_ids": ["REC-..."]}]}
   Strata: 50 linear (max_v 1..10), 30 retire-and-readd (max_v 10..30), 20 high-churn (max_v 30..60).
   Constraints:
   - Every record has 1 <= first_version <= max_version.
   - If retired_version is not null, first_version < retired_version <= max_version + 1.
   - raw_input_variant differs only in non-semantic formatting (case, whitespace, key order, HGVS synonym)
     and MUST normalize identically to normalized_payload.
   - Queries MUST cover exact boundary versions: 0, first_version, retired_version-1, retired_version, max_version+5.

3. tamper_cases.jsonl (24 rows + 1 valid control):
   Schema: {"case_id": "TMP-XX", "mutation_type": "none|payload_flip|prev_hash_edit|delete_mid|reorder|partial_rehash|genesis_edit",
            "expected_valid": bool, "expected_error_code": "OK|E_HASH_MISMATCH|E_CHAIN_BREAK|E_SEQUENCE_GAP",
            "chain": [{"version": int, "parent_hash": str, "canonical_payload_sha256": str, "chain_hash": str, "payload": {...}}]}
   Compute real SHA-256 chain_hash = sha256(f"{version}|{parent_hash}|{canonical_payload_sha256}") before applying each mutation.
```

## 4. Concrete Insertion Payload / Fixture Example

### PostgreSQL Trigger Verification SQL (for `BE-503`)
```sql
-- Verify immutable ledger triggers exist and block direct DML
UPDATE ledger_records SET payload_json = '{"tampered": true}' WHERE record_id = 'REC-0001';
-- Expected: ERROR: ledger_records is append-only; UPDATE is forbidden (SQLSTATE P0001)

DELETE FROM ledger_versions WHERE family_id = 'FAM-0101' AND version = 1;
-- Expected: ERROR: ledger_versions is append-only; DELETE is forbidden (SQLSTATE P0001)
```

### Temporal History Fixture (`eval/fixtures/be_50x/temporal_sample.json`)
```json
{
  "history_id": "HIST-001",
  "family_id": "FAM-H001",
  "max_version": 4,
  "records": [
    {
      "record_id": "REC-0001",
      "kind": "individual",
      "first_version": 1,
      "retired_version": null,
      "raw_input_variant": { "personId": "II-1", "sex": "male", "affected": true },
      "normalized_payload": { "person_id": "II-1", "sex": "M", "affection": "AFFECTED", "epistemic": "VERIFIED_PRESENT" }
    },
    {
      "record_id": "REC-0002",
      "kind": "variant",
      "first_version": 2,
      "retired_version": 4,
      "raw_input_variant": { "hgvs": "BRCA1:c.68_69delAG", "zygosity": "het" },
      "normalized_payload": { "gene": "BRCA1", "hgvs_c": "c.68_69del", "zygosity": "HET", "epistemic": "VERIFIED_PRESENT" }
    }
  ],
  "queries": [
    { "at_version": 0, "expected_record_ids": [] },
    { "at_version": 1, "expected_record_ids": ["REC-0001"] },
    { "at_version": 2, "expected_record_ids": ["REC-0001", "REC-0002"] },
    { "at_version": 3, "expected_record_ids": ["REC-0001", "REC-0002"] },
    { "at_version": 4, "expected_record_ids": ["REC-0001"] }
  ]
}
```

### Optimistic Concurrency Commit Payload (`POST /v1/families/FAM-0101/ledger/commits`)
```json
{
  "parent_version": 3,
  "parent_version_hash": "a3f9c0d1...64hex",
  "idempotency_key": "idem-be506-race-001-a",
  "operations": [
    { "op": "retire", "record_id": "REC-0002", "reason": "superseded_by_retest" },
    { "op": "add", "kind": "assay", "payload": { "person_id": "II-1", "assay_type": "WGS", "status": "VERIFIED_ABSENT" } }
  ]
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Seed fixtures (SQLite + PostgreSQL)**
   ```powershell
   pytest tests/backend/data/test_be501_scope_introspection.py -v
   python -m eval.fixtures.seed --suite be_50x --db sqlite:///eval/tmp/be50x.db
   python -m eval.fixtures.seed --suite be_50x --db postgresql://ci:ci@localhost:5432/geninherit_test
   ```
2. **Run `BE-501`–`BE-508` unit & property suites (Hypothesis)**
   ```powershell
   pytest tests/backend/data/ -k "be501 or be502 or be503 or be504 or be505 or be506 or be507 or be508" --tb=short -q
   ```
3. **Key assertions verified inside the suite**
   - `BE-501`: inspect `inspect.signature(method).parameters` on every non-`_` method of every `FamilyRepository` subclass; assert a parameter annotated `Scope` exists and is non-optional (no default `None`); run negative self-test on `UnsafeRepo`.
   - `BE-502`: execute all 60 cross-family probes across SQLite and PostgreSQL; assert `len(rows) == 0` at repo layer and `resp.status_code in (403, 404)` at HTTP layer with zero foreign `family_id` or payload leakage.
   - `BE-503`: assert `hasattr(repo, "update")` and `hasattr(repo, "delete")` are `False`; execute raw SQL `UPDATE`/`DELETE` via privileged test connection on PostgreSQL and assert `ProgrammingError`/`RaiseException` trigger fires.
   - `BE-504`: run Hypothesis (`max_examples=500`) + 100 fixture histories checking `visible(r, V) == (r.first_version <= V < (r.retired_version or inf))`.
   - `BE-505`: commit 500 random normalised/raw pairs; read back at committed version; assert canonical JSON equality and identical SHA-256.
   - `BE-506`: fire 2 (and 3) concurrent commits with `asyncio.gather` / threads using identical `parent_version_hash`; assert `statuses.count(201) == 1` and `statuses.count(409) == n - 1`, and version increments by exactly `1`.
   - `BE-507`: start a run pinned at `V=2`, advance ledger to `V=7` mid-run (retiring records), assert all reads inside the run return `ledger_version == 2` snapshot.
   - `BE-508`: verify valid 50-version chain passes; verify all 24 tamper cases raise exact `expected_error_code`.
4. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_501_508 --out reports/be_501_508.json
   python -m eval.gates --report reports/be_501_508.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-504",
  "title": "Temporal views interval property",
  "part": "backend",
  "config": "integration+postgres16+mock-tier12",
  "n_units": 100,
  "unit": "family",
  "n_items": 500,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "visibility_mismatch_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.0295],
  "ci_method": "zero_failure_exact_on_families",
  "gate": { "type": "equals", "value": 0 },
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "linear": { "n": 50, "estimate": 0.0, "ci95": [0.0, 0.058] },
    "retire_readd": { "n": 30, "estimate": 0.0, "ci95": [0.0, 0.095] },
    "high_churn": { "n": 20, "estimate": 0.0, "ci95": [0.0, 0.139], "gated": false }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-tier12",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "sqlalchemy": "2.0.x", "hypothesis": "6.x", "psycopg": "3.x" }
  },
  "started_at": "2026-12-31T18:00:00Z",
  "duration_s": 14.2,
  "raw_output": "reports/raw/BE-504.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Immediate S0 Stop-Ship:** Any failure in `BE-501`, `BE-502`, `BE-503`, or `BE-508` blocks merge/release immediately and requires a post-mortem in `docs/POSTMORTEMS.md`.
- **S1 Component Stop-Ship:** Any failure in `BE-504`, `BE-505`, `BE-506`, or `BE-507` blocks ledger/data-layer release.
- **Zero-Exclusion Rule:** Excluded fixture count > `1%` is itself a finding. SQLite-only pass does NOT satisfy `BE-503` (PostgreSQL trigger test is mandatory).
