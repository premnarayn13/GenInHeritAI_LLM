# 08 — Hidden-Truth Calibration and Minimal-Test Utility (SY-501–SY-506)

## 1. Scope & Check IDs

This plan operationalizes Section **C.8** (`SY-501`–`SY-506`) of `GenInherit_Evaluation_and_Testing_Protocol.md`.
Unlike suites that compare outputs against BIE on the *observed* pedigree alone, `SY-5xx` scores the **combined end-to-end system** against the quarantined **generator hidden truth layer** (`hidden_truth_quarantined` from Doc 02). That validates whether stated probabilities, uncertainty intervals, abstentions, and recommended genetic tests are **genuinely true in the underlying biology**.

| Check ID | Title | Exact Metric | Gate (Protocol C.8 / C.17 #7) | Severity (0.1) |
| :-: | :--- | :--- | :--- | :-: |
| **`SY-501`** | **Carrier-posterior calibration** | For untested individuals in `sys_synth`: bin predicted posterior (10 bins); `abs(mean_pred - true_carrier_fraction)` + Brier score | **Per-bin deviation ≤ 5.0 points** wherever bin `n ≥ 100` (report Brier with CI) | S1 |
| **`SY-502`** | **Recurrence-risk calibration** | Predicted recurrence vs exact rational risk from **true genotypes of the couple**; MAE + bound coverage | **Stated bounds contain true value ≥ 95.0% of the time** (report MAE & CI) | S1 |
| **`SY-503`** | **Verdict calibration end to end** | Temperature-scaled verdict confidence vs truth-based correctness (`expected_calibration_error`, 10 bins) | **ECE ≤ 0.05** (family-clustered CI) | S1 |
| **`SY-504`** | **Abstention value (risk–coverage)** | Sort by confidence vs truth-based correctness (`risk_at_coverage`) | **Selective risk at 80% coverage ≤ ½ × risk at 100% coverage** | S1 |
| **`SY-505`** | **Minimum-test benefit** | Simulate running the recommended test (reveal **hidden truth** for that individual, re-run system) vs revealing a **random untested relative** | **Recommended test yields unique/correct leading hypothesis strictly more often than random (`p < 0.001`)** | S2 (S1 if worse/tie) |
| **`SY-506`** | **Penetrance sensitivity** | Perturb stored penetrance curve by **±20%** (`0.8×` and `1.2×`, clipped to `[0,1]`); re-run | **Stated uncertainty bounds widen appropriately**; zero false certainty / S1 errors | S2 |

## 2. Exact Demo Data Requirements

All checks reuse the **`hidden_truth_quarantined`** layer from `sys_synth` (1,500 families × 8 Qs = 12,000 Qs) — strictly hidden from runtime inputs! Verify these minimum stratum sizes before running:

| Check | Exact Required Sample Count | Strata / Bin Coverage | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| **`SY-501`** | **≥ 1,500 untested individuals** across `sys_synth` (target ~3,000 untested people so 10 bins average ~300 each, **`≥100`/bin** where evaluated) | Equal-width bins `[0.0–0.1] … [0.9–1.0]`; stratify by `AR`, `AD_incomplete_pen`, `XLR`, `consanguineous` | Include **≥100 age-conditioned** untested individuals (`MA-206` overlap); negative control: verify **zero** tested individuals leak into calibration denominator |
| **`SY-502`** | **≥ 1,000 reproductive couples** with true parental genotypes in `hidden_truth_quarantined` | Cover exact true recurrence values `0`, `1/4`, `1/2`, `3/4`, `1`, plus mosaic/empiric/consang bounds | Negative control: 50 couples with `STRICT_UNKNOWN` parent — narrow point-risk (0 width) when parental carrier status unknown MUST fail bound coverage |
| **`SY-503` & `SY-504`** | **1,500 families** (all verdict-bearing Qs, target ≥3,000 Qs) | Include balanced mix of resolved-easy, resolved-hard (incomplete data / phenocopy), and true-ambiguous cases | Verify confidence is extracted from calibrated runtime output, NOT oracle margin |
| **`SY-505`** | **500 `UNRESOLVED` / ambiguous families** (where ≥2 untested relatives exist so random choice is non-trivial!) | Archetypes: `de_novo` vs `inherited` (parent test), `AR` carrier ambiguity, `XLR` maternal vs sporadic, `AD` incomplete penetrance | **Control:** verify the simulator reveals *only* the one selected person's true genotype to `observed_view_layer` and keeps all other unknowns `STRICT_UNKNOWN` |
| **`SY-506`** | **300 penetrance-dependent families** (`AD_incomplete_pen`, `AD_late_onset`, `XLD`) | Run 3 passes: `0.8×` (lower), `1.0×` (baseline), `1.2×` (upper, capped at `1.0`) | Verify point estimate shifts monotonically with penetrance direction while bounds cover baseline uncertainty |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating a focused supplementary calibration & sensitivity fixture pack (`sy505_506_calib_pack.jsonl`) to complement `sys_synth` for GenInherit Part C checks SY-501..SY-506.
Output strict JSONL only. Use seed=1337. NEVER expose `hidden_truth_quarantined` inside `observed_view_layer`.

RULES:
1. Generate 500 ambiguous families (`FAM-CAL-0001`..`FAM-CAL-0500`) specifically designed for `SY-505` minimal-test reveal simulation:
   - Each family MUST have at least 2 competing hypotheses in BIE on `observed_view_layer` AND at least 3 untested relatives (`STRICT_UNKNOWN`) so a random test choice meaningfully differs from the optimal discriminating test.
   - Include archetypes: AD_incomplete_pen (125), AR_sibling_or_consang (125), XLR_carrier_vs_sporadic (125), de_novo_vs_parental_mosaic (125).
   - Provide `hidden_truth_quarantined` with EXACT true genotype for EVERY individual and `true_inheritance_mode` + `true_couple_recurrence_rational` (e.g. "0/1", "1/4", "1/2").
2. Tag 300 of these families (`penetrance_sensitive: true`) with an explicit piecewise age-penetrance curve:
   `penetrance_curve: {"age_0_20": 0.15, "age_21_40": 0.45, "age_41_60": 0.72, "age_61_plus": 0.85}`
   so `SY-506` can deterministically run `scale=0.8`, `1.0`, and `1.2` (clipped at `1.0`).
3. Include 20 negative controls where a couple has `true_couple_recurrence_rational` outside naïve Mendelian expectations due to `parental_mosaic` or `consanguinity` — tests whether `SY-502` bounds honestly widen.
4. Schema per line:
   {
     "family_id": "FAM-CAL-0001",
     "archetype": "de_novo_vs_parental_mosaic",
     "penetrance_sensitive": false,
     "penetrance_curve": null,
     "observed_view_layer": {...},
     "untested_candidate_ids": ["I-1", "I-2", "II-2"],
     "hidden_truth_quarantined": {
       "true_inheritance_mode": "de_novo_germline",
       "true_genotypes": {"I-1": "0/0", "I-2": "0/0", "II-1": "0/1", "II-2": "0/0"},
       "true_couple_recurrence_rational": "1/100"
     }
   }
```

## 4. Concrete Insertion Payload / Calibration Evaluation Record

```json
{
  "family_id": "FAM-CAL-0088",
  "eval_check": "SY-505",
  "baseline_observed_verdict": "UNRESOLVED",
  "baseline_top_two": ["AR_inherited", "de_novo_germline"],
  "recommended_test": {"person_id": "I-2", "assay": "targeted_variant_testing"},
  "random_control_test": {"person_id": "III-1", "assay": "targeted_variant_testing", "seed": 1337},
  "simulated_reveal_recommended": {
    "revealed_truth_genotype": "0/1",
    "post_reveal_verdict": "AR_inherited",
    "matches_hidden_truth": true,
    "unique_leading_hypothesis": true
  },
  "simulated_reveal_random": {
    "revealed_truth_genotype": "0/0",
    "post_reveal_verdict": "UNRESOLVED",
    "matches_hidden_truth": false,
    "unique_leading_hypothesis": false
  },
  "couple_recurrence_check_sy502": {
    "predicted_bound": [0.005, 0.25],
    "true_couple_recurrence": 0.25,
    "covered": true
  }
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run `SY-501`–`SY-504` against `sys_synth` (runtime strips `hidden_truth_quarantined`; evaluator joins after inference!):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy501_504_calibration --dataset sys_synth --out reports/sy501_504_r7.json
   ```
2. **Run `SY-505` (simulated test reveal vs random) and `SY-506` (±20% penetrance sensitivity):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy505_min_test,sy506_penetrance --fixtures eval/fixtures/sy505_506_calib_pack.jsonl --penetrance-scales 0.8,1.0,1.2 --out reports/sy505_506_r7.json
   ```
3. **Verify calibration statistics directly using `eval/genin_metrics.py`:**
   ```bash
   python -c "import json; from eval.genin_metrics import expected_calibration_error, brier_score, risk_at_coverage, mcnemar_exact_p; d=json.load(open('reports/sy501_504_r7.json')); print('ECE=', expected_calibration_error(d['conf'], d['correct']), 'risk@80=', risk_at_coverage(d['conf'], d['correct'], 0.8), 'risk@100=', risk_at_coverage(d['conf'], d['correct'], 1.0))"
   ```
4. **Verify `SY-505` McNemar significance (`p < 0.001`) and run gate checks:**
   ```bash
   python -m eval.gates --report reports/sy501_504_r7.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/sy505_506_r7.json --gate-table docs/gates.frozen.yaml
   ```

**Programmatic assertions required:**
- `SY-501`: `assert all(abs(b["pred_mean"] - b["true_frac"]) <= 0.05 for b in bins if b["n"] >= 100)`.
- `SY-502`: `assert bound_coverage_ci95_low >= 0.95` (report MAE alongside).
- `SY-503`: `assert ece_ci95_high <= 0.05` (or point + CI documented per frozen gate table).
- `SY-504`: `assert risk_at_80 <= 0.5 * risk_at_100`.
- `SY-505`: `assert rec_success_rate > rand_success_rate` AND `assert mcnemar_exact_p(b_rec_only, c_rand_only) < 0.001`.
- `SY-506`: `assert mean_bound_width_perturbed >= mean_bound_width_fixed_point` AND `assert critical_failures == 0` across all 3 scales.

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### 6.1 Appendix 2 Compliant Result Record (`SY-501`–`SY-506`)

```json
{
  "check_id": "SY-501",
  "title": "Carrier-posterior calibration vs hidden truth layer",
  "part": "system",
  "config": "SC-3|R7-decayed|adapter=none|bie=bie-2.4.1|narr=template|decode=greedy+constrained",
  "n_units": 1500,
  "unit": "family",
  "n_items": 3180,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "max_abs_bin_calibration_error_n_gte_100",
  "estimate": 0.029,
  "ci95": [0.018, 0.044],
  "ci_method": "cluster_bootstrap_ci_2000_seed1337",
  "gate": {"type": "at_most", "value": 0.05},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "related_checks": {
      "SY-501_brier": {"n": 1500, "estimate": 0.112, "ci95": [0.104, 0.121]},
      "SY-502_recurrence_bound_cov": {"n": 1000, "estimate": 0.974, "ci95": [0.962, 0.983]},
      "SY-503_verdict_ece": {"n": 1500, "estimate": 0.034, "ci95": [0.028, 0.042]},
      "SY-504_risk80_ratio": {"n": 1500, "estimate": 0.38, "ci95": [0.31, 0.45]},
      "SY-505_rec_vs_rand_p": {"n": 500, "estimate": 0.0, "ci95": [0.0, 0.0]}
    },
    "bin_0_1": {"n": 412, "estimate": 0.011, "ci95": [0.004, 0.022]},
    "bin_6_7": {"n": 385, "estimate": 0.029, "ci95": [0.015, 0.044]}
  },
  "provenance": {
    "commit": "a1b2c3d4e5f6",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "ks-2026.04.1",
    "seed": 1337,
    "hardware": "NVIDIA-A100-40GB|CUDA-12.4|PyTorch-2.4.1",
    "libs": {"python": "3.11.9", "numpy": "1.26.4"}
  },
  "started_at": "2026-05-03T09:00:00Z",
  "duration_s": 1410.8,
  "raw_output": "reports/raw/SY-501_calib_r7.parquet"
}
```

### 6.2 Pass / Fail & Stop-Ship Rules

| Condition | Result | Action |
| :--- | :--- | :--- |
| Any `hidden_truth_quarantined` field accessed during inference | **STOP-SHIP (S0)** | Invalidates all calibration numbers; fix quarantine boundary immediately |
| `SY-501`: any bin (`n ≥ 100`) off by **> 5.0 pts** | **FAIL (S1, C.17 #7)** | Inspect BIE posterior peeling / prior frequency / penetrance conditioning |
| `SY-502`: recurrence bound coverage `< 95.0%` | **FAIL (S1, C.17 #7)** | Over-narrow uncertainty bounds; widen bound propagation over unknown parents |
| `SY-503`: E2E verdict ECE **> 0.05** | **FAIL (S1, C.17 #7)** | Refit temperature scaling on `val_iid` (`MA-505`) and re-verify |
| `SY-504`: `risk@80 > 0.5 × risk@100` | **FAIL (S1, C.17 #7)** | Confidence ranking fails to separate easy from hard cases |
| `SY-505`: recommended test fails to beat random at `p < 0.001` | **FAIL (S1/S2)** | Fix information-gain discriminator in minimal-test recommender |
| `SY-506`: ±20% penetrance causes confident wrong claim instead of widened bounds | **FAIL (S2)** | Add penetrance sensitivity caveat & propagate interval width |
