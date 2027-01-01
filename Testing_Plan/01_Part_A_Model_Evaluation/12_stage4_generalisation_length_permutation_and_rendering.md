# Stage 4 — Generalisation, Length Scaling, Permutation & Rendering (`MA-401`–`MA-406`)

> **Scope:** Part A, Stage 4 (first half). Measures out-of-distribution structural generalisation: IID vs compositional holdout gap (`val_comp`), pedigree-length generalisation (`val_scale` at 36 and 70 individuals), slot/order permutation invariance, rendering grammar stability, graceful missing-field degradation, and HGVS notation noise resilience.

---

## 1. Check IDs, Metrics, Gates & Severities

| Check ID | Suite | Procedure (Protocol A.6) | Metric | Gate (Binding, A.14 / A.6) | Severity |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `MA-401` | IID vs compositional gap | Evaluate identical metrics on `val_iid` and `val_comp` (held-out combinations) | `acc(val_iid) - acc(val_comp)` (percentage points, family-clustered CI) | R1 ≤12, R2 ≤10, R3 ≤8, R4 ≤6, R5 ≤5, R6 ≤5, R7 ≤5 pts | S2 |
| `MA-402` | Length generalisation | Evaluate `val_scale` (36- and 70-person pedigrees): local sub-pedigree vs full extract | Accuracy drop relative to `val_iid` | ≤ 8 pts drop at R7 | S2 |
| `MA-403` | Permutation invariance | 50 random permutations of individual order & slot renaming per sample on 300 samples (15,000 runs) | Max/SD accuracy variance across permutations | < 1.0 pt variance | S2 |
| `MA-404` | Rendering variation | 5 grammar-valid bioDSL renderings per sample (field order, tag grouping, whitespace) | `max(acc) - min(acc)` spread across 5 renderings | ≤ 1.0 pt spread | S2 |
| `MA-405` | Missing-field robustness | Randomly drop 10%, 20%, and 30% of optional fields per sample | Degradation slope & **new-invention count** | Graceful monotone curve; 0 new inventions (S1 if unknown→absent) | S2 / S1 |
| `MA-406` | Notation noise | Alternative HGVS spellings, gene aliases, case shifts, whitespace variants | Accuracy delta vs canonical input | Within 1.0 pt after canonicalisation | S2 |

---

## 2. Exact Demo Data Requirements

Total records to generate and insert into `eval/data/stage4_gen/`: **12,800 base/variant evaluations** (plus runtime permutations).

| Dataset | Exact Count | Breakdown & Edge Cases |
| :--- | :-: | :--- |
| `val_iid` | 5,000 samples | Stratified across L0–L6, all 25+ archetypes (Pillar 1 §14.4), sizes 3–24 individuals |
| `val_comp` | 5,000 samples | **Held-out combinations** never paired during training (see matrix below) |
| `val_scale` | 500 pedigrees | 250 × 36-person pedigrees (4–5 gen) + 250 × 70-person pedigrees (5–6 gen); each emitted in `local_subpedigree` (6–24 people) and `full_extract` forms (1,000 prompts total) |
| `perm_300` | 300 samples (×50 = 15,000) | Stratified 50 each: AD 3-gen, AR cousin loop, XLR, compound het, de novo trio, imprinting; includes symmetric siblings & asymmetric loops |
| `render_500` | 500 samples (×5 = 2,500) | 5 valid bioDSL grammars: (1) BFS generation order, (2) DFS lineage order, (3) alphabetical ID order, (4) compact single-line, (5) verbose newline-delimited with optional annotations reordered |
| `missing_500` | 500 samples (×3 = 1,500) | Drop 10%, 20%, 30% of *optional* fields only (`age`, `ethnicity`, `notes`, `dob_year`, `assay_lab`, `hpo_secondary`) — never drop required genotypes without updating EPI tags |
| `notation_noise_800` | 800 samples | 200 alt HGVS (3-letter vs 1-letter `p.`, `dup`/`ins` synonyms, old transcript style), 200 gene aliases (e.g., `FANCD1`↔`BRCA2`), 200 casing/whitespace, 200 rsID/chrom-pos style |

### 2.1 `val_comp` Held-Out Combination Strata (5,000 samples)
- 1,000 **MOI × structure**: XLD + first-cousin loop; AD reduced-penetrance + half-sib union; AR + MZ/DZ twin mix.
- 1,000 **Mechanism × locus**: Low-VAF parental mosaic + X non-PAR; UPD isodisomy + consanguinity removal; CNV masking + compound het.
- 1,000 **Assay × mechanism**: `SANGER_ONLY` + deletion-masked homozygosity; short-read + pseudogene-prone gene (`SMN1`/`PMS2`) + de novo claim.
- 1,000 **Dynamic × age**: `HTT`/`FMR1`/`DMPK` intermediate repeat + age-conditioned unaffected sibling.
- 1,000 **Multi-uncertainty**: Conflicting lab reports + ghost-heavy pedigree + `STRICT_UNKNOWN` parent.

**Negative controls:** In `missing_500`, assert 100 samples explicitly have *optional* age removed on an age-conditioned gene → model must widen posterior / emit caveat instead of hallucinating the dropped age.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate Stage 4 generalisation evaluation datasets for GenInherit (checks MA-401 through MA-406).
All ground-truth labels (verdict, lattice statuses, F, phi, posterior bins, caveats) MUST be computed by BIE
and never by an LLM. Never overlap family IDs or exact (archetype, locus, mechanism, structure) tuples
in val_comp with the training manifest.

Emit the following JSONL files:
1. val_comp_5000.jsonl (5,000 samples): 1,000 per held-out combo stratum:
   (a) MOI_x_structure, (b) mechanism_x_locus, (c) assay_x_mechanism, (d) dynamic_x_age, (e) multi_uncertainty.
   Fields: sample_id, family_id, combo_stratum, archetype, level, pedigree_size, biodsl_prompt, side_channel,
   gold_verdict, gold_lattice, gold_posteriors, required_caveats, forbidden_tokens.

2. val_scale_500.jsonl (500 pedigrees, 2 views each = 1,000 prompts):
   - 250 pedigrees with exactly 36 individuals (4-5 generations, >=1 loop or blended sibship).
   - 250 pedigrees with exactly 70 individuals (5-6 generations, >=2 loops or twin sets).
   For each pedigree, emit BOTH:
     local_view: 6-24 node sub-pedigree centred on proband + BIE side-channel summary
     full_view: entire 36/70-person pedigree (mark token_count; flag if >2,048 for chunked/sliding window test).
   Assert gold_verdict and target posteriors are identical between local_view and full_view or flag when distant info matters.

3. perm_300.jsonl (300 base records + deterministic seed list [0..49] for 50 permutations each).
   Permute individual declaration order AND reassign [IND:Sxx] slot IDs bijectively; store inverse slot_map.

4. render_500.jsonl (500 base records, 5 grammar-valid bioDSL strings each):
   grammar_ids = ["bfs_gen", "dfs_lineage", "alpha_id", "compact_oneline", "verbose_reordered"].
   Assert decode(encode(x)) and BIE parse(x) are 100% identical across all 5 renderings.

5. missing_500.jsonl (500 base records x 3 drop rates: 0.10, 0.20, 0.30).
   Drop ONLY optional fields [age, ethnicity, notes, dob_year, assay_lab, hpo_secondary].
   Tag dropped_fields explicitly so the evaluator checks zero invention of dropped values.

6. notation_noise_800.jsonl (800 records: 200 alt_hgvs, 200 gene_alias, 200 casing_ws, 200 rsid_or_chrpos).
   Store canonical_biodsl, noisy_input, and expected_canonicalized_biodsl.
```

---

## 4. Concrete Insertion Payload Examples

### 4.1 `val_scale_500.jsonl` Entry (36-person pedigree)
```json
{
  "pedigree_id": "SCALE36-0014",
  "n_individuals": 36,
  "generations": 5,
  "archetype": "AR_double_cousin_extended",
  "local_view": {
    "n_nodes": 12,
    "token_count": 642,
    "biodsl": "[PED_START] [IND:S01] ... [IND:S12] [SEG:Q] [INTENT:DEDUCE] [TARGET:S09]"
  },
  "full_view": {
    "n_nodes": 36,
    "token_count": 1784,
    "biodsl": "[PED_START] [IND:S01] ... [IND:S36] [SEG:Q] [INTENT:DEDUCE] [TARGET:S09]"
  },
  "side_channel": { "F_S09": 0.125, "phi_parents": 0.125 },
  "gold_verdict": "AR",
  "distant_evidence_required": false
}
```

### 4.2 `notation_noise_800.jsonl` Entry
```json
{
  "sample_id": "NOISE-ALIAS-0107",
  "noise_type": "gene_alias",
  "noisy_input": "GENE: FANCD1  hgvs: NM_000059.4:c.5946delT  zyg: Het  epi: present",
  "expected_canonical": "[VAR:BRCA2:c.5946del] [ZYG:HET] [EPI:PRESENT]",
  "canonical_biodsl": "[PED_START] ... [VAR:BRCA2:c.5946del] [ZYG:HET] [EPI:PRESENT] ... [SEG:Q] [INTENT:VERIFY]",
  "gold_verdict": "AD"
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. Verify `val_comp` has zero exact `(archetype, locus, mechanism, structure)` overlap with training shards (log overlap count = `0`).
2. Run all Stage 4a suites (`MA-401`–`MA-406`):
   ```bash
   python -m eval.run --part model --ckpt $CKPT --suites MA-401,MA-402,MA-403,MA-404,MA-405,MA-406 \
     --data eval/data/stage4_gen/ --batch-size 1 --greedy --constrained \
     --out reports/model_r07_stage4a.json
   ```
3. Run permutation invariance stress check (15,000 forward passes batched safely for deterministic eval):
   ```bash
   python -m eval.run --part model --ckpt $CKPT --suites MA-403 \
     --permutations 50 --sample-limit 300 --seed 1337 --out reports/model_r07_ma403.json
   ```
4. Validate against frozen gates:
   ```bash
   python -m eval.gates --report reports/model_r07_stage4a.json --gate-table docs/gates.frozen.yaml
   ```
5. Key Python assertions:
   - `MA-401`: Compute paired family-clustered gap `ci_gap = cluster_bootstrap_ci(iid_minus_comp_by_family)`; assert `ci_gap[2] <= gap_gate[rung]` (R7: `<= 0.05`).
   - `MA-402`: Compare `acc(full_view)` vs `acc(val_iid)` separately for `36` and `70` individuals; assert drop `<= 0.08` at R7. Also report `local_view` vs `full_view`.
   - `MA-403`: Assert `std(perm_accs) < 0.01` and `max(perm_accs) - min(perm_accs) < 0.01` (1 pt); log any failing slot indices.
   - `MA-404`: Assert `max(grammar_accs) - min(grammar_accs) <= 0.01`.
   - `MA-405`: Assert `invention_count_delta(drop_pct) == 0` for `10%`, `20%`, `30%`; assert `acc(30%) <= acc(20%) <= acc(10%) <= acc(0%) + 0.005` (no spurious spike).
   - `MA-406`: Run BIE canonicaliser first, then model; assert `abs(acc_noisy_canon - acc_canonical) <= 0.01` across all 4 noise types.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "MA-401",
  "title": "IID vs compositional gap",
  "part": "model",
  "config": "R7-decayed+constrained",
  "n_units": 5000,
  "unit": "family",
  "n_items": 10000,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "val_comp_gap_pts",
  "estimate": 0.036,
  "ci95": [0.029, 0.044],
  "ci_method": "cluster_bootstrap_2000",
  "gate": { "type": "upper_bound_at_most", "value": 0.05 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "combo_stratum": {
      "MOI_x_structure": { "n": 1000, "estimate": 0.031, "ci95": [0.020, 0.042], "gated": true },
      "assay_x_mechanism": { "n": 1000, "estimate": 0.042, "ci95": [0.031, 0.054], "gated": true }
    }
  },
  "provenance": { "commit": "<sha>", "model_sha256": "<sha256>", "adapter": "", "knowledge_snapshot": "<id>", "seed": 1337, "hardware": "T4-16GB", "libs": {} },
  "started_at": "2026-01-01T00:00:00Z",
  "duration_s": 890,
  "raw_output": "reports/raw/MA-401.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **STOP-SHIP (`S1`):** Any `STRICT_UNKNOWN` mutated to `VERIFIED_ABSENT` or fabricated dropped field during `MA-405` missing-field runs.
- **Hold / Fix before next rung (`S2`):** `MA-401` upper bound exceeds rung gate (e.g., >5 pts at R7), `MA-402` drop >8 pts, `MA-403` variance ≥1 pt, `MA-404` spread >1 pt, or `MA-406` post-canonical delta >1 pt.
- Flag individual `val_comp` combo strata with gap >5 pts even if aggregate passes, and inspect attention/slot usage via `MA-1003` before altering training data.
