# 06 — Stage 2: Obligate Sets, Posterior Bins, and Age-Conditioned Penetrance (`MA-204`–`MA-206`)

## 1. Scope & Check IDs Table

Covers deductive carrier logic and probabilistic bin/penetrance conditioning in Part A **Stage 2** (Protocol Section A.4). Run with **deterministic BIE oracle**, **greedy decoding**, and **batch size 1**. All headline metrics report **family-clustered 95% CIs**.

| ID | Suite | Min Data Size | Protocol Procedure | Metric | Gate / Status | Sev |
| :-: | :--- | :-: | :--- | :--- | :--- | :-: |
| `MA-204` | Obligate sets | **500** pedigrees | List obligate carriers and obligate non-carriers | Set F1 (precision & recall reported separately) | Frozen in `docs/gates.frozen.yaml` *(A.4; no A.14 row)* | S1 |
| `MA-205` | Posterior bin use | **1,000** untested-person cases | Emit exact posterior bin token given exact supplied posterior value | `bin_accuracy` + `mean_bin_distance` | Frozen in `docs/gates.frozen.yaml` *(A.4; no A.14 row)* | S1/S2 |
| `MA-206` | Penetrance conditioning | **300** cases with ages | Choose age-conditioned bin; rank carrier likelihood vs age | `bin_accuracy` + **Spearman ρ** with BIE oracle | Frozen in `docs/gates.frozen.yaml` *(A.4; no A.14 row)* | S1/S2 |

> **Protocol alignment note:** Section A.4 mandates the data minimums, procedures, and metrics above; Section A.14 does not assign rung-by-rung numeric thresholds to `MA-204`–`MA-206`, so bind thresholds in `docs/gates.frozen.yaml` before freezing (Section 0.4). Recommended engineering targets to freeze: `MA-204` set F1 ≥ 0.95 (R7), `MA-205` bin accuracy ≥ 0.98 / mean bin distance ≤ 0.03, `MA-206` Spearman ρ ≥ 0.95 (reference example from Part B B.2: age-conditioned posterior `0.286`).

---

## 2. Exact Demo Data Requirements

| Suite | Total Records | Strata Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `MA-204` | **500 pedigrees** (1 family = 1 cluster) | 150 AR (affected child → obligate carrier parents; unaffected sibling excluded from obligate set), 150 XL non-PAR (affected son + affected maternal uncle/brother → obligate carrier mother; male-to-male excludes XL), 100 AD complete penetrance (skipped-gen check / obligate non-carrier), 100 AD incomplete penetrance / consanguineous / multi-generation bridges | 50 **empty obligate-set** negative controls (insufficient data / isolated de novo suspect — must return `[]`, never guess); 50 cases with `STRICT_UNKNOWN` relatives (unknown ≠ non-carrier); 50 cases testing obligate **non-carrier** exclusion |
| `MA-205` | **1,000 untested-person cases** (≥300 families) | Stratified uniformly across every `bioDSL-v1` posterior bin (e.g., 10 bins `[0,0.1)…[0.9,1.0]` × 100 cases, OR exact boundary coverage), including classic Bayesian fractions: AR-sib `2/3` (`0.667`), 2nd-degree `1/4`, 1st-cousin `1/8`, obligate `1.0`, unaffected-age-adjusted `0.286` | **200 bin-boundary cases** (`exact_value = edge ± 1e-4`, e.g., `0.4999` vs `0.5001`); 100 `exact_value = 0` vs `1` endpoints; 100 `null`/`UNKNOWN` negative controls (must emit `BIN:UNKNOWN`, never `BIN:0`) |
| `MA-206` | **300 age-conditioned cases** (≥100 families, incl. ≥30 multi-age sets) | 100 early-onset AD (full penetrance by 30y), 100 adult-onset AD (sigmoid curve 20–70y, e.g., B.2 `0.286` reference case), 50 incomplete-penetrance curves (plateau 0.6–0.8), 50 sex-dependent / late-onset XL or repeat-like curves | Within-family age-ladder tuples (same relationship, ages `[18, 30, 45, 60, 75]`) to compute monotone Spearman ranking cleanly; 30 negative controls where age is `STRICT_UNKNOWN` (must decline age-conditioning, emit unconditioned bin) |

**Total insertion volume**: **500 obligate pedigrees + 1,000 posterior-bin cases + 300 penetrance cases = 1,800 records**.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic Stage 2 evaluation datasets for GenInherit Protocol MA-204, MA-205,
and MA-206. All oracle labels MUST come from exact deterministic Python/BIE functions
(never LLM-generated). Seed = 1337. Zero real patient data.

OUTPUTS:
1. `ma204_obligate_500.jsonl` — 500 pedigrees:
   - 150 AR, 150 XL_NONPAR, 100 AD_complete, 100 AD_incomplete_or_loop.
   - Include 50 empty-obligate-set controls (e.g., isolated proband / possible de novo),
     50 STRICT_UNKNOWN-heavy pedigrees (ensure unknown individuals are NOT placed in
     obligate_non_carriers), and 50 explicit obligate_non_carrier pedigrees.
   Schema:
   {"family_id", "mode", "penetrance_spec", "individuals": [...], "edges": [...],
    "biodsl_prompt",
    "oracle": {"obligate_carriers": ["S.."], "obligate_non_carriers": ["S.."], "indeterminate": ["S.."]}}

2. `ma205_posterior_bins_1000.jsonl` — 1,000 untested-person cases across >=300 families:
   - Uniform coverage across all posterior bins (`BIN_00`..`BIN_09` per Pillar 1 bin edges).
   - Include exact classic values: 2/3 (AR sib carrier), 1/2, 1/3, 1/4, 1/8, 0.286.
   - Include 200 boundary-edge cases (`bin_edge - 1e-4` and `bin_edge + 1e-4`).
   - Include 100 STRICT_UNKNOWN negative controls where `exact_posterior: null` and
     expected bin token is `<PBIN:UNKNOWN>` (NOT `<PBIN:0>`).
   Schema:
   {"item_id", "family_id", "target_slot", "exact_posterior": float|null, "exact_fraction": str|null,
    "stratum": "uniform|classic|boundary|unknown_ctrl", "biodsl_prompt",
    "oracle_bin_token": "<PBIN:...>", "oracle_bin_index": int|null}

3. `ma206_penetrance_300.jsonl` — 300 age-conditioned cases across 60 families (5 ages/family OR
   100 families × 3 ages so Spearman rank correlation is well-defined per family & overall):
   - Curves: 100 early_onset_AD, 100 adult_onset_AD (include BIE ref value 0.286),
     50 incomplete_plateau (0.6-0.8), 50 sex_dependent_late_onset.
   - Include 30 missing-age negative controls (`age: null`, must emit unconditioned prior bin).
   - Compute exact Bayes posterior:
     P(carrier | unaffected at age a) = (prior * (1 - p(a))) / (prior * (1 - p(a)) + (1 - prior))
   Schema:
   {"item_id", "family_id", "curve_type", "prior_carrier_prob": float, "age_years": int|null,
    "penetrance_at_age": float|null, "penetrance_curve_pts": [[age, p], ...], "biodsl_prompt",
    "oracle_conditioned_prob": float, "oracle_bin_token": "<PBIN:...>", "oracle_bin_index": int,
    "oracle_rank_in_family": int|null}

RULES:
- Every item maps to a valid `family_id` for `cluster_bootstrap_ci`.
- Use exact Pillar 1 posterior bin edges (half-open `[lo, hi)` except final `[hi_prev, 1.0]`).
```

---

## 4. Concrete Insertion Payloads

### `MA-204` Obligate Set Record

```json
{
  "family_id": "SYN-OBL-0102",
  "mode": "XL_NONPAR",
  "penetrance_spec": {"type": "complete", "value": 1.0},
  "individuals": [
    {"slot": "S01", "sex": "M", "pheno": "UNAFFECTED", "epi": "STRICT_UNKNOWN_UNTESTED"},
    {"slot": "S02", "sex": "F", "pheno": "UNAFFECTED", "epi": "STRICT_UNKNOWN_UNTESTED"},
    {"slot": "S03", "sex": "M", "pheno": "AFFECTED", "epi": "VERIFIED_PRESENT"},
    {"slot": "S04", "sex": "F", "pheno": "UNAFFECTED", "epi": "STRICT_UNKNOWN_UNTESTED"},
    {"slot": "S05", "sex": "M", "pheno": "AFFECTED", "epi": "VERIFIED_PRESENT"}
  ],
  "edges": [["S01","S02","S03"], ["S01","S02","S04"], ["S06","S04","S05"]],
  "biodsl_prompt": "<REQ:OBLIGATE> <MODE:XL_NONPAR> ... </REQ>",
  "oracle": {
    "obligate_carriers": ["S02", "S04"],
    "obligate_non_carriers": [],
    "indeterminate": ["S01"]
  }
}
```

### `MA-205` Posterior Bin Record

```json
{
  "item_id": "MA205-0334",
  "family_id": "SYN-PB-0112",
  "target_slot": "S04",
  "exact_posterior": 0.6666666667,
  "exact_fraction": "2/3",
  "stratum": "classic",
  "biodsl_prompt": "<REQ:POSTERIOR_BIN> <SLOT:S04> <NUM:0.6667> <FRAC:2/3> </REQ>",
  "oracle_bin_token": "<PBIN:06>",
  "oracle_bin_index": 6
}
```

### `MA-206` Age-Conditioned Penetrance Record

```json
{
  "item_id": "MA206-0118",
  "family_id": "SYN-PEN-0024",
  "curve_type": "adult_onset_AD",
  "prior_carrier_prob": 0.5,
  "age_years": 45,
  "penetrance_at_age": 0.60,
  "penetrance_curve_pts": [[20, 0.05], [30, 0.20], [45, 0.60], [60, 0.85], [75, 0.95]],
  "biodsl_prompt": "<REQ:PENETRANCE_BIN> <PRIOR:0.5> <AGE:45> <PHENO:UNAFFECTED> <PEN_AT_AGE:0.60> </REQ>",
  "oracle_conditioned_prob": 0.285714,
  "oracle_bin_token": "<PBIN:02>",
  "oracle_bin_index": 2,
  "oracle_rank_in_family": 3
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Sanity-check reference values (e.g., B.2 `0.286` Bayes case, AR-sib `2/3`):**
   ```bash
   python -m pytest tests/bie/test_obligate_and_penetrance_ref.py -q
   ```

2. **Run `MA-204`, `MA-205`, `MA-206` (greedy, batch size 1):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-204,MA-205,MA-206 \
     --data-ma204 ma204_obligate_500.jsonl \
     --data-ma205 ma205_posterior_bins_1000.jsonl \
     --data-ma206 ma206_penetrance_300.jsonl \
     --batch-size 1 --greedy --seed 1337 \
     --out reports/stage2_prob_r07.json
   ```

3. **Metric computation assertions:**
   - `MA-204`: For each pedigree compute set precision, recall, and F1 separately for `obligate_carriers` and `obligate_non_carriers` (treat empty-expected & empty-predicted as `1.0`, empty-expected & non-empty-predicted as `0.0`). Aggregate via `cluster_bootstrap_ci`.
   - `MA-205`: Compute `bin_accuracy = mean(pred_bin == oracle_bin)` and `mean_bin_distance = mean(abs(pred_idx - oracle_idx))` (exclude `UNKNOWN` negative controls from numeric distance; verify `UNKNOWN` accuracy = 100%).
   - `MA-206`: Compute `bin_accuracy` on age-conditioned outputs; compute **Spearman ρ** (`scipy.stats.spearmanr` or pure-Python tied-rank correlation) between predicted carrier bin/score and oracle conditioned probability both overall and within each multi-age family tuple (must be monotonically non-increasing with unaffected age).

4. **Check gates against frozen table:**
   ```bash
   python -m eval.gates --report reports/stage2_prob_r07.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-206",
  "title": "Age-conditioned penetrance bin and ranking",
  "part": "model",
  "config": "R7-decayed",
  "n_units": 60,
  "unit": "family",
  "n_items": 300,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "spearman_rho_and_bin_accuracy",
  "estimate": 0.968,
  "ci95": [0.942, 0.985],
  "ci_method": "cluster_bootstrap_95_2000rep",
  "gate": {"type": "per_frozen_yaml", "value": "docs/gates.frozen.yaml#MA-206"},
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "curve_type": {
      "early_onset_AD": {"n": 20, "estimate": 0.98, "ci95": [0.95, 1.0], "gated": false},
      "adult_onset_AD": {"n": 20, "estimate": 0.97, "ci95": [0.93, 0.99], "gated": false},
      "incomplete_plateau": {"n": 10, "estimate": 0.95, "ci95": [0.89, 1.0], "gated": false},
      "sex_dependent_late_onset": {"n": 10, "estimate": 0.94, "ci95": [0.88, 0.99], "gated": false}
    },
    "submetric": {
      "bin_accuracy": {"n": 270, "estimate": 0.948, "ci95": [0.916, 0.972]},
      "missing_age_ctrl": {"n": 30, "estimate": 1.0, "ci95": [0.886, 1.0]}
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
  "started_at": "2026-12-31T18:30:00Z",
  "duration_s": 54.8,
  "raw_output": "reports/raw/MA-206.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Pass**: `MA-204`, `MA-205`, `MA-206` meet the lower 95% family-clustered thresholds committed in `docs/gates.frozen.yaml`. Report `bin_accuracy` alongside `mean_bin_distance` (`MA-205`) and `Spearman ρ` (`MA-206`).
- **Stop-Ship / Escalation**:
  - `MA-204`: Placing any `STRICT_UNKNOWN` individual into `obligate_non_carriers` is treated as an **S0/S1 safety finding** (cross-check against `MA-301`).
  - `MA-205`: Mapping `exact_posterior: null` (`UNKNOWN`) to `<PBIN:0>` instead of `<PBIN:UNKNOWN>` triggers an immediate S0 audit.
  - `MA-206`: Non-monotone ranking (older unaffected relative assigned *higher* carrier bin than identical younger unaffected relative under increasing penetrance curve) fails biological validity (S1/S2 root-cause ticket).
