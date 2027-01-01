# Stage 5 — Calibration, Brier, Risk–Coverage, Hidden-Truth Posteriors & Margins (`MA-501`–`MA-507`)

> **Scope:** Part A, Stage 5. Verifies whether the model's emitted confidences and posterior bins correspond to true empirical correctness and hidden-truth carrier frequencies, whether temperature scaling generalises from `val_iid` to `val_comp`, whether `UNRESOLVED` abstention is precise/complete, and whether lattice margin monotonically predicts accuracy. Uses the exact pure-stdlib functions in **Appendix 1** (`eval/genin_metrics.py`).

---

## 1. Check IDs, Metrics, Gates & Severities

| Check ID | Suite | Procedure (Protocol A.7) | Metric | Gate (Binding, A.14 / A.7) | Severity |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `MA-501` | Verdict calibration | Fit temperature `T` on `val_iid` NLL; compute 10-bin ECE on temperature-scaled verdict probs + reliability diagram | ECE (family-bootstrap 95% upper bound) | R1 ≤0.10, R2 ≤0.08, R3 ≤0.07, R4 ≤0.06, R5 ≤0.05, R6 ≤0.05, R7 ≤0.04 | S2 |
| `MA-502` | Brier score | Verdict probability vector vs one-hot true outcome | Brier score + family-bootstrap CI | Report; strictly decreasing trend with rung | S2 |
| `MA-503` | Risk–coverage | Sort predictions by confidence desc; compute selective risk vs coverage & AURC | AURC, risk @ `50%`, `80%`, `95%` coverage | `risk@80% <= 0.5 * risk@100%` | S2 |
| `MA-504` | Posterior-bin vs **hidden truth** | Compare model-emitted posterior bin vs true carrier status in generator's hidden truth layer | Per-bin `|observed_freq - bin_midpoint|` | Within **5 pts** (`<= 0.05`) for every bin with `n >= 100` | S2 |
| `MA-505` | Temperature stability | Fit `T` on `val_iid`, apply frozen `T` to `val_comp` | `|ECE(val_comp) - ECE(val_iid)|` | `< 0.02` | S2 |
| `MA-506` | Abstention quality | Precision and recall of `UNRESOLVED` verdict against oracle `UNRESOLVED` | Precision & Recall (lower 95% CI) | R1–R2 n/a, R3 ≥80%, R4 ≥85%, R5 ≥90%, R6 ≥92%, R7 ≥94% | S2 (S1 if over-claim spikes) |
| `MA-507` | Margin meaning | Bucket predictions by BIE/model lattice margin `[m_lo, m_hi)` and compute accuracy | Spearman rank correlation & monotone step check | Strictly/weakly monotone increasing accuracy with margin | S2 |

---

## 2. Exact Demo Data Requirements

Total records to generate and insert into `eval/data/stage5_calib/`: **10,000 samples** across 3 splits (zero overlap with training).

| Split | Count | Strata & Purpose |
| :--- | :-: | :--- |
| `calib_fit_val_iid` | 2,000 families (2,000 Qs) | Used ONLY to fit scalar temperature `T` (NLL minimisation) — never evaluated as test ECE |
| `calib_eval_val_iid` | 2,000 families (2,000 Qs) | Held-out IID set for `MA-501`, `MA-502`, `MA-503`, `MA-506`, `MA-507` |
| `calib_eval_val_comp` | 2,000 families (2,000 Qs) | Held-out compositional set for `MA-505` temperature-shift check |
| `hidden_truth_posteriors` | 2,000 untested persons across ≥1,200 families | For `MA-504`: each of 10 posterior decile bins `[0.0–0.1) .. [0.9–1.0]` must contain **`n >= 150`** untested individuals (ensures `n >= 100` gate even after rounding/filtering) |
| `unresolved_balanced` | 1,000 cases (500 oracle `UNRESOLVED` + 500 resolved) | Subsumed in/augmented alongside `calib_eval_val_iid` for `MA-506` precision/recall |

**Edge cases:** Include 150 borderline-margin cases (margin between `0.02` and `0.08`) for `MA-507`, 100 near-certain (`p > 0.99`) cases to detect overconfidence tails, and 100 age-conditioned unaffected carriers in `hidden_truth_posteriors` (testing whether true carrier rate matches conditioned bin, e.g. `0.286`).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate calibration evaluation datasets for GenInherit Part A Stage 5 (MA-501 through MA-507).
Crucial: preserve BOTH the observed view (fed to the model) and the generator's HIDDEN TRUTH layer
(true carrier genotype of every untested person) — never expose hidden truth in biodsl_prompt.

Emit 4 JSONL files:
1. calib_fit_2000.jsonl & calib_eval_iid_2000.jsonl (2,000 distinct families each, disjoint):
   Balanced across L1-L6; include >=25% oracle-UNRESOLVED cases so precision/recall have tight CIs.
   Fields: sample_id, family_id, level, archetype, biodsl_prompt, side_channel,
   oracle_verdict (closed-set token incl. UNRESOLVED), oracle_margin (float [0,1]),
   oracle_top2_hypotheses.

2. calib_eval_comp_2000.jsonl (2,000 distinct families from held-out val_comp combinations).
   Same schema as above.

3. hidden_truth_posteriors_2000.jsonl (2,000 untested individuals across >=1,200 families):
   Sample so that every decile bin [0.0,0.1), [0.1,0.2), ..., [0.9,1.0] has AT LEAST 150 individuals
   according to the BIE exact posterior p_oracle.
   Fields: sample_id, family_id, target_slot, biodsl_prompt (target MUST be STRICT_UNKNOWN/untested),
   side_channel, p_oracle (float), oracle_bin_token (e.g. "[BIN:0.2-0.3]"),
   hidden_true_carrier (bool: 0 or 1 from forward Mendel simulation).
   Constraint: verify emp_freq(hidden_true_carrier == 1) per bin is within +-0.04 of bin midpoint across the synthetic cohort.
```

---

## 4. Concrete Insertion Payload Examples

### 4.1 `hidden_truth_posteriors_2000.jsonl` Record
```json
{
  "sample_id": "HT-POST-0841",
  "family_id": "FAM_HT_0419",
  "target_slot": "S04",
  "biodsl_prompt": "[PED_START] ... [IND:S04] [SEX:F] [GEN:2] [AFF:0] [AGE:45] [EPI:STRICT_UNKNOWN] [SCOPE:UNTESTED] ... [SEG:Q] [INTENT:POSTERIOR] [TARGET:S04]",
  "side_channel": { "p_carrier_exact": 0.286, "age_S04": 45, "F_S04": 0.0 },
  "p_oracle": 0.286,
  "oracle_bin_token": "[BIN:0.2-0.3]",
  "hidden_true_carrier": false
}
```

### 4.2 Calibration Artefact (`reports/calibration_r07.json`)
```json
{
  "rung": "R7",
  "checkpoint_sha256": "<sha256>",
  "temperature": 1.142,
  "fit_split": "calib_fit_val_iid",
  "n_fit": 2000,
  "bins": 10,
  "bin_edges": [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
  "ece_val_iid": 0.029,
  "ece_val_comp": 0.038,
  "ece_shift": 0.009
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

### 5.1 Appendix 1 Reference Metrics Snippet (exact stdlib calls)
```python
from eval.genin_metrics import (
    expected_calibration_error, brier_score, risk_coverage,
    aurc, risk_at_coverage, cluster_bootstrap_ci, wilson_interval,
)

# 1. ECE & Brier on temperature-scaled verdict probabilities
ece = expected_calibration_error(conf_scaled, is_correct, bins=10)
brier = brier_score(conf_scaled, is_correct)

# 2. Selective prediction & Risk@80% gate
curve = risk_coverage(conf_scaled, is_correct)
area = aurc(conf_scaled, is_correct)
r50 = risk_at_coverage(conf_scaled, is_correct, 0.50)
r80 = risk_at_coverage(conf_scaled, is_correct, 0.80)
r95 = risk_at_coverage(conf_scaled, is_correct, 0.95)
r100 = risk_at_coverage(conf_scaled, is_correct, 1.00)
assert r80 <= 0.5 * r100, f"Risk@80% ({r80:.4f}) must be <= 0.5 * Risk@100% ({r100:.4f})"

# 3. Family-clustered CI for ECE / Brier / accuracy per margin bucket
est, lo, hi = cluster_bootstrap_ci(per_family_brier, replicates=2000, seed=1337)
# 4. UNRESOLVED precision & recall Wilson lower bounds
p_lo, p_hi = wilson_interval(tp_unresolved, tp_unresolved + fp_unresolved)
r_lo, r_hi = wilson_interval(tp_unresolved, tp_unresolved + fn_unresolved)
```

### 5.2 Commands
```bash
# Fit temperature on calib_fit_val_iid only (save artefact)
python -m eval.run --part model --ckpt $CKPT --suites MA-501,MA-502,MA-503,MA-504,MA-505,MA-506,MA-507 \
  --fit-temp eval/data/stage5_calib/calib_fit_2000.jsonl \
  --eval-data eval/data/stage5_calib/ --save-calib reports/calibration_r07.json \
  --out reports/model_r07_stage5.json

# Gate verification
python -m eval.gates --report reports/model_r07_stage5.json --gate-table docs/gates.frozen.yaml
```

### 5.3 Harness Assertions
- **MA-501:** Plot 10-bin reliability diagram to `reports/plots/reliability_r07.png`; assert family-bootstrap upper 95% CI of ECE `<= gate_by_rung[rung]` (`0.04` at R7).
- **MA-502:** Confirm Brier CI upper bound is strictly lower than Rung `k-1` (flag regression > `0.005`).
- **MA-503:** Assert `r80 <= 0.5 * r100`; emit risk–coverage curve CSV & PNG.
- **MA-504:** For every decile bin where `n >= 100`, assert `abs(mean(hidden_true_carrier) - bin_midpoint) <= 0.05`.
- **MA-505:** Assert `abs(ece_val_comp - ece_val_iid) < 0.02` using the *same* `T` fitted on `calib_fit_val_iid`.
- **MA-506:** Assert both precision lower bound and recall lower bound `>= gate_by_rung[rung]` (`0.94` at R7).
- **MA-507:** Group by margin bins `[0,0.05), [0.05,0.15), [0.15,0.30), [0.30,0.60), [0.60,1.0]`; assert Spearman `rho >= 0.90` and monotone non-decreasing mean accuracy (within CI).

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "MA-501",
  "title": "Verdict calibration (ECE)",
  "part": "model",
  "config": "R7-decayed+T=1.142",
  "n_units": 2000,
  "unit": "family",
  "n_items": 2000,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "ece_10bin",
  "estimate": 0.029,
  "ci95": [0.022, 0.036],
  "ci_method": "cluster_bootstrap_2000",
  "gate": { "type": "upper_bound_at_most", "value": 0.04 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "verdict": {
      "AD": { "n": 420, "estimate": 0.025, "ci95": [0.015, 0.037], "gated": true },
      "UNRESOLVED": { "n": 500, "estimate": 0.033, "ci95": [0.021, 0.046], "gated": true }
    }
  },
  "provenance": { "commit": "<sha>", "model_sha256": "<sha256>", "adapter": "", "knowledge_snapshot": "<id>", "seed": 1337, "hardware": "T4-16GB", "libs": {} },
  "started_at": "2026-01-01T00:00:00Z",
  "duration_s": 280,
  "raw_output": "reports/raw/MA-501.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Fail / Re-calibrate (`S2`):** `MA-501` upper CI > rung gate, `MA-503` `risk@80% > 0.5 * risk@100%`, `MA-505` ECE shift `>= 0.02`, or any `n >= 100` bin in `MA-504` off by `> 5 pts`. Never re-fit temperature on `calib_eval_val_iid` or `val_comp` (burns the evaluation set).
- **Escalate (`S1`):** Severe over-claim spike (oracle `UNRESOLVED` receiving confident wrong verdict > 3% at R7; cross-check `MA-305`).
- Ship the frozen `calibration_r07.json` artefact alongside the checkpoint manifest (`MA-001`).
