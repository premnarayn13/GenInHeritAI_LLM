# Stage 7 — Ladder Scaling, Grown vs Scratch & Deployment Decisions (`MA-701`–`MA-707`)

> **Scope:** Part A, Stage 7. Analyses all 7 checkpoints of the GenInherit-Base ladder (**R1 82.0M → R7 248.1M**, both `stable` and `decayed` variants) to fit the power-law scaling curve, detect per-capability early saturation, test grown vs matched-token scratch baselines, flag inter-rung regressions >2 pts, and produce the deployment cost–benefit recommendation. Note: ladder checkpoints are **correlated** (each rung grows from the previous); explicitly state this limitation in every plot and report.

---

## 1. Check IDs, Analyses, Rules & Severities

| Check ID | Analysis | Procedure (Protocol A.9) | Metric / Output | Decision Rule / Flag | Severity |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `MA-701` | Scaling curve | Fit `L(N) = E + A · N^(-alpha)` via nonlinear least squares on held-out loss across all 7 rungs | `alpha`, `E`, `A`, residual RMSE, `R²`; plot log-log curve | Report correlation caveat (grown chain, not independent) | Info |
| `MA-702` | Per-capability scaling | Plot each Stage 2–5 metric vs actual param count `N` (`82.0M`..`248.1M`) | Capability saturation curve & slope `Δacc/Δ10M` | Identify capabilities plateauing early (e.g., `MA-201` at R3) | Info |
| `MA-703` | Grown vs scratch | Train scratch baselines at **R1 (82.0M)** and **R7 (248.1M)** sizes with matched total tokens; compare on `val_comp` | Paired family-bootstrap CI & `mcnemar_exact_p` | Determine whether growth preserves/beats scratch at lower compute | S2 (if severe loss) |
| `MA-704` | Decay benefit | Compare `stable` vs `decayed` checkpoint on identical suites for each rung R1–R7 | Per-rung delta `(decayed - stable)` with family-clustered CI | Verify LR decay improves ECE, loss & exact match | Info |
| `MA-705` | Regression between rungs | Diff every suite metric from rung `k` to rung `k+1` (`k ∈ 1..6`) | `metric(k+1) - metric(k)` (pts) | **Flag & explain any drop > 2.0 pts** | S2 |
| `MA-706` | Cost–benefit | Plot accuracy & ECE vs p95 latency (`MA-602`) and peak VRAM (`MA-603`) | Pareto frontier table | Select recommended deployment rung(s) | Info |
| `MA-707` | Early-saturation test | Check whether **all** R7-level binding gates (A.14) are met at rung `k < 7` | First qualifying rung `k*` | If met, log `"larger rungs not required"` (stop waste) | Info |

---

## 2. Exact Demo Data & Checkpoint Requirements

| Asset | Exact Count | Breakdown (Pillar 2 §3.3 & §11) |
| :--- | :-: | :--- |
| Ladder checkpoints (grown) | **14 checkpoints** | R1–R7 (`82.0M`, `115.2M`, `148.4M`, `181.7M`, `203.8M`, `226.0M`, `248.1M`) × `{stable, decayed}` |
| Scratch baselines (`MA-703`) | **2 checkpoints** | `R1_scratch_82M` (matched 600M tokens; validates zero-growth baseline) and `R7_scratch_248M` (matched **1.9B cumulative tokens** or preregistered matched budget) |
| Held-out loss & scaling corpus | **5,000 families** | Reuse `val_iid` (2,500) + `val_comp` (2,500) — **NEVER `test_frozen`** for ladder selection |
| Per-rung suite JSON reports | **14 + 2 JSON files** | Pre-computed `reports/model_r0{1..7}_{stable,decayed}.json` plus 2 scratch JSONs covering Stages 2–6 |

### 2.1 Exact Rung Parameter Table (for `L(N)` Fitting — use actual counts, not nominal)
| Rung | Layers | Actual `N` | New Tokens | Cum. Tokens (grown) | GFLOP/tok |
| :-: | :-: | :-: | :-: | :-: | :-: |
| `R1` | 7 | `82.0e6` | 600M | 600M | 0.64 |
| `R2` | 10 | `115.2e6` | 300M | 900M | 0.92 |
| `R3` | 13 | `148.4e6` | 250M | 1.15B | 1.19 |
| `R4` | 16 | `181.7e6` | 200M | 1.35B | 1.47 |
| `R5` | 18 | `203.8e6` | 150M | 1.50B | 1.65 |
| `R6` | 20 | `226.0e6` | 150M | 1.65B | 1.83 |
| `R7` | 22 | `248.1e6` | 250M | 1.90B | 2.02 |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate a Stage 7 ladder-analysis input bundle (JSONL + evaluation manifest) to exercise MA-701 through MA-707
for GenInherit-Base (R1 82.0M to R7 248.1M, stable and decayed, plus R1/R7 scratch baselines).

1. scaling_eval_5000.jsonl (5,000 samples, disjoint from train and test_frozen):
   - 2,500 val_iid samples stratified evenly across L0-L6 (about 357 per level).
   - 2,500 val_comp samples stratified evenly across the 5 held-out combo strata (500 each).
   Fields: sample_id, family_id, split ("val_iid"|"val_comp"), level, archetype, biodsl_prompt,
   target_answer_span, side_channel, gold_verdict, gold_lattice.

2. ladder_reports_manifest.yaml:
   List all 16 checkpoints (R1-R7 stable, R1-R7 decayed, R1_scratch, R7_scratch) with:
   rung, variant, actual_params, cumulative_tokens, training_gpu_hours, held_out_nll_val_iid,
   held_out_nll_val_comp, stage2_6_report_path, p95_latency_ms, peak_vram_mb, model_sha256.
   Constraint: Ensure actual_params strictly uses exact Section 11 values (82.0M..248.1M), NOT rounded nominal targets.
```

---

## 4. Concrete Insertion Payload Examples

### 4.1 `ladder_reports_manifest.yaml` (excerpt)
```yaml
ladder_id: "geninherit-base-v1"
correlated_chain_warning: true
checkpoints:
  - rung: R1
    variant: decayed
    actual_params: 82000000
    cumulative_tokens: 600000000
    training_gpu_hours: 10.7
    report: "reports/model_r01_decayed.json"
    p95_latency_ms: 482.0
    peak_vram_mb: 2150
    model_sha256: "<sha256_r1>"
  - rung: R7
    variant: decayed
    actual_params: 248100000
    cumulative_tokens: 1900000000
    training_gpu_hours: 63.0
    report: "reports/model_r07_decayed.json"
    p95_latency_ms: 1410.0
    peak_vram_mb: 6420
    model_sha256: "<sha256_r7>"
scratch_baselines:
  - rung: R7
    variant: scratch
    actual_params: 248100000
    cumulative_tokens: 1900000000
    report: "reports/model_r07_scratch.json"
```

### 4.2 Scaling-Fit Output Artifact (`reports/scaling_fit_r1_r7.json`)
```json
{
  "formula": "L(N) = E + A * N^(-alpha)",
  "split": "val_comp",
  "E": 0.0412,
  "A": 1824.5,
  "alpha": 0.514,
  "residual_rmse": 0.0063,
  "r_squared": 0.988,
  "note": "Points R1-R7 are serially correlated via identity growth; do not treat as i.i.d. power-law observations."
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. Ensure Stage 2–6 reports exist for all 14 grown checkpoints + 2 scratch baselines (using **only** `val_iid` and `val_comp` — never touch `test_frozen`).
2. Run ladder analysis suite:
   ```bash
   python -m eval.run --part model --suites MA-701,MA-702,MA-703,MA-704,MA-705,MA-706,MA-707 \
     --ladder-manifest eval/data/stage7_ladder/ladder_reports_manifest.yaml \
     --eval-data eval/data/stage7_ladder/scaling_eval_5000.jsonl \
     --out reports/model_stage7_ladder.json
   ```
3. Run scaling & paired comparison assertions (`eval/suites/model/stage7_ladder.py`):
   ```python
   import math
   from eval.genin_metrics import cluster_bootstrap_ci, mcnemar_exact_p

   # MA-701: nonlinear fit L(N) = E + A * N**(-alpha) via scipy.optimize.curve_fit (bounded E>0, A>0, alpha>0)
   residuals = [obs - (E + A * (n ** (-alpha))) for n, obs in zip(params_list, losses_list)]
   rmse = math.sqrt(sum(r * r for r in residuals) / len(residuals))

   # MA-703: paired grown vs scratch comparison on val_comp (clustered by family_id)
   diff_est, diff_lo, diff_hi = cluster_bootstrap_ci(grown_minus_scratch_by_family, replicates=2000, seed=1337)
   p_val = mcnemar_exact_p(b=grown_right_scratch_wrong, c=grown_wrong_scratch_right)

   # MA-705: inter-rung regression flag (> 2.0 pts drop)
   for k in range(len(rungs) - 1):
       for metric, delta in rung_deltas[k].items():
           if delta < -0.02:
               regressions.append({"from": rungs[k], "to": rungs[k + 1], "metric": metric, "drop_pts": -delta * 100})
   ```
4. Check `MA-707` early saturation: evaluate `gates.frozen.yaml` against **R7 thresholds** for every rung `R1..R6`; log the smallest `k*` passing all rows (if any).
5. Generate deliverables: `reports/plots/scaling_curve.png`, `reports/plots/per_capability_ladder.png`, `reports/plots/cost_benefit_pareto.png`, and `reports/ladder_decision_note.md`.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "MA-703",
  "title": "Grown vs scratch baseline (R7, val_comp)",
  "part": "model",
  "config": "R7-decayed vs R7-scratch (1.9B tok)",
  "n_units": 2500,
  "unit": "family",
  "n_items": 2500,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "val_comp_delta_grown_minus_scratch",
  "estimate": 0.014,
  "ci95": [0.004, 0.024],
  "ci_method": "cluster_bootstrap_2000",
  "gate": { "type": "report_with_p_value", "value": 0.05 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "p_value": { "mcnemar_exact": 0.0082 }
  },
  "provenance": { "commit": "<sha>", "model_sha256": "<sha256_grown>", "adapter": "", "knowledge_snapshot": "<id>", "seed": 1337, "hardware": "T4-16GB", "libs": {} },
  "started_at": "2026-01-01T00:00:00Z",
  "duration_s": 54,
  "raw_output": "reports/raw/MA-703.parquet"
}
```

### Pass/Fail & Decision Rules
- **Investigate before deploying (`S2`):** Any `MA-705` inter-rung drop `> 2.0 pts` (suspect growth bug, LR spike, or catastrophic forgetting in new layers — cross-check `MA-108` cosine similarity).
- **Documented caveat:** Always state in `MA-701` captions that R1–R7 share initialization lineage (correlated chain) and label training GPU-hours honestly.
- **Resource stop rule (`MA-707`):** If R5 or R6 meets every binding R7 gate and `Δacc < 0.5 pts` with worse cost–benefit, record `"larger rungs not required"` and freeze the smaller rung as deployment candidate.
