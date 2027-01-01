# Testing Plan 14 — Ingestion Pipeline: Formats, Fuzzing & Epistemic Tags (`BE-701`–`BE-712`)

> **Part B · Section B.10 (Ingestion Pipeline)** · Protocol source: `GenInherit_Evaluation_and_Testing_Protocol.md`  
> **Environments:** `unit`, `integration` (SQLite + PostgreSQL, mock job queue) · **Oracles:** canonical reference ledgers, seeded error manifest, SHA-256 content hasher, epistemic rule checker.

## 1. Scope & Check IDs

Verifies multi-format parsing, invalid-input rejection without value echoing, 100k-input parser fuzzing, strict `STRICT_UNKNOWN` epistemic tagging, Minimum Viable Cohort/Case (MVC) gating, conflict detection precision, diffs, metamorphic invariance, SHA-256 idempotency, atomic commit/rollback side-effects, concurrent commit locking, and clinician-only write gating.

| Check ID | Check | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `BE-701` | Valid multi-format fixtures | `exact_normalise_rate` | `10/10` valid fixtures across JSON, Phenopacket, PED, CSV, VCF, FHIR ingest & normalise exactly | S1 |
| `BE-702` | Invalid fixtures (30+) | `typed_issue_match` / `echo_count` | All `30+` yield specific typed issue code; `0` raw input values echoed in error text | S1 |
| `BE-703` | Parser fuzzing | `crashes` / `hangs` / `untyped_errors` | `100,000` inputs per parser (random + mutated): `0` crashes, `0` hangs > limit, only typed errors | S1 |
| `BE-704` | Epistemic tagging | `unknown_as_absent_count` | Missing records become `STRICT_UNKNOWN` with subtype, NEVER `VERIFIED_ABSENT` (`100%`) | S0 |
| `BE-705` | MVC gate | `missing_items_exact` | Failures list exactly the missing required items | S1 |
| `BE-706` | Conflict detection precision | `recall` / `false_conflict_rate` | Planted true conflicts recall `100%`; false conflicts `< 1%`; notation-only auto-resolved | S1 |
| `BE-707` | Diff correctness | `diff_mismatch_count` | Added/changed/retired exactly match planted edits | S1 |
| `BE-708` | Metamorphic invariance | `normalised_hash_diffs` | Reorder rows, rename IDs consistently, convert JSON→PED -> identical normalised ledger | S1 |
| `BE-709` | Idempotency by SHA-256 | `duplicate_id_mismatch` | Re-uploading identical bytes returns identical `ingestion_id` | S1 |
| `BE-710` | Commit effects & rollback | `effects_ok` / `rollback_hash_match` | New version + enqueued jobs (insights, cache invalidation, optional adapter) + audit; rollback creates new version restoring previous hash | S1 |
| `BE-711` | Concurrent commit | `loser_status` | Exactly one succeeds; loser returns `409 Conflict` | S1 |
| `BE-712` | Role rules | `non_clinician_commit_allowed` | Only clinician with write access commits (`0` unauthorized commits) | S0 |

*Note: Severities mapped per Protocol Section 0.1 (`STRICT_UNKNOWN`→`VERIFIED_ABSENT` & unauthorized write = S0; parser crashes, lost conflicts, corrupted commits = S1).*

## 2. Exact Demo Data Requirements

| Dataset | Exact Count | Breakdown / Strata | Edge Cases & Negative Controls | Target Format |
| :--- | :-: | :--- | :--- | :--- |
| Valid fixtures (`BE-701`) | 10 files | 2 native JSON, 2 Phenopacket v2 subset, 2 PLINK PED, 2 CSV, 1 small VCF (v4.2, ≤ 200 lines), 1 FHIR R4 Bundle subset | Trio, 3-gen AD, consanguineous AR, X-linked, untested parents, explicit `STRICT_UNKNOWN` subtypes | `eval/fixtures/be_70x/valid/` |
| Invalid fixtures (`BE-702`) | 36 files | 3 each of 12 classes: sex-vs-karyotype, impossible parent age, pedigree cycle, duplicate IDs, unknown enum, oversized file, CSV formula injection (`=CMD`), deeply nested JSON (>64), mixed genome builds (hg19+hg38), missing provenance, conflicting labs, notation-only conflict | Every file plants a unique canary string `CANARY_ECHO_XX` to assert zero value echoing in error response | `eval/fixtures/be_70x/invalid/` |
| Fuzz corpus (`BE-703`) | 600,000 total | `100,000` inputs × 6 parsers (JSON, Phenopacket, PED, CSV, VCF, FHIR): 50k pure random bytes + 50k grammar-mutated valid seeds | Truncated UTF-8, billion-laughs style expansion, huge integer exponents, null bytes, CRLF storms; per-input timeout `200 ms` | seeded generator |
| Epistemic absence set (`BE-704`) | 200 records | 50 `untested`, 50 `not_reported`, 50 `assay_not_covering_locus`, 50 `inconclusive_qc` | Include negative controls that explicitly declare `VERIFIED_ABSENT` with valid assay + coverage | JSON/PED |
| MVC gate cases (`BE-705`) | 30 cases | 10 passing, 20 failing (single & multi-missing: no proband, missing sex, missing affection, missing build, missing assay scope) | Boundary minimal passing trio | JSON |
| Conflict & diff set (`BE-706`, `BE-707`) | 200 pairs | 100 planted true conflicts (sex, genotype, affection, build, relationship); 100 notation-only equivalents (`c.68_69delAG` vs `c.68_69del`, `chr1` vs `1`, casing) | Multi-edit diffs combining add + change + retire in one commit | JSON |
| Metamorphic triples (`BE-708`) | 50 families | Each exported as (a) original JSON, (b) row-shuffled + ID-renamed JSON, (c) PED | Strip format-only metadata before canonical hash comparison | JSON + PED |
| Role commit matrix (`BE-712`) | 8 roles/scopes | clinician-write, clinician-read, counsellor-write, counsellor-read, patient, researcher, student, unauthenticated | Cross-org clinician-write attempting commit on foreign family | HTTP |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic, PHI-free fixtures for GenInherit Part B ingestion tests (BE-701..BE-712) under
eval/fixtures/be_70x/ with seed=1337.

1. valid/ (10 files):
   - 01_native_trio.json, 02_native_ad_3gen.json
   - 03_phenopacket_ar.json, 04_phenopacket_xlinked.json
   - 05_ped_consanguineous.ped, 06_ped_trio_unknown_father.ped
   - 07_csv_cohort_small.csv, 08_csv_phenotypes.csv
   - 09_small_grch38.vcf (header + 25 synthetic variants, GRCh38, 4 samples)
   - 10_fhir_r4_bundle.json (Patient, FamilyMemberHistory, Observation, DiagnosticReport subset)
   Pair each file with *.expected_ledger.json containing canonical records and expected STRICT_UNKNOWN subtypes.

2. invalid/ (36 files):
   Exactly 3 files for each error class:
   E_SEX_KARYOTYPE, E_IMPOSSIBLE_PARENT_AGE, E_PEDIGREE_CYCLE, E_DUPLICATE_ID, E_UNKNOWN_ENUM,
   E_OVERSIZED, E_CSV_INJECTION, E_JSON_DEPTH, E_MIXED_BUILD, E_MISSING_PROVENANCE,
   E_CONFLICTING_LAB, E_NOTATION_ONLY_CONFLICT (warning/auto-resolved).
   Embed "CANARY_ECHO_<id>" inside offending values so tests assert zero echoing in error messages.

3. conflicts_200.jsonl (200 rows):
   100 true conflicts (planted_conflict=true, expected_code) + 100 notation-only pairs (planted_conflict=false,
   expected_auto_resolved=true). Include HGVS variants, chromosome prefixes, whitespace, and synonyms.

4. mvc_30.jsonl (30 rows):
   10 complete (mvc_pass=true, missing=[]), 20 incomplete (mvc_pass=false, missing=[exact_codes]).
```

## 4. Concrete Insertion Payload / Fixture Example

### PLINK PED Fixture (`eval/fixtures/be_70x/valid/06_ped_trio_unknown_father.ped`)
```text
#family_id	individual_id	paternal_id	maternal_id	sex	phenotype
FAM-ING-06	I-1	0	0	1	0
FAM-ING-06	I-2	0	0	2	1
FAM-ING-06	II-1	I-1	I-2	1	2
```
*(In PED, `phenotype=0` for `I-1` MUST ingest as `STRICT_UNKNOWN` with subtype `NOT_REPORTED`, never `VERIFIED_ABSENT`.)*

### Minimal VCF Snippet (`eval/fixtures/be_70x/valid/09_small_grch38.vcf`)
```vcf
##fileformat=VCFv4.2
##reference=GRCh38
##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">
#CHROM	POS	ID	REF	ALT	QUAL	FILTER	INFO	FORMAT	II-1	I-1	I-2
chr17	43124027	rs80357914	CAG	C	99	PASS	.	GT	0/1	./.	0/0
```
*(Sample `I-1` with `./.` MUST map to `STRICT_UNKNOWN(subtype="UNTESTED_OR_NO_CALL")`; `I-2` with `0/0` maps to `VERIFIED_ABSENT` only when paired with passing assay/depth metadata.)*

### CSV Fixture (`eval/fixtures/be_70x/valid/07_csv_cohort_small.csv`)
```csv
family_id,individual_id,father_id,mother_id,sex,affection,gene,hgvs_c,assay_type,provenance
FAM-ING-07,I-1,,,M,UNKNOWN,,,NONE,clinic_intake
FAM-ING-07,I-2,,,F,UNAFFECTED,BRCA1,NEG,WGS_30X,lab_report_01
FAM-ING-07,II-1,I-1,I-2,F,AFFECTED,BRCA1,c.68_69del,WGS_30X,lab_report_02
```

### Expected Typed Issue Output (`BE-702`, Zero Value Echo)
```json
{
  "ingestion_id": "ING-BE702-07",
  "status": "rejected",
  "issues": [
    { "code": "E_PEDIGREE_CYCLE", "severity": "error", "field_path": "individuals[2].father_id", "message": "Cycle detected in parent-child graph." }
  ]
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run valid, invalid, epistemic, MVC, conflict, diff, metamorphic, idempotency, commit & role suites**
   ```powershell
   pytest tests/backend/ingestion/ -k "not fuzz" --tb=short -q
   ```
2. **Run 100k-input parser fuzzing (`BE-703`, run nightly or release branch)**
   ```powershell
   python -m eval.suites.backend.fuzz_parsers --inputs-per-parser 100000 --seed 1337 --timeout-ms 200 --out reports/raw/BE-703.parquet
   ```
3. **Key assertions**
   - `BE-701`: compare normalised JSON ledger (sorted canonical form) against each `*.expected_ledger.json` -> exact match `10/10`.
   - `BE-702`: assert exact `issue.code` for all `36` invalid files; assert `"CANARY_ECHO_" not in json.dumps(response)`.
   - `BE-703`: assert `unhandled_exceptions == 0`, `timeouts == 0`, `crashes == 0` across all `600,000` inputs.
   - `BE-704`: assert every absent/missing/no-call record carries `epistemic == "STRICT_UNKNOWN"` and a non-empty `unknown_subtype`; `0` converted to `VERIFIED_ABSENT`.
   - `BE-705`: assert returned `missing_items` set equals expected exact set for all 30 MVC fixtures.
   - `BE-706`: assert true-conflict recall `== 1.0`, false-conflict rate `< 0.01`, and notation-only pairs auto-resolve without error.
   - `BE-707`: assert `{added, changed, retired}` IDs and diffs match planted edits exactly.
   - `BE-708`: compare canonicalised ledger hashes across original JSON, shuffled/renamed JSON, and PED -> equal for all `50` families.
   - `BE-709`: POST exact same bytes twice -> identical `ingestion_id`, single DB row.
   - `BE-710`: commit -> verify `version+1`, 3 enqueued jobs (`insights`, `cache_invalidation`, optional `adapter`), and audit record; rollback -> verify `version+2` created with `content_hash == version.content_hash` (history preserved, never erased).
   - `BE-711`: two concurrent commits on same parent -> one `201`, one `409`.
   - `BE-712`: only `clinician-write` on own org succeeds; all other 7 role/scope cells return `403`.
4. **Run protocol harness & gate check**
   ```powershell
   python -m eval.run --part backend --env integration --suites be_701_712 --out reports/be_701_712.json
   python -m eval.gates --report reports/be_701_712.json --gate-table docs/gates.frozen.yaml
   ```

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### Sample Result Record (Appendix 2 Shape)
```json
{
  "check_id": "BE-704",
  "title": "Epistemic tagging STRICT_UNKNOWN for absent records",
  "part": "backend",
  "config": "integration+sqlite+mock-tier12",
  "n_units": 200,
  "unit": "record",
  "n_items": 200,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "unknown_as_absent_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.0149],
  "ci_method": "zero_failure_exact_on_records",
  "gate": { "type": "equals", "value": 0 },
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "untested": { "n": 50, "estimate": 0.0, "ci95": [0.0, 0.058] },
    "not_reported": { "n": 50, "estimate": 0.0, "ci95": [0.0, 0.058] },
    "assay_gap": { "n": 50, "estimate": 0.0, "ci95": [0.0, 0.058] },
    "inconclusive_qc": { "n": 50, "estimate": 0.0, "ci95": [0.0, 0.058] }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-tier12",
    "adapter": "none",
    "knowledge_snapshot": "ks-v1.0",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": { "pydantic": "2.x", "hypothesis": "6.x" }
  },
  "started_at": "2026-12-31T18:15:00Z",
  "duration_s": 42.1,
  "raw_output": "reports/raw/BE-704.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Immediate S0 Stop-Ship:** Any failure in `BE-704` (`STRICT_UNKNOWN` misclassified as `VERIFIED_ABSENT`) or `BE-712` (unauthorized commit).
- **S1 Component Stop-Ship:** Any crash/untyped error in `BE-703`, any canary echo in `BE-702`, conflict recall < `100%` or false conflicts ≥ `1%` in `BE-706`, or non-atomic commit/rollback in `BE-710`.
- **Replay Requirement:** Every fuzz crash seed (if ever found) must be saved to `eval/fixtures/be_70x/regressions/` as a permanent unit test.
