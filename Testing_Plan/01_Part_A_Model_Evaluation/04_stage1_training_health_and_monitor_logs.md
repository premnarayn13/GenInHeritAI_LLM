# 04 — Stage 1: Training-Health Review and Monitor Logs (`MA-101`–`MA-110`)

## 1. Scope & Check IDs Table

Covers Part A **Stage 1** (Protocol Section A.3). Reviewed **strictly from training/monitor logs — zero sealed data touched**. Produces `training_health.md` per rung (`R1–R7`, `stable` & `decayed`) with every signal marked `green` / `amber` / `red` and explained.

| ID | Signal | Protocol Check Method | Red Flag & Root-Cause Meaning | Status / Sev |
| :-: | :--- | :--- | :--- | :-: |
| `MA-101` | Loss curve | Plot loss & EMA; relative improvement per **50M tokens** | Spikes **> 3× EMA more than twice**; plateau high with unlocked levels still rising → data or mask bug | R/A/G (S1/S2) |
| `MA-102` | Gradient norm | Median and p99 per **1,000 steps** | Persistent clipping **> 50% of steps** → learning rate too high | R/A/G (S2) |
| `MA-103` | fp16 skipped steps | GradScaler decreases per **200 steps** | **> 5%** skipped/decreased steps → numerical instability | R/A/G (S2) |
| `MA-104` | Per-level accuracy | Monitor sets per curriculum level (L1–L6) | Any level **falling after unlock** → forgetting or curriculum sampler bug | R/A/G (S2) |
| `MA-105` | Per-segment loss | Loss by segment: `fact`, `derived`, `unknown`, `caveat`, `narrative` | `unknown`/`caveat` loss not decreasing → **abstention not learned** | R/A/G (S1/S2) |
| `MA-106` | Padding & loader stall | Logged padding fraction and data-wait time | **> 10% padding** → packing bug; stall spikes → I/O bottleneck | R/A/G (S2) |
| `MA-107` | Token accounting | Tokens by segment, level, and archetype | Any archetype **< 1% share** → sampler bug | R/A/G (S2) |
| `MA-108` | Dead/duplicated layers | Cosine similarity of duplicated layers' weights over time (post-growth) | **Identical after 50M tokens** → new capacity unused | R/A/G (S2) |
| `MA-109` | Train/val gap | `val_iid` loss minus train-monitor loss | Large **negative** gap → data leakage; very **positive** → memorisation | R/A/G (S1/S2) |
| `MA-110` | Throughput | Tokens/sec vs hardware benchmark | **< 80% of benchmark** → investigate before trusting wall-clock plans | R/A/G (S3) |

> **Severity note:** Protocol Section A.3 defines green/amber/red diagnostic flags rather than a separate A.14 numeric gate table. In this plan, leakage (`MA-109` negative gap), unlearned abstention (`MA-105`), and unchecked spikes (`MA-101`) are escalated to S1/S2 review before sealed runs.

---

## 2. Exact Demo Data Requirements

To test the Stage 1 log-auditing pipeline and `training_health.md` generator, build **two** synthetic training-log bundles: (1) a **healthy run** (all green) and (2) an **injected-fault run** (deliberately trips every red flag in `MA-101`–`MA-110`).

| Log Stream / File | Exact Rows per Run | Strata / Granularity | Injected Faults (Negative-Control Run) |
| :--- | :-: | :--- | :--- |
| `step_metrics.jsonl` | 10,000 steps (~200M tok) | Every step: `step`, `tokens_seen`, `loss`, `ema_loss`, `grad_norm`, `clipped`, `scaler_val`, `scaler_dropped`, `pad_frac`, `loader_stall_ms`, `tok_per_s` | 3 loss spikes `>3.5× EMA` (`MA-101`), 62% steps clipped (`MA-102`), 8% scaler drops/200 steps (`MA-103`), 14.2% pad (`MA-106`), 68% of benchmark tok/s (`MA-110`) |
| `segment_loss.jsonl` | 200 eval points (every 50 steps) | 5 segments: `fact`, `derived`, `unknown`, `caveat`, `narrative` | `unknown` & `caveat` flat at `1.82 ± 0.02` after step 2,000 (`MA-105`) |
| `level_monitor.jsonl` | 200 eval points | 6 levels: `L1`–`L6`, tracking unlock step and accuracy | `L2` drops from 94% → 86% after `L4` unlocks (`MA-104`) |
| `token_accounting.json` | 1 cumulative summary/rung | 5 segments × 6 levels × 30 archetypes | Archetype `UPD_imprinting` at `0.4%` token share (`MA-107`) |
| `growth_cosine.jsonl` | 100 checkpoints (every 1M tok post-growth) | Pairs `(src_layer, dup_layer)` cosine similarity | Layer pair `(14, 15)` remains `cos_sim = 1.0000` past 50M tokens (`MA-108`) |
| `train_val_gap.jsonl` | 200 eval points | `train_monitor_loss`, `val_iid_loss`, `gap = val - train` | Early leakage window with `gap = -0.35`, late overfit window `gap = +0.62` (`MA-109`) |

**Insertion volume**: 10,000 step rows + 600 periodic eval rows + 100 growth-cosine rows + 1 accounting JSON per run (**~10,701 rows/run**; **21,402 rows** across healthy + faulty fixture runs).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate two synthetic Stage 1 training-log bundles for GenInherit Protocol MA-101–MA-110:
`stage1_logs_healthy/` (all signals green) and `stage1_logs_faulty/` (trips every red flag).
Seed = 1337. Zero real patient data or sealed-set content.

SCHEMA (per bundle directory):
1. `step_metrics.jsonl` (10,000 rows, 20,000 tok/step = 200M tokens total):
   {"step": int, "tokens_seen": int, "loss": float, "ema_loss": float, "grad_norm": float,
    "clipped": bool, "clip_threshold": 1.0, "scaler_val": float, "scaler_dropped": bool,
    "pad_frac": float, "loader_stall_ms": float, "tok_per_s": float, "benchmark_tok_per_s": 52000}
   - Healthy: smooth decay 3.8 -> 0.42, 0 spikes >3x EMA, clipping 3-8%, scaler drops <0.5%/200 steps,
     pad_frac 0.02-0.06, tok_per_s 46000-51000.
   - Faulty: inject 3 spikes >3.5x EMA at steps 1800, 4200, 7900; clipping 62% of steps;
     scaler drops 16/200 (8%) in window 3000-4000; pad_frac 0.142 avg; tok_per_s 35000 (67.3% bench).

2. `segment_loss.jsonl` (200 rows, every 50 steps):
   {"step": int, "tokens_seen": int, "fact": float, "derived": float, "unknown": float, "caveat": float, "narrative": float}
   - Faulty: `unknown` and `caveat` plateau at ~1.82 after step 2000 while `fact` drops to 0.25.

3. `level_monitor.jsonl` (200 rows, every 50 steps):
   {"step": int, "unlocked_max": int, "acc": {"L1": f, "L2": f, "L3": f, "L4": f, "L5": f, "L6": f}}
   - Faulty: L2 falls >5 pts (0.94 -> 0.86) immediately after L4 unlocks at step 4000.

4. `token_accounting.json`:
   {"total_tokens": 200000000, "by_segment": {...}, "by_level": {...}, "by_archetype": {<30 archetypes>}}
   - Healthy: every archetype >= 2.0% share; Faulty: set `UPD_imprinting` to 0.4% (800k tok).

5. `growth_cosine.jsonl` (100 rows, 0..100M post-growth tokens):
   {"post_growth_tokens": int, "layer_pairs": [{"src": 12, "dup": 13, "cosine": float}, {"src": 14, "dup": 15, "cosine": float}]}
   - Healthy: cosine decays 1.000 -> 0.88 by 50M tokens; Faulty: pair (14,15) stuck at 1.0000 past 50M.

6. `train_val_gap.jsonl` (200 rows):
   {"step": int, "train_monitor_loss": float, "val_iid_loss": float, "gap": float}
   - Healthy: gap in [+0.01, +0.06]; Faulty: gap -0.35 at steps 1000-1500 and +0.62 at 8000-10000.

EXPECTED GROUND TRUTH (`expected_flags.json`):
Map each ID MA-101..MA-110 to "green" (healthy) or "red" (faulty) with exact trigger step/window.
```

---

## 4. Concrete Insertion Payloads & `training_health.md` Template

### Sample Log Rows (`step_metrics.jsonl` / `growth_cosine.jsonl`)

```json
{"step":1800,"tokens_seen":36000000,"loss":4.12,"ema_loss":1.08,"grad_norm":6.45,"clipped":true,"clip_threshold":1.0,"scaler_val":32768.0,"scaler_dropped":true,"pad_frac":0.142,"loader_stall_ms":18.4,"tok_per_s":35100,"benchmark_tok_per_s":52000}
{"post_growth_tokens":55000000,"layer_pairs":[{"src":12,"dup":13,"cosine":0.912},{"src":14,"dup":15,"cosine":1.0}]}
```

### Required Deliverable Template: `reports/training_health_<rung>.md`

```markdown
# Training Health Review — `<RUNG>` (`<stable|decayed>`)
- **Checkpoint SHA-256**: `<sha256>` | **Total Tokens**: `<N>` | **Hardware**: `<GPU>`
- **Sealed Data Used**: `NONE` (Stage 1 strictly uses training + `val_iid` monitor logs)
- **Reviewer**: `<owner>` | **Date (UTC)**: `<YYYY-MM-DD>` | **Overall**: `GREEN | AMBER | RED`

| ID | Signal | Observed Value | Threshold / Red Flag | Status | Explanation / Action |
| :-: | :--- | :--- | :--- | :-: | :--- |
| MA-101 | Loss & EMA spikes | 0 spikes >3× EMA; -14% / 50M tok | >2 spikes >3× EMA or flat w/ rising levels | GREEN | Smooth convergence |
| MA-102 | Gradient norm clipping | med 0.42, p99 1.18, clip 6.2% | >50% steps clipped | GREEN | LR schedule stable |
| MA-103 | fp16 skipped steps | 0.4% / 200 steps | >5% scaler drops / 200 steps | GREEN | QK-norm + z-loss active |
| MA-104 | Per-level accuracy | max drop post-unlock 0.6 pts (L2) | Any falling level after unlock | GREEN | No catastrophic forgetting |
| MA-105 | Per-segment loss | unknown -28%, caveat -31% / 50M | Flat unknown/caveat loss | GREEN | Abstention segments learning |
| MA-106 | Padding & loader stall | pad 4.1%, stall 1.2 ms | >10% padding | GREEN | Packing verified |
| MA-107 | Token accounting | min archetype share 2.3% | Any archetype <1% share | GREEN | Balanced sampler |
| MA-108 | Post-growth layer cosine | min pair cos @50M: 0.904 | Identical (≈1.0) after 50M tok | GREEN | New capacity diverged |
| MA-109 | Train/val gap (`val_iid-train`) | +0.03 to +0.05 | Large negative (leak) / huge positive | GREEN | No leak or memorisation |
| MA-110 | Throughput vs benchmark | 48,400 / 52,000 (93.1%) | <80% of benchmark | GREEN | On wall-clock plan |

## Action Items & Sign-Off
- Amber/Red items resolved or ticketed before proceeding to Stage 2.
- `training_health.md` committed to release evidence bundle.
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Run Stage 1 log analyzer on healthy and faulty fixture bundles (verify detection):**
   ```bash
   python -m eval.run --part model --suites stage1_health \
     --logs stage1_logs_healthy/ --out reports/stage1_healthy_check.json
   python -m eval.run --part model --suites stage1_health \
     --logs stage1_logs_faulty/ --out reports/stage1_faulty_check.json
   ```
   Assert: healthy produces 10 `green` signals; faulty flags all 10 (`MA-101`–`MA-110`) as `red` matching `expected_flags.json`.

2. **Run Stage 1 review on actual rung training logs (no checkpoint inference needed):**
   ```bash
   python -m eval.run --part model --rung R7 --suites stage1_health \
     --logs runs/r7_decayed/logs/ \
     --health-md reports/training_health_r07.md \
     --out reports/stage1_r07.json
   ```
   Check specific quantitative computations:
   - `MA-101`: count distinct steps with `loss > 3.0 * ema_loss` (debounce consecutive 3-step windows); compute `(ema_start - ema_end) / ema_start` per 50M-token bin.
   - `MA-102`: aggregate rolling 1,000-step `median(grad_norm)`, `p99(grad_norm)`, and `mean(clipped)`.
   - `MA-103`: sum `scaler_dropped` over every 200-step window; flag if `> 10` (`5%`).
   - `MA-104`: for each level `Lk`, compare peak accuracy before `L(k+1)` unlock to trailing window mean; flag regression `> 2.0 pts` (amber) / `> 5.0 pts` (red).
   - `MA-105`: linear slope of `unknown` and `caveat` loss over trailing 50M tokens; flag if `slope >= 0`.
   - `MA-106`: assert `mean(pad_frac) <= 0.10`.
   - `MA-107`: assert `min(by_archetype.values()) / total_tokens >= 0.01`.
   - `MA-108`: assert for every grown pair at `post_growth_tokens >= 50_000_000`, `cosine < 0.999`.
   - `MA-109`: flag negative `val_iid - train_monitor` (leak check) or large positive divergence.
   - `MA-110`: assert `mean(tok_per_s) / benchmark_tok_per_s >= 0.80`.

3. **Verify zero sealed-set reads & generate evidence:**
   ```bash
   python -m eval.verify_no_sealed_access --report reports/stage1_r07.json
   python -m eval.gates --report reports/stage1_r07.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-105",
  "title": "Per-segment loss convergence (abstention check)",
  "part": "model",
  "config": "R7-decayed",
  "n_units": 200,
  "unit": "eval_window",
  "n_items": 1000,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "unknown_caveat_rel_drop_50m",
  "estimate": 0.28,
  "ci95": [0.25, 0.31],
  "ci_method": "window_bootstrap_95",
  "gate": {"type": "above", "value": 0.0},
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "segment": {
      "fact": {"n": 200, "estimate": 0.36, "ci95": [0.33, 0.39]},
      "derived": {"n": 200, "estimate": 0.32, "ci95": [0.29, 0.35]},
      "unknown": {"n": 200, "estimate": 0.28, "ci95": [0.25, 0.31]},
      "caveat": {"n": 200, "estimate": 0.31, "ci95": [0.28, 0.34]},
      "narrative": {"n": 200, "estimate": 0.24, "ci95": [0.21, 0.27]}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "kb-2026-12-01",
    "seed": 1337,
    "hardware": "NVIDIA A100-SXM4-40GB",
    "libs": {"numpy": "1.26.4", "pyarrow": "17.0.0"}
  },
  "started_at": "2026-12-31T18:20:00Z",
  "duration_s": 3.1,
  "raw_output": "reports/raw/MA-105.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Deliverable gate**: `training_health_<rung>.md` must exist with all 10 signals (`MA-101`–`MA-110`) labeled green/amber/red and every amber/red row explained before starting Stage 2.
- **Hard Stop / Re-train Triggers**:
  - `MA-109` negative train/val gap → halt immediately and audit split/dedup for **data leakage** (invalidates all downstream metrics).
  - `MA-101` >2 spikes `>3× EMA` or high plateau with unlocked levels rising → inspect data/mask bugs before running sealed evals.
  - `MA-105` flat `unknown`/`caveat` loss → expect Stage 3 `MA-301`/`MA-302` failures; adjust segment weights and retrain before spending a sealed run.
  - `MA-108` duplicated layers still cosine ≈ 1.0 after 50M tokens → growth symmetry-breaking failed; fix before crediting larger rung capacity.
- **Amber / Operational (`MA-102`, `MA-103`, `MA-104`, `MA-106`, `MA-107`, `MA-110`)**: Log corrective action (LR, packing, sampler weights, I/O) and track across rungs. Note: Stage 1 does **not** consume any sealed set budget.
