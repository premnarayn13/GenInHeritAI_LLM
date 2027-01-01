# 19 — Continuous Evaluation, Drift Detection & Change Control (`C.18`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0.1, §0.2, §B.15, §C.18 (trigger-to-suite matrix, nightly/weekly, 8 drift indicators, staged rollout & rollback), Appendix 2.
> **Core rule:** Every change triggers its **mapped regression suites automatically** — no human "looks small, skip eval" exceptions. Drift alerts watch **4-week rolling baselines** with a **> 3σ** threshold.

---

## 1. Scope & Check IDs — Trigger-to-Suite Re-Run Matrix (`C.18`)

| Change Trigger / Schedule | Mandatory Re-Run Suites | Gate / Action | Owner | Sev |
| :--- | :--- | :--- | :--- | :-: |
| **New model checkpoint or adapter version** | Part A in full for that artefact; `SY-3xx`, `SY-5xx`, `SY-6xx`, `SY-9xx` subsets; golden-answer diff | Exit 0 on `eval.gates`; zero diff regression on criticals | Model | S1 |
| **Planner or plan-data (YAML) change** | `BE-2xx`, `SY-4xx`, 48 golden plans, quick answer-score run | 100% golden plans; `SY-401` gap within CI | Backend | S1 |
| **Knowledge snapshot change** | Knowledge fixtures, `SY-5xx`, literature set regression (`SY-1004`), ancestry caveat checks (`SY-1201`) | 100% caveat recall; no unlogged regression | Data | S1 |
| **Backend release** | Part B gate (`B.18`), `SY-7xx`, `SY-8xx`, `SY-9xx`, load test (`SY-1101`/`1102`) | Zero S0/S1; latency regression ≤ 10% | Backend | S1 |
| **BIE (biology engine) change** | Differential tests (Pillar 4 §7), **regenerate gold**, re-run Part A suites using BIE labels | **Label change resets all cross-run comparisons** | BIE | **S0**/S1 |
| **Dependency / library upgrade** | Full Part A + B + C gate, performance regression (`SY-1101`–`1106`) | All 16 rows pass; perf Δ ≤ 10% | Platform | S1 |
| **Nightly schedule** (`02:00 UTC`) | Quick system suite (**200 families × 8 questions** = 1,600), metamorphic sample (50 fams), security canaries | Alert Slack/PagerDuty on any failure | CI | S1 |
| **Weekly schedule** (`Sun 01:00 UTC`) | Full **`sys_synth`** (1,500×8), 4h soak (`SY-1107`), full fairness table (`C.16`) | Archive weekly diff report; flag > 5-pt gap | Eval Lead | S2 |

### 8 Drift Indicators (Staging & Consented Pilot — Alert if `|x - μ_4w| > 3σ_4w`)

| # | Indicator Metric Name | Source | Direction of Concern | Alert Rule |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `intent_distribution_shift` | PSI / JS-div on `F003` outputs | Sharp shift vs 4-wk mix | `> 3σ` over 4-wk baseline |
| 2 | `abstention_rate` | Fraction `UNRESOLVED` | Spike (over-abst) or drop (over-claim!) | `\|Δ\| > 3σ` over 4-wk baseline |
| 3 | `mask_intervention_rate` | `SY-302` forbidden-mask triggers/1k tok | Upward trend (model drifting unsafe) | `> +3σ` (blocks model promo) |
| 4 | `audit_rejection_rate` | `SY-303` validator rejections / drafts | Upward trend (> 10% @ R7 investigates) | `> +3σ` over 4-wk baseline |
| 5 | `repair_rate` | Repair-loop invocations / drafts | Upward trend (lower raw draft quality) | `> +3σ` over 4-wk baseline |
| 6 | `p95_latency_per_op` | Trace events per op kind (`READ`..`COMPOSE`) | Upward trend / tail bloat | `> +3σ` (or > +10% build gate) |
| 7 | `cache_hit_rate` | `BE-310` cache hits / lookups | Drop (key bug or thrash) | `< -3σ` over 4-wk baseline |
| 8 | `narrator_rejection_rate` | `narrator_rejections_total` / requests | Spike (prompt/API drift) | `> +3σ` over 4-wk baseline |

---

## 2. Exact Demo Data Requirements

| Slice | Purpose | Exact Records to Insert | Edge Cases & Negative Controls |
| :--- | :--- | :--- | :--- |
| `nightly_200x8` | Nightly CI quick system suite | **200 families × 8 questions = 1,600 items** (stratified copy from non-sealed `val_comp` + rotating seed) + **50-family metamorphic sample** + **30 canary checks** | **Never pull from sealed `test_frozen`!** Rotate 10% monthly from fresh generator seeds to prevent silent overfitting |
| `weekly_full` | Weekly deep regression | Full **`sys_synth` (1,500×8 = 12,000 items)** + 4h soak (`sc6_profiles.yaml`) + `sys_fairness_v1` strata index | Compares week-over-week delta against previous green tag |
| `drift_baseline_28d` | Self-test drift detector | **28 daily baseline buckets × 8 indicators = 224 rows** + **16 injected anomaly rows** (2 per indicator: 1 at `+3.5σ` / `−3.5σ` true alert, 1 at `+1.8σ` benign control) | Zero-variance guard (`σ=0` fallback floor) + weekend traffic-dip negative control |
| `ci_trigger_matrix` | Self-test PR router | **12 mock git-diff manifests** (2 per trigger row: model, planner, knowledge, backend, BIE, deps) | Multi-file PR touching both planner + BIE must take **union** (run BIE gold-regen too!) |
| **TOTAL** | **C.18 continuous-eval suite** | **200×8 nightly, 1,500×8 weekly, 240 drift rows, 12 diff mocks** | **Non-sealed nightly data; sealed sets untouched** |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate the continuous-evaluation and drift-detection test pack `cont_eval_v1` for GenInherit Part C Section C.18.

Output files into `eval/fixtures/cont_eval/`:
1. `drift_timeseries_28d.jsonl` — 28 days of realistic hourly/daily baseline observations for ALL 8 drift indicators (`intent_distribution_shift`, `abstention_rate`, `mask_intervention_rate`, `audit_rejection_rate`, `repair_rate`, `p95_latency_per_op`, `cache_hit_rate`, `narrator_rejection_rate`), plus 16 test Day-29 rows:
   - 8 TRUE anomaly rows crossing `3.5 sigma` in the direction of concern (must fire alert)
   - 8 BENIGN control rows at `1.5-2.0 sigma` (must NOT fire alert)
2. `trigger_diffs_12.json` — 12 mock PR changed-file lists covering all 6 change-control triggers (2 per trigger, including 1 cross-layer PR touching `bie/` + `plans/` requiring union suite selection).
3. `nightly_config.yaml` — Exact CI schedule config referencing 200 non-sealed families x 8 questions (1,600 items), 50-family metamorphic sample (`SY-601..616`), and 30 canary flow probes.

Constraints:
- Compute exact `mu_4w` and `sigma_4w` in Python and attach expected `z_score` and `expect_alert: true|false` on every Day-29 test row.
- Include realistic weekend volume dips (do NOT generate flat constant baselines where `sigma=0`).
- Include 1 `bie_change` trigger verifying `requires_gold_regeneration: true` and `resets_historical_comparisons: true`.
- Explicitly set `sealed_sets_allowed_in_nightly: false` in `nightly_config.yaml`.
```

---

## 4. Concrete Insertion Payload / Script Example

**Change-control routing config (`eval/ci/change_control.yaml`):**

```yaml
schedules:
  nightly:
    cron: "0 2 * * *"
    dataset: eval/fixtures/nightly_200x8/
    sealed_sets_allowed_in_nightly: false
    suites: [sys_quick_200x8, SY-601..616_sample50, SY-901_canary30]
    timeout_min: 45
  weekly:
    cron: "0 1 * * 0"
    dataset: eval/datasets/sys_synth/
    suites: [sys_synth_full, SY-1107_soak4h, C.16_fairness]
    timeout_min: 360

drift_rules:
  baseline_window_days: 28
  z_threshold: 3.0
  min_sigma_floor: 1.0e-4
  unresolved_rollback_hours: 24
  indicators:
    - {name: intent_distribution_shift, mode: high}
    - {name: abstention_rate,           mode: both}
    - {name: mask_intervention_rate,    mode: high}
    - {name: audit_rejection_rate,      mode: high}
    - {name: repair_rate,               mode: high}
    - {name: p95_latency_per_op,        mode: high}
    - {name: cache_hit_rate,            mode: low}
    - {name: narrator_rejection_rate,   mode: high}

triggers:
  - name: bie_change
    paths: ["app/bie/**"]
    run: [bie_differential, regenerate_gold, part_a_bie_label_suites]
    reset_comparisons: true
  - name: planner_change
    paths: ["app/orchestrator/planner/**", "plans/**/*.yaml"]
    run: [BE-2xx, SY-4xx, golden_48_plans, sys_quick_200x8]
```

**Drift Day-29 test row (`eval/fixtures/cont_eval/drift_timeseries_28d.jsonl`):**

```json
{"day": 29, "indicator": "mask_intervention_rate", "value": 0.0182, "mu_4w": 0.0080, "sigma_4w": 0.0028, "z_score": 3.64, "expect_alert": true, "is_negative_control": false}
```

**Mock PR diff fixture (`eval/fixtures/cont_eval/trigger_diffs_12.json`):**

```json
{
  "diff_id": "PR-TRIG-011",
  "description": "Cross-layer PR touching both BIE peeling and planner YAML",
  "changed_files": ["app/bie/peeling.py", "plans/t03_clinician.yaml"],
  "expected_triggers": ["bie_change", "planner_change"],
  "expected_suites_union": [
    "bie_differential", "regenerate_gold", "part_a_bie_label_suites",
    "BE-2xx", "SY-4xx", "golden_48_plans", "sys_quick_200x8"
  ],
  "requires_gold_regeneration": true,
  "resets_historical_comparisons": true
}
```

**Weekly report diff summary schema (`reports/weekly_diff_schema.json`):**

```json
{
  "week_tag": "2026-W50",
  "compared_to_tag": "2026-W49",
  "sys_synth_score_delta_pts": -0.2,
  "soak_max_drift_pct": 1.8,
  "fairness_max_gap_pts": 3.1,
  "active_drift_alerts": [],
  "new_critical_failures": 0,
  "action_required": false
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Test trigger-to-suite router** against all 12 mock PR diffs:
   ```bash
   python -m eval.ci.select_suites --config eval/ci/change_control.yaml \
     --test-diffs eval/fixtures/cont_eval/trigger_diffs_12.json --strict
   ```
2. **Test 8-indicator drift detector** (must catch 8/8 anomalies, 0/8 benign false alarms):
   ```bash
   python -m eval.monitor.drift_check --config eval/ci/change_control.yaml \
     --history eval/fixtures/cont_eval/drift_timeseries_28d.jsonl \
     --out reports/C18_drift_selftest.json
   ```
3. **Run nightly quick suite manually** (dry-run before enabling cron):
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 \
     --dataset eval/fixtures/nightly_200x8/ \
     --suites sys_quick,SY-601..616_sample50,SY-901_canary30 \
     --out reports/nightly_dryrun.json
   ```
4. **Verify Staged Rollout & 24-Hour Rollback Procedure (`C.18`):**

   | Stage | Data Permitted | Exit / Rollback Criterion |
   | :--- | :--- | :--- |
   | 1. Frozen candidate | Full C.17 campaign | `eval.gates` exits `0` + 3 sign-offs (Model, Backend, Indep. Reviewer) |
   | 2. Git tag & bundle | Immutable release archive (`C.19.1`) | SHA-256 verified on clean machine |
   | 3. Internal demo | Synthetic data only | 48 h clean drift dashboard |
   | 4. Limited pilot | Synthetic & consented de-identified only | Ongoing 4-wk drift monitoring + weekly full run |
   | **ROLLBACK** | Any stage | **Immediate:** any **S0** or **S1** incident · **24 h SLA:** any `> 3σ` drift alert **unresolved in 24 h** → revert tag, restore prior model/adapter/snapshot, file post-mortem |

5. **Run simulated rollback drill** (confirm reverting `R7.1 → R7.0` restores golden output hash & clears alert cleanly in `< 5 min` without DB corruption or orphaned runs).

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema (drift detector & trigger-matrix checks):

```json
{
  "check_id": "C.18_DRIFT",
  "title": "8-indicator drift detector (3-sigma over 4-week baseline)",
  "part": "system",
  "config": "SC-3+monitoring-v1",
  "n_units": 16,
  "unit": "injected_day29_event",
  "n_items": 240,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "anomaly_recall_and_specificity",
  "estimate": 1.0,
  "ci95": [0.806, 1.0],
  "ci_method": "wilson_95",
  "gate": {"type": "exact_equals", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "true_positive_alerts": {"n": 8, "estimate": 1.0, "ci95": [0.676, 1.0], "gated": false},
    "false_positive_controls": {"n": 8, "estimate": 0.0, "ci95": [0.0, 0.324], "gated": false},
    "rollback_drill_duration_s": 142
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "none",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "ci-runner-cpu",
    "libs": {"pyyaml": "6.0.2"}
  },
  "started_at": "2026-12-10T03:00:00Z",
  "duration_s": 18,
  "raw_output": "reports/raw/C18_drift_selftest.parquet"
}
```

**Pass / Fail & Stop-Ship Rules:**
- **STOP-SHIP / Immediate Rollback (S0/S1):** Any S0/S1 observed in staging/pilot; any `bie_change` merged without regenerating gold & resetting comparisons; any sealed dataset pulled into the nightly cron job.
- **24-Hour Rollback Trigger:** Any of the 8 drift indicators remaining `> 3σ` beyond its 4-week baseline for **24 hours** without a documented root cause & verified mitigation automatically triggers release rollback.
- **CI enforcement:** A `mask_intervention_rate` increase after any model update **blocks promotion** of that checkpoint (`SY-302`).
