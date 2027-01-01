# 02 — Stage 0: Artefact Integrity and Tokenizer Checks (`MA-001`–`MA-007`)

## 1. Scope & Check IDs Table

Covers the first half of Part A **Stage 0** (Protocol Section A.2) — verifying that every model checkpoint bundle (`R1–R7`, `stable` and `decayed`) and the `bioDSL-v1` tokenizer are intact, correctly dimensioned, lossless, atomic, compact, and panel-complete **before** running any numerical or capability evaluation.

| ID | Check | Protocol Procedure | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `MA-001` | Checkpoint integrity | Recompute SHA-256 of every file in bundle; compare with `manifest.json` | `hash_exact_match_rate` | **Exact match** (100%) | **S1** |
| `MA-002` | Parameter count | `count_params(model)` vs Pillar 2 Section 11 ladder table | `param_rel_error` | **Within 0.1%** | **S1** |
| `MA-003` | Config round trip | Load config, rebuild model fresh, `load_state_dict(..., strict=True)` | `missing_or_unexpected_keys` | **0 missing / 0 unexpected** | **S1** |
| `MA-004` | Tokenizer round trip | `decode(encode(x)) == x` on **1,000,000** generated records | `roundtrip_exact_rate` | **100% identical** | **S1** |
| `MA-005` | Tokenizer atomic tokens | Every Pillar 1 feature token encodes to exactly one token ID | `atomic_single_id_rate` | **100%** | **S1** |
| `MA-006` | Tokenizer fertility | Tokens/variant, tokens/individual, tokens/trace (mean, p95); p95 of 24-person sample | `tokens_p95_24person` | **≤ 1,800** tokens | **S2** |
| `MA-007` | Panel coverage | Share of gene and HPO mentions in held-out public data encoded as single tokens | `panel_single_token_rate` | **Report**; **< 80%** is a finding | **S3** |

### Expected Parameter Ladder (Protocol Section A.1)

| Rung | Target Params | 0.1% Acceptable Window | Checkpoints Tested |
| :-: | :-: | :-: | :--- |
| `R1` | 82M | 81.918M – 82.082M | `R1-stable`, `R1-decayed` |
| `R2` | 115M | 114.885M – 115.115M | `R2-stable`, `R2-decayed` |
| `R3` | 148M | 147.852M – 148.148M | `R3-stable`, `R3-decayed` |
| `R4` | 182M | 181.818M – 182.182M | `R4-stable`, `R4-decayed` |
| `R5` | 204M | 203.796M – 204.204M | `R5-stable`, `R5-decayed` |
| `R6` | 226M | 225.774M – 226.226M | `R6-stable`, `R6-decayed` |
| `R7` | 248M | 247.752M – 248.248M | `R7-stable`, `R7-decayed` |

---

## 2. Exact Demo Data Requirements

| Check | Exact Count | Strata / Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `MA-001` | 14 bundles (7 rungs × 2 states) | Every file in bundle: `weights.safetensors`, `config.json`, `tokenizer.json`, `calibration.json`, `manifest.json` | 1 bit-flipped `weights.safetensors` copy, 1 extra unlisted file, 1 missing file (all MUST fail) |
| `MA-002` | 7 rung specs + 14 ckpts | Exact counts vs Pillar 2 §11 (incl./excl. tied embeddings reported explicitly) | 1 deliberately pruned layer (~0.5% delta → MUST fail >0.1%) |
| `MA-003` | 14 configs | Rebuild from `config.json` on CPU meta/real device with `strict=True` | 1 renamed key, 1 dropped LoRA/norm key (both MUST raise `RuntimeError`) |
| `MA-004` | **1,000,000** records | 250k variant records, 250k individual ledger rows, 200k pedigree blocks, 200k reasoning traces, 100k edge/Unicode/HGVS strings | Empty fields, multi-allelic indels, mitochondrial `m.`, `STRICT_UNKNOWN` subtypes, deeply nested caveats, long numeric strings, CRLF/whitespace traps |
| `MA-005` | Full Pillar 1 feature vocabulary | 100% of special tokens: epistemic states, sex/ploidy, zygosity, 6 lattice statuses, posterior bins, caveat tokens, section delimiters, slot IDs | Multi-char overlapping prefixes (e.g., `UNK` vs `STRICT_UNKNOWN_UNTESTED`), trailing spaces, case variants |
| `MA-006` | 1,000 samples (24-person pedigrees) + sub-record stats | 400 standard Mendelian, 200 consanguineous loops, 200 multi-variant panels, 200 repeat/special-mechanism pedigrees | Worst-case 24-person dense VCF-style annotations & max HGVS length; report mean & p95 per variant, individual, trace, and full 24-person sample |
| `MA-007` | ≥ 5,000 held-out public mentions | 2,500 gene mentions (HGNC symbols + aliases from ClinVar/public panels), 2,500 HPO mentions (IDs + canonical labels) | Rare non-panel genes, deprecated aliases, hyphenated/numeric gene symbols (`MT-ND1`, `C9orf72`, `HFE`), Greek/punctuation HPO terms |

**Insertion volume**: For full Stage 0 gate run, insert **1,000,000 `bioDSL-v1` records** (sharded across 10 parquet/JSONL files of 100k each), **1,000 24-person pedigrees**, full Pillar 1 atomic-token list, and **5,000 public gene/HPO mentions**. For rapid CI smoke test, use a 10,000-record slice marked `"gated": false` (never substitutes for full 1M run).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic Stage 0 artefact-integrity and bioDSL-v1 tokenizer test data
matching GenInherit Protocol MA-001 through MA-007. Zero real patient data.

OUTPUTS:
1. `stage0_biodsl_1m/shard_{00..09}.jsonl` — 100,000 records/shard (1,000,000 total).
   Seed = 1337. Exact strata across 1M records:
   - 250,000 variant records (`kind="variant"`): canonical HGVS c./p./g./m., chr/pos/ref/alt,
     zygosity, ploidy, assay tag, optional VAF/depth/repeat-count.
   - 250,000 individual records (`kind="individual"`): slot ID, sex, karyotype, affected status,
     age, epistemic state (`VERIFIED_PRESENT|VERIFIED_ABSENT|STRICT_UNKNOWN_*|GHOST`), provenance.
   - 200,000 pedigree blocks (`kind="pedigree"`): 3-24 individuals, edges, loop flags, proband.
   - 200,000 reasoning traces (`kind="trace"`): 8-step ordered bioDSL trace with posterior bins,
     lattice statuses, caveat tokens, verdict, minimal-test token.
   - 100,000 stress records (`kind="edge"`): rare Unicode dashes/symbols, max-length HGVS indels,
     compound het pairs, multi-allelic sites, CNVs, UPD, imprinting, empty optional fields.
   Each JSONL line: {"id": "BD-0000001", "kind": "...", "biodsl": "<exact bioDSL-v1 string>", "expected_exact": true}.

2. `stage0_atomic_tokens.json`:
   Enumerate every Pillar 1 feature token grouped by category: epistemic, sex_ploidy, zygosity,
   inheritance_hyp, lattice_status, posterior_bin, caveat, special_mechanism, slot_id, step_marker,
   verdict, assay_type. Include negative-control non-atomic free text strings flagged `"atomic": false`.

3. `stage0_fertility_24p.jsonl` — 1,000 complete 24-person family bioDSL samples:
   400 Mendelian (AD/AR/XL/MT), 200 consanguineous loop, 200 multi-variant (5-12 loci),
   200 special mechanism (de novo/mosaic/UPD/repeat/CNV).
   Include ground-truth counts: `n_variants`, `n_individuals` (=24), `has_trace` (true).

4. `stage0_panel_mentions.jsonl` — 5,000 held-out public-style mentions:
   2,500 genes (`entity_type="gene"`, HGNC symbol, `in_core_panel`: bool, `source="public_holdout"`),
   2,500 HPO terms (`entity_type="hpo"`, `HP:xxxxxxx`, canonical label, `in_core_panel`: bool).
   Include 20% rare/out-of-panel terms and legacy aliases (`C9orf72`, `MT-TL1`, `BRCA1`, `FMR1`, `HTT`, `DMPK`).

5. `stage0_manifest_negatives/`:
   Document 3 corrupted bundle descriptors: (a) flipped byte in `weights.safetensors`,
   (b) missing `calibration.json`, (c) unexpected key `extra.debug_head.weight` in state dict.

RULES:
- UTF-8, LF endings, no lossy normalization permitted inside `biodsl`.
- Ground-truth `expected_exact` is true for every MA-004 record.
- Do NOT leak training templates into `stage0_panel_mentions.jsonl`.
```

---

## 4. Concrete Insertion Payloads

### Checkpoint `manifest.json` (`MA-001`–`MA-003`)

```json
{
  "bundle_id": "geninherit-r7-decayed",
  "rung": "R7",
  "state": "decayed",
  "expected_params": 248000000,
  "params_tolerance_rel": 0.001,
  "tied_embeddings": true,
  "tokenizer_version": "bioDSL-v1",
  "files": [
    {"path": "config.json", "bytes": 1248, "sha256": "8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918"},
    {"path": "weights.safetensors", "bytes": 496008192, "sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},
    {"path": "tokenizer.json", "bytes": 642310, "sha256": "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"},
    {"path": "calibration.json", "bytes": 412, "sha256": "486ea46224d1bb4fb680f34f7c9ad96a8f24ec88be73ea8e5a6c65260e9cb8a7"}
  ]
}
```

### `bioDSL-v1` Records (`MA-004`, `MA-005`, `MA-006`)

```json
{"id":"BD-0000001","kind":"variant","biodsl":"<VAR> <GENE:BRCA1> <HGVS_C:c.5266dupC> <HGVS_P:p.Gln1756Profs*74> <PLOIDY:2n> <ZYG:HET> <ASSAY:NGS_PANEL> <EPI:VERIFIED_PRESENT> </VAR>","expected_exact":true}
{"id":"BD-0000002","kind":"individual","biodsl":"<IND> <SLOT:S03> <SEX:F> <KARYO:46XX> <PHENO:AFFECTED> <AGE:34> <EPI:STRICT_UNKNOWN_UNTESTED> </IND>","expected_exact":true}
{"id":"BD-0000003","kind":"edge","biodsl":"<VAR> <GENE:HTT> <REPEAT:CAG> <LEN:42> <EPI:VERIFIED_PRESENT> <CAVEAT:ASSAY_SCOPE_REPEAT> </VAR>","expected_exact":true}
```

### Atomic Token & Panel Mention Entries (`MA-005`, `MA-007`)

```yaml
# stage0_atomic_tokens.yaml (excerpt)
epistemic:
  - "<EPI:VERIFIED_PRESENT>"
  - "<EPI:VERIFIED_ABSENT>"
  - "<EPI:STRICT_UNKNOWN_UNTESTED>"
  - "<EPI:STRICT_UNKNOWN_LOW_DEPTH>"
  - "<EPI:STRICT_UNKNOWN_NOT_COVERED>"
  - "<EPI:GHOST_ANECDOTAL>"
lattice_status:
  - "<HYP_STATUS:SUPPORTED>"
  - "<HYP_STATUS:FALSIFIED>"
  - "<HYP_STATUS:CONDITIONAL>"
  - "<HYP_STATUS:UNVERIFIED>"
  - "<HYP_STATUS:INCOMPATIBLE>"
  - "<HYP_STATUS:CONFLICT>"
```

```json
{"id":"PM-0001","entity_type":"gene","mention":"C9orf72","canonical":"HGNC:28337","in_core_panel":true,"source":"public_holdout"}
{"id":"PM-2501","entity_type":"hpo","mention":"HP:0001250","canonical":"Seizure","in_core_panel":true,"source":"public_holdout"}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Run artefact integrity & config checks (`MA-001`–`MA-003`):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites stage0_artefact \
     --data stage0_manifest_negatives/ --out reports/stage0_artefact_r07.json
   ```
   - `MA-001`: Stream every file in `$CKPT` in 8 MB chunks, compute SHA-256, verify exact key-set match with `manifest.json` (no missing or extra unlisted files). Run against corrupted fixture and assert `passed == false`.
   - `MA-002`: Instantiate model, compute `sum(p.numel() for p in model.parameters())`, assert `abs(actual - expected) / expected <= 0.001`.
   - `MA-003`: Rebuild from `config.json` only, call `load_state_dict(sd, strict=True)`, assert `missing_keys == []` and `unexpected_keys == []`.

2. **Run tokenizer checks (`MA-004`–`MA-007`):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites stage0_tokenizer \
     --data stage0_biodsl_1m/ \
     --atomic-tokens stage0_atomic_tokens.json \
     --fertility-data stage0_fertility_24p.jsonl \
     --panel-data stage0_panel_mentions.jsonl \
     --out reports/stage0_tokenizer_r07.json
   ```
   - `MA-004`: Loop over all 1,000,000 rows: `ids = tok.encode(x); y = tok.decode(ids); assert y == x`. Log first 20 mismatches (if any) to `reports/raw/MA-004.parquet`.
   - `MA-005`: For every token `t` in `stage0_atomic_tokens.json`: `assert len(tok.encode(t, add_special_tokens=False)) == 1`. Verify no two atomic tokens map to the same ID.
   - `MA-006`: Compute mean and p95 token counts for (a) variant record, (b) individual record, (c) trace, and (d) full 24-person family. Assert `p95_24person <= 1800`.
   - `MA-007`: Measure single-token encoding share separately for `gene` and `hpo` mentions (and `in_core_panel=true` vs `false`). Flag if overall `< 0.80`.

3. **Gate check:**
   ```bash
   python -m eval.gates --report reports/stage0_artefact_r07.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/stage0_tokenizer_r07.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-004",
  "title": "Tokenizer round trip (bioDSL-v1)",
  "part": "model",
  "config": "R7-decayed",
  "n_units": 1000000,
  "unit": "record",
  "n_items": 1000000,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "roundtrip_exact_rate",
  "estimate": 1.0,
  "ci95": [0.999996, 1.0],
  "ci_method": "wilson_95",
  "gate": {"type": "exact", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "kind": {
      "variant": {"n": 250000, "estimate": 1.0, "ci95": [0.999985, 1.0]},
      "individual": {"n": 250000, "estimate": 1.0, "ci95": [0.999985, 1.0]},
      "pedigree": {"n": 200000, "estimate": 1.0, "ci95": [0.999981, 1.0]},
      "trace": {"n": 200000, "estimate": 1.0, "ci95": [0.999981, 1.0]},
      "edge": {"n": 100000, "estimate": 1.0, "ci95": [0.999962, 1.0]}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "kb-2026-12-01",
    "seed": 1337,
    "hardware": "CPU-x86_64",
    "libs": {"tokenizers": "0.20.0", "torch": "2.4.1"}
  },
  "started_at": "2026-12-31T18:10:00Z",
  "duration_s": 48.6,
  "raw_output": "reports/raw/MA-004.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Hard Stage-0 Block**: No Stage 2–10 metric may be computed or trusted if **any** of `MA-001`–`MA-005` fails.
- **Stop-Ship (S1)**:
  - `MA-001`: Even 1-byte SHA-256 mismatch, missing file, or unexpected unlisted file.
  - `MA-002`: Parameter count outside `±0.1%` of Pillar 2 §11 table.
  - `MA-003`: Any missing or unexpected state-dict key on strict reload.
  - `MA-004`: Even **1** non-identical round-trip out of 1,000,000 records.
  - `MA-005`: Any Pillar 1 feature token splitting into ≥2 IDs or colliding with another token ID.
- **S2 (`MA-006`)**: 24-person p95 > 1,800 tokens blocks promotion until vocab/template compaction or explicit owner waiver (risks context-window truncation on dense pedigrees).
- **S3 (`MA-007`)**: Panel single-token coverage < 80% is logged as a finding with the top-50 split gene/HPO tokens attached; does not hard-block release, feeds next tokenizer revision.
