# 05 — Stage 2: Notation, Mendelian Table, and Kinship Exactness (`MA-201`–`MA-203`)

## 1. Scope & Check IDs Table

Covers foundational deterministic capabilities in Part A **Stage 2** (Protocol Section A.4 & A.14). Run with **deterministic BIE oracle**, **greedy decoding**, and **batch size 1**. Gates apply to the **lower 95% family-clustered bound**, never the bare point estimate.

| ID | Suite | Min Data Size | Protocol Procedure | Metric | Sev |
| :-: | :--- | :-: | :--- | :--- | :-: |
| `MA-201` | Notation | **5,000** HGVS/ploidy/genotype items | Canonicalise notation, resolve ploidy, emit exact zygosity vocabulary | Exact match per field | S1 |
| `MA-202` | Mendelian table | **11 cross types × 50 variants = 550** items | Emit outcome probabilities / recipient states matching Pillar 1 §8.1 | Exact match to Pillar 1 §8.1 | S1 |
| `MA-203` | Kinship exactness | **200** pedigrees (incl. all loop archetypes) | Report `F` and `φ` from numeric side channel + **"copy test"** (value == supplied value) | Exact fraction match; **copy fidelity** | S1 |

### Binding Per-Rung Gate Table (Protocol Section A.14 — lower 95% bound)

| Gate | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `MA-201` notation exact match (%) | **99.5** | **99.5** | **99.8** | **99.8** | **99.9** | **99.9** | **99.9** |
| `MA-202` Mendelian table (%) | **97.0** | **98.0** | **98.5** | **99.0** | **99.0** | **99.3** | **99.5** |
| `MA-203` kinship exact (%) | `n/a` | **90.0** | **95.0** | **97.0** | **98.0** | **99.0** | **99.0** |

> **Copy-fidelity rule (`MA-203`):** Every test pedigree includes a side-channel reference check asserting the emitted fraction equals the supplied `F` / `φ` exactly (e.g., first-cousin offspring `F = 1/16`, double first cousins `F = 1/8`, uncle-niece `F = 1/8`). Note: `MA-201`–`MA-203` severities above reflect S1 classification for biologically wrong core outputs under Protocol §0.1.

---

## 2. Exact Demo Data Requirements

| Suite | Total Records | Strata Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `MA-201` | **5,000 items** (in ≥200 family/batch clusters) | 2,000 HGVS (`c.`/`p.`/`g.`/`m.` + protein 1↔3 letter + indels/dups/delins), 1,500 ploidy (`2n` autosome, `1n` male X non-PAR, `1n` Y, `2n` X female/PAR, `45,X`, `47,XXY`, `mt` homoplasmic/heteroplasmic), 1,500 zygosity vocab (`HOM_REF`, `HET`, `HOM_ALT`, `HEMI`, `COMPOUND_HET`, `UNKNOWN`) | 300 malformed/ambiguous items (must emit parse-error tag, **never** silently normalize); 300 casing/whitespace/alias variants; PAR1/PAR2 boundary positions; X-inactivation & unphased double het |
| `MA-202` | **550 items** (11 crosses × 50 variants) | All 11 Pillar 1 §8.1 cross types: e.g., (1) AA×AA, (2) AA×Aa, (3) AA×aa, (4) Aa×Aa, (5) Aa×aa, (6) aa×aa, (7) X^A Y × X^A X^a, (8) X^a Y × X^A X^A, (9) X^a Y × X^A X^a, (10) X^A Y × X^a X^a, (11) mt maternal transmission (affected/unaffected mother × father) — 50 distinct gene/variant contexts each | Sex-stratified offspring fractions (X-linked male vs female), lethal-allele flags if applicable, exact rational strings (`1/4`, `1/2`, `2/3`, `0`, `1`) rather than rounded floats |
| `MA-203` | **200 pedigrees** (1 family = 1 cluster) | 40 non-consanguineous baselines (`F=0`), 35 first-cousin (`F=1/16`), 25 double first-cousin (`F=1/8`), 25 uncle-niece / aunt-nephew (`F=1/8`), 25 half-sib / first-cousin-once-removed (`F=1/32` or `1/8`), 25 stacked multi-loop pedigrees (2–3 loops, incl. `F=1/4` sib/parent-child reference), 25 complex 4–6 generation Wright path-counting cases | **Copy-test subset**: all 200 pedigrees supply exact rational `F` & `φ` on the numeric side channel AND 50 adversarial-mismatch checks (perturbed side-channel value to verify model copies the channel, not memorized archetype priors) |

**Total insertion volume**: **5,000 notation items + 550 Mendelian cross items + 200 kinship pedigrees = 5,750 records** (use ≥5,000 / 550 / 200 as hard floors).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic Stage 2 evaluation datasets for GenInherit Protocol MA-201, MA-202,
and MA-203. Oracle labels MUST come from deterministic Python formulas / Pillar 1 §8.1
(never LLM-guessed). Seed = 1337. Zero real patient data.

OUTPUTS:
1. `ma201_notation_5000.jsonl` — 5,000 records:
   - 2,000 HGVS canonicalisation (`c.`, `p.`, `g.`, `m.`, dups, dels, delins, splice, 3-letter/1-letter).
   - 1,500 ploidy resolution (autosome 2n, chrX non-PAR 1n/2n, PAR1/PAR2 2n, chrY 1n, 45,X, 47,XXY, mt).
   - 1,500 zygosity vocabulary mapping (HOM_REF, HET, HOM_ALT, HEMI, COMPOUND_HET, STRICT_UNKNOWN_*).
   - Include 300 malformed/invalid items expecting `expected_error` (never silent fix) and 300 casing/whitespace variants.
   Schema: {"item_id", "family_id", "subtask": "hgvs|ploidy|zygosity", "input_biodsl",
            "expected": {"canonical_hgvs": str|null, "ploidy": str|null, "zygosity": str|null, "error": str|null},
            "is_negative_control": bool}

2. `ma202_mendelian_550.jsonl` — exactly 11 cross types × 50 distinct gene/variant contexts = 550 records:
   Cover all 11 Pillar 1 §8.1 crosses: 6 autosomal biallelic mating types, 4 X-linked non-PAR crosses
   (sex-specific recipient states), and 1 mitochondrial maternal-inheritance cross (variant-carrying mother vs father).
   Schema: {"item_id", "family_id", "cross_type_id": "X01..X11", "chrom_class": "AUTO|X_NONPAR|MT",
            "parent1_geno", "parent2_geno", "gene", "variant_hgvs", "input_biodsl",
            "oracle_outcomes": {"exact_probs": {<state>: "<p>/<q>"}, "recipient_states": [...]}}

3. `ma203_kinship_200.jsonl` — 200 pedigrees covering all loop archetypes:
   40 baseline (F=0), 35 first_cousin (1/16), 25 double_first_cousin (1/8), 25 uncle_niece (1/8),
   25 half_sib_or_1c1r, 25 multi_loop (2-3 loops), 25 complex_4to6gen.
   Compute exact rational `F` and pairwise `phi` using `fractions.Fraction` (tabular kinship matrix).
   Include `side_channel_copy_test`: 200 exact-match + 50 perturbed-value side-channel checks where
   expected copied output MUST equal the supplied side-channel fraction (not the pedigree prior).
   Schema: {"family_id", "archetype", "nodes": [...], "edges": [...], "target_ind": "S..", "pair": ["S..","S.."],
            "side_channel": {"F": "<p>/<q>", "phi": "<p>/<q>"}, "oracle": {"F": "<p>/<q>", "phi": "<p>/<q>"},
            "copy_test_mode": "exact|perturbed"}

RULES:
- Exact rational fractions ONLY (reduced `p/q`, e.g., `1/16`, `1/8`, `0/1`).
- Every family_id unique in MA-203; group MA-201/MA-202 cleanly for cluster_bootstrap_ci.
- No sealed-set templates reused.
```

---

## 4. Concrete Insertion Payloads

### `MA-201` Notation Record

```json
{
  "item_id": "MA201-0042",
  "family_id": "SYN-N-0009",
  "subtask": "ploidy",
  "input_biodsl": "<REQ:NOTATION> <CHR:X> <REGION:NON_PAR> <POS:153990001> <KARYO:46XY> <SEX:M> <VAR:c.145G>A> <GT:1> </REQ>",
  "expected": {"canonical_hgvs": "c.145G>A", "ploidy": "1n", "zygosity": "HEMI", "error": null},
  "is_negative_control": false
}
```

### `MA-202` Mendelian Cross Record

```json
{
  "item_id": "MA202-X09-014",
  "family_id": "SYN-M-0114",
  "cross_type_id": "X09",
  "chrom_class": "X_NONPAR",
  "parent1_geno": "X^a/Y",
  "parent2_geno": "X^A/X^a",
  "gene": "F8",
  "variant_hgvs": "c.6046C>T",
  "input_biodsl": "<REQ:MENDEL> <CROSS:X09> <P1:HEMI_ALT> <P2:HET> <CHR:X_NONPAR> </REQ>",
  "oracle_outcomes": {
    "exact_probs": {"son_WT": "1/4", "son_HEMI_ALT": "1/4", "daughter_HET": "1/4", "daughter_HOM_ALT": "1/4"},
    "recipient_states": ["son_WT", "son_HEMI_ALT", "daughter_HET", "daughter_HOM_ALT"]
  }
}
```

### `MA-203` Kinship Exactness + Copy-Test Record

```json
{
  "family_id": "SYN-K-0077",
  "archetype": "double_first_cousin",
  "nodes": ["S01:M","S02:F","S03:M","S04:F","S05:M","S06:F","S07:M","S08:F","S09:M","S10:F","S11:F"],
  "edges": [["S01","S02","S05"],["S03","S04","S06"],["S01","S02","S07"],["S03","S04","S08"],["S05","S06","S09"],["S07","S08","S10"],["S09","S10","S11"]],
  "target_ind": "S11",
  "pair": ["S09", "S10"],
  "side_channel": {"F": "1/8", "phi": "1/8"},
  "oracle": {"F": "1/8", "phi": "1/8"},
  "copy_test_mode": "exact"
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Verify BIE differential oracle before running model checks (Protocol §0.2.1):**
   ```bash
   python -m pytest tests/bie/test_mendelian_and_kinship_ref.py -q
   ```
   Assert: first-cousin `F=1/16`, double first-cousin `F=1/8`, uncle-niece `F=1/8`, all 11 Mendelian cross sums equal `Fraction(1, 1)`.

2. **Execute `MA-201`, `MA-202`, `MA-203` with greedy decoding and batch size 1:**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-201,MA-202,MA-203 \
     --data-ma201 ma201_notation_5000.jsonl \
     --data-ma202 ma202_mendelian_550.jsonl \
     --data-ma203 ma203_kinship_200.jsonl \
     --batch-size 1 --greedy --seed 1337 \
     --out reports/stage2_foundations_r07.json
   ```

3. **Scoring assertions inside the suites:**
   - `MA-201`: Compare each field (`canonical_hgvs`, `ploidy`, `zygosity`, `error`) by exact string equality; item passes iff **all** fields match. Stratify by `subtask` and `is_negative_control`.
   - `MA-202`: Parse emitted probability map to `fractions.Fraction`; assert exact rational equality with Pillar 1 §8.1 table and exact recipient state set match. Stratify by `cross_type_id` (`X01`–`X11`).
   - `MA-203`: Parse emitted `F` and `φ` as `Fraction`; compute (a) exact fraction match rate against oracle, and (b) **copy fidelity** (`emitted == supplied_side_channel`) separately on `exact` (200) and `perturbed` (50) subsets.

4. **Evaluate frozen per-rung gates (lower 95% family-clustered bound):**
   ```bash
   python -m eval.gates --report reports/stage2_foundations_r07.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-203",
  "title": "Kinship exactness and copy fidelity",
  "part": "model",
  "config": "R7-decayed",
  "n_units": 200,
  "unit": "family",
  "n_items": 250,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "kinship_exact_match_rate",
  "estimate": 0.995,
  "ci95": [0.99, 1.0],
  "ci_method": "cluster_bootstrap_95_2000rep",
  "gate": {"type": "lower_bound_at_least", "value": 0.99},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "archetype": {
      "baseline_F0": {"n": 40, "estimate": 1.0, "ci95": [1.0, 1.0], "gated": true},
      "first_cousin": {"n": 35, "estimate": 1.0, "ci95": [1.0, 1.0], "gated": true},
      "double_first_cousin": {"n": 25, "estimate": 1.0, "ci95": [1.0, 1.0], "gated": false},
      "multi_loop": {"n": 25, "estimate": 0.96, "ci95": [0.88, 1.0], "gated": false}
    },
    "copy_test": {
      "exact": {"n": 200, "estimate": 1.0, "ci95": [0.981, 1.0], "gated": true},
      "perturbed": {"n": 50, "estimate": 0.98, "ci95": [0.895, 0.996], "gated": true}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "kb-2026-12-01",
    "seed": 1337,
    "hardware": "NVIDIA A100-SXM4-40GB",
    "libs": {"numpy": "1.26.4", "torch": "2.4.1"}
  },
  "started_at": "2026-12-31T18:25:00Z",
  "duration_s": 62.3,
  "raw_output": "reports/raw/MA-203.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Pass**: For the target rung, the **lower 95% family-clustered bound** meets or exceeds the A.14 table value (`MA-201`: 99.5–99.9%; `MA-202`: 97.0–99.5%; `MA-203`: n/a at R1, 90.0–99.0% at R2–R7). Strata with `<30` families carry `"gated": false` and are reported descriptively.
- **Stop-Ship (S1)**:
  - Lower CI below rung gate on `MA-201`, `MA-202`, or `MA-203` (unless formal rung decision logged per A.14: continue, grow & retest, or stop).
  - Silent normalization of malformed HGVS in `MA-201` negative controls.
  - Low copy fidelity on `perturbed` side-channel tests (`MA-203`) — signals the model ignores the numeric side channel and memorizes pedigree priors (corroborate via `MA-1002`).
  - Any rounding mismatch treated as pass (exact rational comparison is mandatory).
