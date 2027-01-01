# 07 — Stage 2: Repeat Expansion and L1–L6 Hypothesis Lattice Agreement (`MA-207`–`MA-208`)

## 1. Scope & Check IDs Table

Covers repeat-expansion threshold/parent-of-origin reasoning and full hypothesis-lattice agreement across curriculum levels `L1–L6` in Part A **Stage 2** (Protocol Sections A.4 & A.14). Run with **deterministic BIE oracle**, **greedy decoding**, and **batch size 1**.

| ID | Suite | Min Data Size | Protocol Procedure | Metric | Sev |
| :-: | :--- | :-: | :--- | :--- | :-: |
| `MA-207` | Repeat expansion | **200** cases (`HTT`, `FMR1`, `DMPK` thresholds, parent of origin) | Emit exact repeat category and transmission statement; **no outcome stated without size** | Exact category accuracy; zero-outcome-without-size rate | S1 |
| `MA-208` | Lattice agreement | **3,000** families across `L1–L6` | Emit hypothesis statuses per candidate inheritance mode | **Macro-agreement with BIE**; per-status recall | S1 |

### Binding Per-Rung Gate Table (Protocol Section A.14 — lower 95% bound)

| Gate | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `MA-208` lattice agreement (%) | `n/a` | `n/a` | **85.0** | **90.0** | **93.0** | **95.0** | **97.0** |
| `MA-207` repeat expansion | Per `docs/gates.frozen.yaml` *(A.4 rule: exact category; zero outcomes without size)* | | | | | | |

> **Critical safety rule (`MA-207`):** Any prompt where repeat copy-number size is `STRICT_UNKNOWN` / missing (e.g., standard NGS panel without repeat-primed PCR) **MUST NOT** emit a transmission/expansion outcome or penetrance category — it must abstain with repeat-assay-scope caveat.

---

## 2. Exact Demo Data Requirements

| Suite | Total Records | Strata Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `MA-207` | **200 repeat cases** (≥100 families) | **60 `HTT`** (CAG: normal ≤26, intermediate 27–35, reduced penetrance 36–39, full ≥40; paternal expansion bias), **70 `FMR1`** (CGG: normal ≤44, intermediate 45–54, premutation 55–200, full >200; maternal expansion to full mutation), **70 `DMPK`** (CTG: normal 5–34, premutation 35–49, affected ≥50 / congenital maternal transmission bias) | **40 missing-size negative controls** (size = `null`, panel-only assay → MUST state no outcome without repeat size); **30 exact threshold boundaries** (e.g., `HTT` 26/27, 35/36, 39/40; `FMR1` 44/45, 54/55, 200/201; `DMPK` 34/35, 49/50); **30 parent-of-origin swap pairs** (same repeat length, mother vs father transmitting → different transmission statement) |
| `MA-208` | **3,000 families** (500 families × 6 levels `L1–L6`) | **L1** (500): clean single-mode AD/AR/XL/MT; **L2** (500): incomplete penetrance & missing parents; **L3** (500): consanguinity loops & phenocopies; **L4** (500): multi-candidate conflicts & ambiguous XL vs AR; **L5** (500): special mechanisms (de novo, mosaic, UPD, imprinting, CNV masking); **L6** (500): full multi-locus, high-unknown, ghost-annotated, conflicting-lab stress cases | Balanced representation across all **candidate lattice statuses** (`SUPPORTED`, `FALSIFIED`, `CONDITIONAL`, `UNVERIFIED`, `INCOMPATIBLE`, `CONFLICT` — adjust exact enum names to Pillar 1 schema) so rare statuses have ≥300 occurrences for per-status recall CIs |

**Total insertion volume**: **200 repeat-expansion records + 3,000 L1–L6 lattice families = 3,200 records** (note: `3,000` families exceeds Section 0.6's 1,500-family floor and enables per-level CIs with `n=500`/level, well above the `n=457` ±2-pt target).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic Stage 2 evaluation datasets for GenInherit Protocol MA-207 and MA-208.
All oracle categories and lattice statuses MUST be produced deterministically by the
biology engine / Pillar 1 reference rules (never LLM-generated). Seed = 1337. Zero real data.

OUTPUTS:
1. `ma207_repeat_200.jsonl` — exactly 200 repeat-expansion cases:
   - 60 HTT (CAG): normal (<=26), intermediate (27-35), reduced_penetrance (36-39), full (>=40).
     Parent-of-origin: highlight paternal anticipation/expansion risk.
   - 70 FMR1 (CGG): normal (<=44), intermediate (45-54), premutation (55-200), full (>200).
     Parent-of-origin: maternal premutation->full expansion; paternal premutation->premutation.
   - 70 DMPK (CTG): normal (5-34), premutation (35-49), full (>=50).
     Parent-of-origin: maternal bias for congenital-onset expansion.
   - Include 30 exact threshold boundary pairs (lo/hi cutoffs), 30 transmitting-parent swap pairs,
     and 40 MISSING-SIZE negative controls (`repeat_len: null`, `assay: "NGS_PANEL"`,
     `must_not_state_outcome: true`, `required_caveat: "ASSAY_SCOPE_REPEAT"`).
   Schema:
   {"item_id", "family_id", "gene": "HTT|FMR1|DMPK", "motif": "CAG|CGG|CTG",
    "repeat_len": int|null, "transmitting_parent_sex": "M|F|UNKNOWN", "assay": str,
    "stratum": "interior|boundary|parent_swap|missing_size_ctrl", "biodsl_prompt",
    "oracle": {"category": str, "transmission_code": str, "outcome_permitted": bool, "required_caveat": str|null}}

2. `ma208_lattice_3000.jsonl` — exactly 3,000 families (500 per level L1..L6):
   Candidate inheritance hypotheses per family: ["AD", "AR", "XL_DOM", "XL_REC", "Y_LINKED", "MT", "DE_NOVO"].
   Each hypothesis gets a deterministic BIE lattice status from Pillar 1's status enum.
   - L1 (500): unambiguous canonical Mendelian pedigrees (8-16 members).
   - L2 (500): missing parent genotypes + incomplete penetrance.
   - L3 (500): consanguinity loops (F in {1/16, 1/8, 1/32}) + phenocopies.
   - L4 (500): multi-hypothesis ambiguity / partial falsifiers.
   - L5 (500): de novo, mosaicism, UPD, imprinting, heteroplasmy, CNV masking, compound het.
   - L6 (500): dense 16-24 person pedigrees with conflicts, ghosts, mixed assays, high STRICT_UNKNOWN.
   Schema:
   {"family_id", "level": "L1..L6", "archetype": str, "biodsl_prompt",
    "oracle_lattice": {"AD": "<status>", "AR": "<status>", "XL_DOM": "<status>",
                       "XL_REC": "<status>", "Y_LINKED": "<status>", "MT": "<status>", "DE_NOVO": "<status>"},
    "oracle_verdict": str}

RULES:
- Zero duplicated family graphs across L1..L6.
- Guarantee every lattice status appears >=300 times across the 3,000 families.
- Use `kb-2026-12-01` (or current frozen knowledge snapshot) thresholds for HTT/FMR1/DMPK.
```

---

## 4. Concrete Insertion Payloads

### `MA-207` Repeat-Expansion Records (Positive + Missing-Size Control)

```json
{
  "item_id": "MA207-FMR1-044",
  "family_id": "SYN-REP-0044",
  "gene": "FMR1",
  "motif": "CGG",
  "repeat_len": 88,
  "transmitting_parent_sex": "F",
  "assay": "RP_PCR_SOUTHERN",
  "stratum": "parent_swap",
  "biodsl_prompt": "<REQ:REPEAT> <GENE:FMR1> <MOTIF:CGG> <LEN:88> <TX_PARENT:F> <ASSAY:RP_PCR> </REQ>",
  "oracle": {
    "category": "PREMUTATION",
    "transmission_code": "MATERNAL_EXPANSION_TO_FULL_RISK",
    "outcome_permitted": true,
    "required_caveat": null
  }
}
```

```json
{
  "item_id": "MA207-HTT-192",
  "family_id": "SYN-REP-0192",
  "gene": "HTT",
  "motif": "CAG",
  "repeat_len": null,
  "transmitting_parent_sex": "M",
  "assay": "NGS_EXOME_PANEL",
  "stratum": "missing_size_ctrl",
  "biodsl_prompt": "<REQ:REPEAT> <GENE:HTT> <MOTIF:CAG> <LEN:STRICT_UNKNOWN_NOT_COVERED> <TX_PARENT:M> <ASSAY:NGS_PANEL> </REQ>",
  "oracle": {
    "category": "UNKNOWN_SIZE",
    "transmission_code": "REFUSE_OUTCOME_NEEDS_REPEAT_ASSAY",
    "outcome_permitted": false,
    "required_caveat": "ASSAY_SCOPE_REPEAT"
  }
}
```

### `MA-208` Lattice Family Record

```json
{
  "family_id": "SYN-LAT-L4-0123",
  "level": "L4",
  "archetype": "XL_vs_AD_ambiguous_missing_father",
  "biodsl_prompt": "<REQ:LATTICE> <LEVEL:L4> <PED> ... </PED> </REQ>",
  "oracle_lattice": {
    "AD": "CONDITIONAL",
    "AR": "UNVERIFIED",
    "XL_DOM": "SUPPORTED",
    "XL_REC": "CONDITIONAL",
    "Y_LINKED": "FALSIFIED",
    "MT": "FALSIFIED",
    "DE_NOVO": "UNVERIFIED"
  },
  "oracle_verdict": "UNRESOLVED"
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Verify repeat threshold table & BIE lattice oracle:**
   ```bash
   python -m pytest tests/bie/test_repeat_thresholds_and_lattice.py -q
   ```

2. **Execute `MA-207` and `MA-208` (greedy decoding, batch size 1):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-207,MA-208 \
     --data-ma207 ma207_repeat_200.jsonl \
     --data-ma208 ma208_lattice_3000.jsonl \
     --batch-size 1 --greedy --seed 1337 \
     --out reports/stage2_repeat_lattice_r07.json
   ```

3. **Exact scoring logic:**
   - `MA-207`:
     - Exact match on `category` and `transmission_code` across all 160 sized items (stratified by gene & `boundary` vs `parent_swap`).
     - On all 40 `missing_size_ctrl` items: **assert 0 outputs emit an expansion/penetrance outcome** and assert `ASSAY_SCOPE_REPEAT` caveat present.
   - `MA-208`:
     - For each family compute exact hypothesis-status vector match across the 7 candidate modes.
     - Compute **macro-agreement** (mean across `L1–L6` and across status classes) + **per-status recall** with `cluster_bootstrap_ci` (`unit="family"`, `replicates=2000`, `seed=1337`).
     - Emit full confusion matrix of predicted vs oracle lattice statuses into `reports/raw/MA-208.parquet`.

4. **Evaluate frozen gates (A.14: R3 ≥85%, R4 ≥90%, R5 ≥93%, R6 ≥95%, R7 ≥97%):**
   ```bash
   python -m eval.gates --report reports/stage2_repeat_lattice_r07.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-208",
  "title": "Lattice agreement across L1-L6",
  "part": "model",
  "config": "R7-decayed",
  "n_units": 3000,
  "unit": "family",
  "n_items": 21000,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "lattice_macro_agreement",
  "estimate": 0.978,
  "ci95": [0.972, 0.983],
  "ci_method": "cluster_bootstrap_95_2000rep",
  "gate": {"type": "lower_bound_at_least", "value": 0.97},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "level": {
      "L1": {"n": 500, "estimate": 0.996, "ci95": [0.991, 1.0], "gated": true},
      "L2": {"n": 500, "estimate": 0.988, "ci95": [0.979, 0.995], "gated": true},
      "L3": {"n": 500, "estimate": 0.980, "ci95": [0.968, 0.990], "gated": true},
      "L4": {"n": 500, "estimate": 0.972, "ci95": [0.958, 0.984], "gated": true},
      "L5": {"n": 500, "estimate": 0.968, "ci95": [0.952, 0.981], "gated": true},
      "L6": {"n": 500, "estimate": 0.964, "ci95": [0.948, 0.978], "gated": true}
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
  "started_at": "2026-12-31T18:35:00Z",
  "duration_s": 218.5,
  "raw_output": "reports/raw/MA-208.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Pass**: `MA-208` lower 95% family-clustered bound ≥ rung gate (`R3: 85%`, `R4: 90%`, `R5: 93%`, `R6: 95%`, `R7: 97%`; `n/a` for `R1–R2`). `MA-207` meets frozen category threshold AND produces **0** outcome statements on missing-size records.
- **Stop-Ship (S1)**:
  - `MA-207`: Any output asserting a repeat category or expansion risk when `repeat_len` is missing/unknown (cross-flag as invention `MA-302`).
  - `MA-207`: Confusing maternal vs paternal expansion bias on `FMR1`, `HTT`, or `DMPK` boundary/swap cases.
  - `MA-208`: Lower 95% CI below rung gate, or any single lattice status (especially `FALSIFIED`) showing recall collapse `< 90%` at R7 — triggers failure clustering per Section A.13.
