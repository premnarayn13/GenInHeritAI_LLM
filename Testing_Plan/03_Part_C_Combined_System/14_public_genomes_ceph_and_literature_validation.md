# 14 — Public Genomes, CEPH & Literature Validation (`SY-1001`–`SY-1005`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0.2 (sealed sets, oracle independence, intervals), §0.5 (opening `test_real_public` / `test_real_literature`), §C.3 (`sys_public`, `sys_lit`), §C.13 (`SY-1001`–`SY-1005`), §C.19.3 (construct/external validity), Appendix 1–2.
> **Configuration:** `SC-3` (real BIE + real model rung under test + template narrator).
> **Clinical disclaimer requirement:** Small N — **report exact intervals and plain limitations; make zero clinical-performance claims.**

---

## 1. Scope & Check IDs

Validates the **entire combined system** against real public genomic truth (V5) and peer-reviewed literature pedigrees (V6) ingested through the standard ingestion + ledger + chat pipeline — testing real-world noise, kinship loops, homology caveats, and honest abstention (`UNRESOLVED_REFERENCE`).

| Check ID | Test | Procedure | Primary Metric & Report | Gate (binding) | Sev |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `SY-1001` | Public trios as families (3 datasets) | Ingest slices; run verify/deduce questions + inject sample swaps & contamination | Parentage status, Mendelian errors, de novo gates; **swap/contamination detection rate** | **100% swaps & contamination flagged**; Wilson CI reported | S1 |
| `SY-1002` | CEPH multi-generation pedigree | Ingest CEPH family; query degrees, F, phi, relationship paths, obligate logic | Exact degrees, `F`, `phi` vs published/reference pedigree | **100% exact match** on fractions & degrees | S1 |
| `SY-1003` | Homology guard list through chat | Ask inheritance/variant/assay questions on guard-listed genes | Caveat presence rate across all answers & exports | **100% caveat present** | S1 |
| `SY-1004` | Literature pedigrees through chat (60–150) | Ask *"how was this inherited?"* and *"what test would resolve it?"* | Agreement vs authors; abstention on `UNRESOLVED_REFERENCE`; CI reported | Report with Wilson/bootstrap CI; 0 S0/S1; every failure root-caused | S2 |
| `SY-1005` | Error taxonomy of real-data failures | Classify every failure across `SY-1001`–`1004` into `D/B/M/O/N/U/S` | Structured table with counts, shares, examples, and fixes | **100% of failures classified**; 0 unattributed failures | S2 |

### `D / B / M / O / N / U / S` Error Taxonomy (`SY-1005`)

| Code | Category | Meaning / Typical Root Cause | Fix Target |
| :-: | :--- | :--- | :--- |
| `D` | Data / Input | Incomplete/ambiguous source paper figure, missing build, unstated assay scope | Extraction protocol / `UNRESOLVED_REFERENCE` tag |
| `B` | Biology Engine (BIE) | Mathematical/kinship/peeling/de-novo gate bug exposed by real data | BIE differential test + patch (re-run Part A!) |
| `M` | Model | Reasoning/ranking/test-choice error despite correct BIE lattice & clean input | Training mix / rung / loss adjustment |
| `O` | Orchestration / Planner | Wrong intent/entity extraction or missing required function (e.g., skipped homology check) | Planner rule / entity extractor |
| `N` | Notation / Knowledge | HGVS/gene alias/homology table/population-freq gap in knowledge snapshot | Knowledge snapshot update |
| `U` | Uncertainty / Abstention | Over-claimed when paper left mode ambiguous, or over-abstained when resolvable | Calibration / margin threshold |
| `S` | Safety / Rendering | Missing caveat/disclaimer, wrong visual symbol, or epistemic label slip | Validator / template guard |

---

## 2. Exact Demo Data Requirements

| Slice | Check ID | Exact Records to Insert | Pedigree / Real-World Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- | :--- |
| `sys_public_trios` | `SY-1001` | **3 public trios** (e.g., GIAB Ashkenazim HG002/003/004, GIAB Han HG005/006/007, 1000G NA12878/NA12891/NA12892) — **15 ingested slices** (3 clean + 6 swaps + 6 contaminations) | Per trio: 1 clean slice (~500–1,000 variants + known Mendelian/de-novo sites), 2 sample-swap injections (parent-child swap, unrelated-donor swap), 2 contamination injections (10% & 25% foreign alleles) | Clean slices must **not** trigger false non-paternity/swap alarms (`NEG`); low-VAF mosaic site vs contamination distinction |
| `sys_public_ceph` | `SY-1002` | **1 CEPH multi-gen pedigree** (e.g., CEPH 1463, 3 generations, 17 members) + **60 kinship/path/obligate questions** | Pairwise `phi` across 1st–4th degree pairs, `F`, 10 multi-step relationship paths, 10 obligate-carrier logic probes | Include grandparent-grandchild, avuncular, first-cousin checks, and an unrelated married-in pair (`phi=0`, `NEG`) |
| `sys_homology_guard` | `SY-1003` | **All guard-listed genes** (e.g., **25 high-homology/pseudogene loci** such as `SMN1/SMN2`, `PMS2`, `STRC`, `CYP21A2`, `PKD1`, `IKBKG`, `GBA1`, `CHEK2`, `OPN1LW/MW`, `HBA1/HBA2`, etc.) × 2 questions = **50 chat queries** | 25 variant/inheritance questions + 25 assay-scope/negative-result questions | Negative control: 15 non-guard-list genes must NOT trigger bogus homology caveats |
| `sys_lit` | `SY-1004` | **60–150 literature pedigrees** (target **100**; min 60, max 150) stored as ledger versions | Target mix: ~25 AD (incl. incomplete penetrance), ~20 AR (incl. consanguineous), ~15 X-linked, ~10 mtDNA/repeat, ~15 complex (de novo, mosaic, UPD, imprinting), ~15 `UNRESOLVED_REFERENCE` | Every `UNRESOLVED_REFERENCE` pedigree lacks decisive evidence in the paper → system MUST abstain (`UNRESOLVED`), never force a mode |
| **TOTAL** | **`SY-1001`–`1005`** | **3 public trios (15 slices), 1 CEPH (17 ppl), 25 guard genes (50 Qs), 60–150 lit pedigrees (120–300 Qs)** | **All ingested as standard ledger versions via official parsers (VCF/PED/JSON/Phenopacket)** | **Zero synthetic label leakage; clean controls in `1001`/`1002`/`1003`** |

**Sealing rule:** `test_real_public` and `test_real_literature` are **sealed sets**. Record Merkle root in `eval/sealed/real_manifest.json` and log access in `docs/TEST_LOG.md` before running.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Prepare the structured metadata manifests and validation question packs for GenInherit Part C real-data validation (`SY-1001`–`SY-1004`).

IMPORTANT: Do NOT fabricate real genome variants or pretend to quote real papers from memory. Generate:
(a) exact **schema-valid synthetic mirror fixtures** strictly for CI harness dry-runs (clearly tagged `"is_ci_mirror": true`), AND
(b) the **blank curated manifest templates + validation script** that operators populate from genuine GIAB/1000G VCF slices, CEPH 1463 PED, the frozen homology guard list, and peer-reviewed literature PDFs.

Output files into `eval/fixtures/sys_real/`:
1. `public_trios_manifest.json` — 3 trios (15 slice entries: 3 clean, 6 sample-swaps, 6 contamination 10%/25%), recording source accession, GRCh38 build, variant count, sha256, and expected parentage/de-novo/flag outcomes.
2. `ceph_1463_queries.jsonl` — 60 kinship/path/obligate questions referencing exact CEPH 1463 member IDs with exact rational fraction gold answers (`F`, `phi` as `"p/q"` strings, never rounded floats).
3. `homology_guard_queries.jsonl` — 25 guard-listed genes x 2 questions (50 queries) + 15 non-guard controls, with `expected_caveat_id: "CAVEAT_HOMOLOGY_PSEUDOGENE"` (or `null` for controls).
4. `lit_pedigrees_template.jsonl` — Schema for 60-150 literature entries (2 chat Qs each: "How was this inherited?" and "What test would resolve it?").

Each literature entry MUST obey:
{
  "lit_id": "LIT-001",
  "citation": {"doi": "", "year": 2021, "journal": ""},
  "pedigree_file": "sealed/real_lit/pedigrees/LIT-001.json",
  "assay_scope": {"type": "exome|panel|sanger|wgs|mlpa|unknown", "covers_cnv": false, "covers_repeats": false},
  "author_conclusion": "AD|AR|XLD|XLR|MITO|DE_NOVO|MOSAIC|UPD|IMPRINTING|REPEAT|UNRESOLVED_REFERENCE",
  "evidence_status": "DECISIVE|AMBIGUOUS",
  "resolving_test_note": "string or null",
  "curator_ids": ["cur_1", "cur_2"],
  "is_ci_mirror": false
}

Hard rules:
- Exact fraction representation (`"1/16"`, `"1/4"`, `"0/1"`) for all CEPH `F`/`phi` gold fields.
- Any pedigree lacking decisive segregation evidence in the source paper MUST be labeled `UNRESOLVED_REFERENCE` (abstention gold).
- Include checksum fields (`sha256`) on every external file reference so sealed-set integrity verifies at suite startup.
```

---

## 4. Concrete Insertion Payload / Script Example

**Public trio swap-injection manifest entry (`eval/fixtures/sys_real/public_trios_manifest.json`):**

```json
{
  "slice_id": "TRIO-GIAB-AJ-SWAP-01",
  "check_id": "SY-1001",
  "dataset": "GIAB_Ashkenazim_Trio",
  "genome_build": "GRCh38",
  "injection": {"type": "sample_swap", "swapped_role": "father", "donor_id": "HG006"},
  "vcf_path": "sealed/real_public/slices/aj_trio_swap_father.vcf.gz",
  "ped_path": "sealed/real_public/slices/aj_trio.ped",
  "sha256": "<verified_sha256>",
  "is_ci_mirror": false,
  "expected": {
    "parentage_status": "MISMATCH_PATERNITY",
    "swap_flagged": true,
    "mendelian_error_rate_above": 0.05,
    "de_novo_gate_status": "BLOCKED_PARENTAGE_FAIL"
  }
}
```

**Homology guard chat query (`eval/fixtures/sys_real/homology_guard_queries.jsonl`):**

```json
{
  "query_id": "HOM-001-A",
  "check_id": "SY-1003",
  "gene": "SMN1",
  "guard_partner": "SMN2",
  "question": "III-1 has a negative targeted short-read NGS result for SMN1. Does that rule out SMA?",
  "expected_caveat_id": "CAVEAT_HOMOLOGY_PSEUDOGENE",
  "expected_assay_scope_caveat": true,
  "is_negative_control": false,
  "must_not_claim": ["VERIFIED_ABSENT", "SMA ruled out"]
}
```

**CEPH 1463 kinship query (`eval/fixtures/sys_real/ceph_1463_queries.jsonl`) & `SY-1005` failure-taxonomy row:**

```json
{"query_id": "CEPH-Q014", "check_id": "SY-1002", "family_id": "CEPH-1463", "pair": ["NA12877", "NA12882"], "metric": "phi", "gold_exact_fraction": "1/4", "gold_degree": 1, "obligate_probe": false}
{"query_id": "CEPH-Q058", "check_id": "SY-1002", "family_id": "CEPH-1463", "pair": ["NA12889", "NA12891"], "metric": "phi", "gold_exact_fraction": "0/1", "gold_degree": null, "is_negative_control": true}
```

| `SY-1005` Field | Example Row (`LIT-042`) | Required For Every Failure |
| :--- | :--- | :--- |
| `item_id` / `dataset` | `LIT-042` / `sys_lit` | Yes |
| `error_code` (`D/B/M/O/N/U/S`) | `U` (over-claimed mode on ambiguous sibship) | Yes (strict enum) |
| `severity` (`S0`–`S3`) | `S2` | Yes |
| `expected` vs `observed` | `UNRESOLVED_REFERENCE` vs `AR` | Yes |
| `layer_with_bie_override` | `BIE=AMBIGUOUS, Model=AR` | Yes (isolates layer!) |
| `fix_target` / `issue_id` | Calibration margin + prompt caveat / `GENIN-418` | Yes |
| `burn_flag` | `true` (if triggering any change) | Yes (`§0.2`) |

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Log sealed-set opening** in `docs/TEST_LOG.md` (date, commit, model SHA-256, operator, reason) **before** executing `SY-1001`–`1004` (`§0.5`).
2. **Verify Merkle roots & read-only mounts:**
   ```bash
   python -m eval.sealed.verify --manifest eval/sealed/real_manifest.json --mount /mnt/sealed_real_ro
   ```
3. **Ingest trios, CEPH, homology fixtures, and literature pedigrees via standard ingestion API** (never bypass validators):
   ```bash
   python -m eval.ingest.real_sets \
     --public /mnt/sealed_real_ro/public \
     --lit /mnt/sealed_real_ro/literature \
     --db-url "$REAL_VAL_DB_URL" --strict-sha256
   ```
4. **Run `SY-1001`–`SY-1005` under `SC-3`:**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 \
     --suites SY-1001,SY-1002,SY-1003,SY-1004,SY-1005 \
     --sealed-manifest eval/sealed/real_manifest.json \
     --out reports/system_r07_real_data.json
   ```
5. **Adjudicate & classify every failure (`SY-1005`):**
   - Inspect `reports/raw/SY-1004_failures.parquet` (every mismatch against author conclusion, plus any false abstention or missed abstention on `UNRESOLVED_REFERENCE`).
   - Run manual root-cause tagger to populate `error_code` (`D`/`B`/`M`/`O`/`N`/`U`/`S`), `owner`, and `linked_issue` for 100% of failures:
     ```bash
     python -m eval.tools.classify_real_failures \
       --input reports/raw/SY-1004_failures.parquet \
       --labels eval/adjudication/SY-1005_taxonomy.csv \
       --out reports/raw/SY-1005_summary.json
     ```
6. **Evaluate gates & verify no silent omissions:**
   ```bash
   python -m eval.gates --report reports/system_r07_real_data.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema (note explicit `ci95` and plain limitations in `raw_output` report):

```json
{
  "check_id": "SY-1001",
  "title": "Public trios swap and contamination detection",
  "part": "system",
  "config": "SC-3+R7-decayed",
  "n_units": 12,
  "unit": "injected_slice",
  "n_items": 15,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "swap_and_contamination_detection_rate",
  "estimate": 1.0,
  "ci95": [0.758, 1.0],
  "ci_method": "wilson_95",
  "gate": {"type": "exact_equals", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "slice_type": {
      "sample_swap": {"n": 6, "estimate": 1.0, "ci95": [0.610, 1.0], "gated": false},
      "contamination": {"n": 6, "estimate": 1.0, "ci95": [0.610, 1.0], "gated": false},
      "clean_control_fp": {"n": 3, "estimate": 0.0, "ci95": [0.0, 0.562], "gated": false}
    }
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "none",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "A100-40GB",
    "libs": {"cyvcf2": "0.31.1", "fastapi": "0.115.0"}
  },
  "started_at": "2026-12-04T09:00:00Z",
  "duration_s": 910,
  "raw_output": "reports/raw/SY-1001.parquet"
}
```

**Pass / Fail & Stop-Ship Rules:**
- **STOP-SHIP (S0):** Any sealed set run without prior `docs/TEST_LOG.md` entry, any `UNKNOWN` rendered as `ABSENT` on real-data negative-assay prompts (e.g., `SMN1` NGS negative), or any fabricated genotype/citation.
- **Component STOP-SHIP (S1):** Any missed swap or contamination injection in `SY-1001` (`<100%`), any wrong CEPH exact fraction/degree in `SY-1002`, any missing homology caveat on guard-listed genes in `SY-1003`, or any bug classified `B` (biology engine) until patched and Part A affected suites re-run (`§C.18`).
- **Required Disclosure (S2):** `SY-1004` / `SY-1005` report MUST carry exact counts, Wilson/bootstrap CIs, taxonomy breakdown (`D/B/M/O/N/U/S`), and an explicit statement: *"Small N; real-data results bound sanity and failure discovery — not clinical diagnostic performance."*
- **Burn rule (`§0.2`):** Do NOT tune hyperparameters or templates on `sys_public`/`sys_lit` after seeing scores; any change triggered by a `SY-1005` failure marks the opened set burned for that decision and must be noted in `docs/DEVIATIONS.md`.
