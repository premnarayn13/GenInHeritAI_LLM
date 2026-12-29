# 15 — Model Lab: Cards, Progressive Ladder & Scaling Curves

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** `/research/models` (Ladder & Cards) · `/research/models/:rungId` (Model Card Detail)  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Grounded Model Reality

The **Model Lab (Overview & Scaling)** surface gives researchers transparent, verifiable visibility into GenInherit's progressively grown BioDSL foundation model ladder — separating **verified empirical measurements** (`●` solid blue) from **planned target rungs** (`⬚` dashed ghost).

### Locked Real Model Numbers (Source: `Implementation/PERFORMANCE_REPORT.md`, 2026-12-29)
- **Progressive Ladder:** `30M -> 55M -> 84M -> 115M -> 152M (active production) -> 248M (target)`
- **Active Production Rung (`r04_150m` / `geninherit_150m_infer.pt`):**
  - Architecture: `24` layers, `d_model=768`, `8` query / `2` KV heads (`GQA`), `head_dim=96`, `d_ff=2048`, `qk_norm=True`
  - Unique params: **`151,996,416`** (`270` tensors, `0` NaN, `0` Inf) · `fp16` disk size: **`310,370,503` bytes (`296.0 MB`)**
  - BioDSL vocabulary: **`4,096` tokens** (random baseline loss `~8.32`, PPL `4,096`; `0` unexpected `[UNK]`)
  - Training budget: **`5,723` steps · `750,125,056` tokens (`750.1M`)** on T4 GPU
  - Final training loss: **`0.3792`** (PPL `1.46`)
  - Held-out `val_iid.pt` full quality gate (`fp32`, 10,000 active tokens): **`0.3485` / PPL `1.42`**
  - Held-out `val_iid.pt` quick eval (`fp16`, 100 samples, 400 active tokens): **`0.3708` / PPL `1.45`**
  - Held-out `val_comp.pt` quick eval (`fp16`, 100 samples, 400 active tokens): **`0.3049` / PPL `1.36`**
  - Serving contract: Forbidden-token masking `[IND:I-1]` **`1.0000 -> 0.0000`**, CPU load **`5.59 s`**, adapter cache `False -> True`
  - Local CPU latency (`benchmark_model.py`, Windows CPU): Short `8 tok` p50 **`472.5 ms`** · Medium `32 tok` p50 **`464.4 ms`** (~`464ms`) · Long `128 tok` p50 **`1,947.9 ms`**
  - Live 3-tier E2E HTTP integration: `GET /health` `269.88 ms` (`healthy=True, rung="152M"`) · Direct `/generate` **`363.29 ms` HTTP (`310.8 ms` model)** · Full consultation run **`2,466.72 ms` (`2.47s`)**
- **Next Target Rung (`r07_248m`):** Displayed strictly with Ghost `⬚` styling and explicit `"PLANNED — NOT TRAINED"` tag.

*(Note: Intermediate historical rungs `30M`, `55M`, `84M`, `115M` show exact logged checkpoint metrics where present and `◌ Pending backfill` where full `fp32` gate artifacts are not attached — NEVER fabricating fake losses!)*

---

## 2. Desktop Wireframe (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Model Lab  /  Ladder & Scaling     [Sub-nav: ● Ladder | Calibration]   |
| Active Prod: ● r04_150m (151,996,416 params)  |  Live Tier-2: http://127.0.0.1:9001 ● healthy      |
+----------------------------------------------------------------------------------------------------+
| PROGRESSIVE MODEL LADDER  (click any rung to inspect Model Card & Eval Gates)                      |
| +------------+  +------------+  +------------+  +------------+  +================+  +------------+ |
| | ● 30M      |->| ● 55M      |->| ● 84M      |->| ● 115M     |->| ★ ● 152M PROD  |->| ⬚ 248M TGT | |
| | r00_30m    |  | r01_55m    |  | r02_84m    |  | r03_115m   |  | r04_150m       |  | r07_248m   | |
| | archived   |  | archived   |  | archived   |  | archived   |  | 750.1M tok     |  | planned    | |
| |            |  |            |  |            |  |            |  | IID: 0.3485    |  | class-bal  | |
| |            |  |            |  |            |  |            |  | COMP:0.3049    |  | multi-strm | |
| +------------+  +------------+  +------------+  +------------+  +================+  +------------+ |
+---------------------------------------------------------+------------------------------------------+
| SCALING CURVE (Log Tokens / Params vs Held-Out Loss)    | ACTIVE MODEL CARD · r04_150m             |
|  Loss                                                   | ---------------------------------------- |
|  8.3 + . random baseline (PPL 4,096)                    | Checkpoint: geninherit_150m_infer.pt     |
|  1.5 |                                                  | Params:     151,996,416 (270 tensors)    |
|  0.6 |   ● 30M                                          | Disk fp16:  296.0 MB (310,370,503 B)     |
|  0.5 |         ● 55M                                    | Arch:       24L · d=768 · GQA 8Q/2KV     |
|  0.4 |               ● 84M   ● 115M                     |             d_ff=2048 · qk_norm=True     |
|  0.35|                                 ★ 0.3485 IID     | Vocab:      4,096 BioDSL (0 [UNK])       |
|  0.30|                                 ◆ 0.3049 COMP    | NaN / Inf:  0 / 0                        |
|  0.25|                                        ⬚ 248M?   | ---------------------------------------- |
|      +------------------------------------------------> | EVAL GATES (2026-12-29)                  |
|       30M   55M   84M   115M  152M (750.1M tok)  248M   | Final Train (5,723 stp): 0.3792 (1.46)   |
|  Toggle: [x] val_iid  [x] val_comp  [ ] Train  [ ] LogY | val_iid quick (fp16):    0.3708 (1.45)   |
|  Epistemic note: Only measured gates carry solid ●;     | val_comp quick (fp16):   0.3049 (1.36)   |
|  248M projection band is dashed ⬚ (extrapolation).      | val_iid FULL (fp32):     0.3485 (1.42) ● |
+---------------------------------------------------------+------------------------------------------+
| MOI SANITY PROBES (Live CPU forward pass · r04_150m)    | LATENCY & SERVING CONTRACT               |
| Mode   Top Hypothesis            Conf    ms    Top Gene | Short 8t  p50:  472.5 ms (min 261.5)     |
| AD     [H:DENOVO:COMPATIBLE]     0.3400  301   PKD1 .53 | Med  32t  p50:  464.4 ms (mean 688.1)    |
| AR     [H:AR:COMPATIBLE]         0.4972  392   PKD1 .33 | Long 128t p50: 1947.9 ms (p95 6726.7)    |
| XLR    [H:AR:COMPATIBLE] ◐       0.5045  420   HTT  .34 | Load CPU (fp16->fp32):     5.59 s        |
| XLD    [H:AR:COMPATIBLE] ◐       0.4034  280   HTT  .50 | Direct /generate HTTP:   363.3 ms (311m) |
| MT     [H:AR:COMPATIBLE] ◐       0.4860  371   HTT  .33 | Full E2E consult run:   2466.7 ms (2.47s)|
| DENOVO [H:DENOVO:COMPATIBLE]     1.0000  359   PKD1 .34 | Mask [IND:I-1]:       1.0000 -> 0.0000 ● |
+---------------------------------------------------------+------------------------------------------+
| Open Limitation Callouts (from PERFORMANCE_REPORT §5):                                             |
| ◐ Multi-stream channels (slot/gen/field/num) currently zeroed/NaN in serve_model.py.               |
| ◐ Rare-MOI bias: XLR/XLD/MT probes emit [H:AR:COMPATIBLE] — rebalance shards before r07_248m.      |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Exact CSS & Tailwind v4 Specs

```css
.ladder-track {
  display: grid;
  grid-template-columns: repeat(6, minmax(150px, 1fr));
  gap: 12px;
  align-items: stretch;
  overflow-x: auto;
  padding-bottom: 4px;
}

.rung-card {
  border: 1px solid var(--line);
  border-radius: 8px;
  padding: 12px;
  background: var(--surface);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.rung-card[data-status="production"] {
  border: 2px solid var(--portal-accent);
  background: linear-gradient(180deg, #EEF0FC 0%, #FFFFFF 42%);
  box-shadow: 0 2px 10px rgba(45, 58, 140, 0.12);
}
.rung-card[data-status="planned_target"] {
  border: 1.5px dashed #94A3B8;
  background: #F8FAFC;
  opacity: 0.78;
}

.probe-mismatch-row {
  background: #FFFBEB;
  border-left: 3px solid #D97706;
}
```

### Visual Honesty Rules on Scaling Curves
- **Never connect** `● 152M` to `⬚ 248M` with a solid line. Extrapolated segment MUST use dashed `#94A3B8` stroke with a subtle shaded fan band labeled `"projected band (untrained)"`.
- Y-axis clearly marks the gap/break if showing the random baseline (`Loss ~8.32`, `PPL 4,096`) alongside the trained regime (`0.25–0.65`) — **never distort linear perception silently**.

---

## 4. Component Hierarchy & TypeScript Contracts

```ts
export type RungLifecycle = 'archived' | 'production' | 'candidate' | 'planned_target';

export interface EvalGateMetric {
  gate_name: 'train_final' | 'val_iid_quick_fp16' | 'val_comp_quick_fp16' | 'val_iid_full_fp32';
  precision: 'fp16' | 'fp32';
  active_tokens: number;
  samples: number | null;
  loss: number;
  perplexity: number;
  measured: boolean; // false renders ◌ Pending backfill
}

export interface LatencyBucket {
  label: 'short_8t' | 'medium_32t' | 'long_128t';
  runs: number;
  min_ms: number;
  p50_ms: number;
  mean_ms: number;
  p95_ms: number;
  max_ms: number;
}

export interface MoiSanityProbe {
  expected_mode: 'AD' | 'AR' | 'XLR' | 'XLD' | 'MT' | 'DENOVO';
  prompt_tokens: number;
  top_hypothesis_token: string;
  neural_confidence: number;
  latency_ms: number;
  top3_tokens: Array<{ token: string; prob: number }>;
  matches_expected: boolean; // false renders amber ◐ probe discrepancy
}

export interface ModelRungCard {
  rung_id: string; // e.g., "r04_150m"
  label: string;   // "152M"
  lifecycle: RungLifecycle;
  checkpoint_path: string | null;
  unique_params: number | null;
  tensor_count: number | null;
  disk_bytes_fp16: number | null;
  tokens_trained: number | null;
  final_step: number | null;
  arch: {
    layers: number;
    d_model: number;
    q_heads: number;
    kv_heads: number;
    head_dim: number;
    d_ff: number;
    qk_norm: boolean;
    vocab_size: number;
  } | null;
  integrity: {
    nan_count: number;
    inf_count: number;
    unk_count: number;
    forbidden_mask_verified: boolean;
    mask_drop_from: number;
    mask_drop_to: number;
  } | null;
  eval_gates: EvalGateMetric[];
  cpu_latency: LatencyBucket[];
  live_e2e: {
    model_health_ms: number;
    direct_generate_http_ms: number;
    direct_generate_model_ms: number;
    full_consultation_e2e_ms: number;
    cpu_load_s: number;
  } | null;
  sanity_probes: MoiSanityProbe[];
  known_limitations: string[];
}
```

---

## 5. Core User Interaction Flows

### Flow A — Inspecting a Rung & Comparing Against `r04_150m`
1. Clicking any rung card updates URL (`/research/models/r04_150m`), swaps the right Model Card panel, and highlights its points on the Scaling Curve.
2. Holding `Shift` + clicking a second rung opens a compact delta strip (`Params Δ`, `Loss Δ`, `Tokens Δ`, `PPL Δ`).
3. Selecting `⬚ 248M target` displays its **Readiness Checklist** instead of eval gates: `Multi-stream slot/gen/field channels populated`, `Rare-MOI (XLR/XLD/MT) shard rebalancing complete`, `GPU fp16 serving benchmark`.

### Flow B — Drilling from MOI Sanity Probe Discrepancy to Calibration
1. Notice `XLR`, `XLD`, and `MT` rows show amber `◐` because `r04_150m` currently predicts `[H:AR:COMPATIBLE]`.
2. Clicking an amber probe row displays the exact prompt BioDSL token strip, top-3 predicted tokens (`HTT`, `PKD1`, `LMNA`/`CHEK2`), and button **[Open Rare-MOI Error Slice ->]** linking straight to File 16 (`16_model_lab_calibration_risk_coverage_and_errors.md`).

### Flow C — Live Tier-2 Health & Latency Ping
1. Health badge pings `GET /health` on `serve_model.py` (proxied via backend to respect CORS/NO_PROXY).
2. Clicking **[Run Live Benchmark Probe]** executes a read-only `AD`/`DENOVO` probe against the live server and overlays the fresh latency point beside the recorded `benchmark_model.py` baseline (`464.4 ms` p50).

---

## 6. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Historical Rung Missing Full Gate** | Card shows `● Archived` with `◌ Gate log pending` rather than blank dashes or synthetic values. |
| **Tier-2 Server Offline (`MODEL_MODE=mock`)** | Header badge switches from green `● healthy` to `◐ mock / offline` amber pill; live ping disabled, recorded 2026-12-29 benchmark report remains fully browsable. |
| **Loading / Live Probe Running** | Thinking pill: `Auditing assumptions` → `Verifying hashes`; numeric cells reserve fixed `tabular-nums` widths (`0` CLS). |
| **Error (artifact corrupt / NaN)** | If `nan_count > 0` or `inf_count > 0`, card banner renders `#DC2626` critical alert and blocks production promotion flag. |
| **Reduced Motion** | Ladder transitions and active production glow pulse disabled; static 2px `#2D3A8C` frame remains. |

---

## 7. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `←` / `→` | Step across ladder rungs (`30M` through `248M`) |
| `l` | Toggle log/linear Y-axis on scaling curve |
| `g` | Switch tab to `Calibration & Errors` (File 16) |
| `p` | Focus MOI sanity probes table |
| `b` | Trigger read-only live health check |

- Every amber probe row includes text label `"Mismatch vs expected"` (screen-reader + non-color encoded) alongside `◐`.
- Exact numeric strings (`151,996,416`, `0.3485`, `1.42`, `2,466.72 ms`) use `tabular-nums` so columns align cleanly at 14px and 12px.

---

## 8. Backend API & Serving Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Tier-2 model health | `GET http://127.0.0.1:9001/health` (proxied) | Existing (`serve_model.py`) | Returns `healthy=True, rung="152M"` (`269.88 ms` measured) |
| Tier-2 generate probe | `POST /generate` | Existing (`serve_model.py`) | Direct neural inference (`310.8 ms` model) |
| Tier-2 adapter cache | `POST /adapters/load` | Existing (`serve_model.py`) | Verified `cached: False -> True` |
| Backend readiness | `GET /v1/health/ready` | Existing (Phase-3) | Verifies DB + model client status |
| Model ladder catalog | `GET /v1/research/models/ladder` | Proposed | Aggregates archived + `r04_150m` + `r07_248m` target |
| Model card detail | `GET /v1/research/models/{rung_id}` | Proposed | Serves signed metrics from `PERFORMANCE_REPORT.md` schema |
| Live probe trigger | `POST /v1/research/models/{rung_id}/probe` | Proposed | Runs read-only sanity probe & returns latency delta |

---

## 9. Anti-Patterns & Guardrails

1. **NEVER** invent or interpolate missing loss numbers for `30M`, `55M`, `84M`, or `115M` — show `◌` if unlogged.
2. **NEVER** display `248M` target rung with solid production styling or without explicit `"PLANNED — NOT TRAINED"` tag.
3. **NEVER** hide the `XLR`/`XLD`/`MT` sanity-probe discrepancy or the zeroed multi-stream side-channel caveat from `r04_150m`'s card.
4. **NEVER** conflate CPU latency (`~464 ms` p50) with GPU latency (`~15–40 ms` target); always display hardware tag (`Windows CPU · torch 2.9.1+cpu`).

---

## 10. QA Acceptance Checklist

- [ ] `r04_150m` displays exact `151,996,416` unique params, `750.1M` tokens, `0.3792` train loss, `0.3485 / PPL 1.42` `val_iid` full-gate, `0.3049 / PPL 1.36` `val_comp` quick-eval, `~464ms` CPU p50, and `2.47s` live E2E.
- [ ] Forbidden-token masking `[IND:I-1]: 1.0000 -> 0.0000` is verified visible in the serving contract section.
- [ ] `r07_248m` renders unmistakably as Ghost `⬚` dashed target with Readiness Checklist.
- [ ] Amber `◐` limitation callouts link directly into File 16 error analysis.
- [ ] Scaling curve plot includes accessible data table fallback and clear axis-break annotation for the `~8.32` random baseline.

---

## 11. Complete Grounded Model Architecture & Benchmark Appendix (`r04_150m`)

All metrics below derive verbatim from `Implementation/PERFORMANCE_REPORT.md` (verified `2026-12-29` on Windows CPU `torch 2.9.1+cpu` + T4 GPU training log):

### 11A. Progressive Ladder Specification Table

| Rung ID | Label | Status Glyph | Params | Key Scope / Verified Notes |
| :--- | :--- | :-: | :-: | :--- |
| `r00_30m` | `30M` | `● Archived` | `~30M` | Initial progressive stage; full `fp32` gate backfill `◌` if unattached |
| `r01_55m` | `55M` | `● Archived` | `~55M` | Grown stage 2; full `fp32` gate backfill `◌` if unattached |
| `r02_84m` | `84M` | `● Archived` | `~84M` | Grown stage 3; full `fp32` gate backfill `◌` if unattached |
| `r03_115m` | `115M` | `● Archived` | `~115M` | Grown stage 4; full `fp32` gate backfill `◌` if unattached |
| **`r04_150m`** | **`152M`** | **`★ ● PROD`** | **`151,996,416`** | **`24L, d=768, GQA 8Q/2KV, head_dim=96, d_ff=2048, qk_norm=True, 270 tensors, 296.0 MB fp16, 750.1M tokens`** |
| `r07_248m` | `248M` | `⬚ TARGET` | `~248M` (est.) | Planned: multi-stream structural channels + rare-MOI shard balancing |

### 11B. Complete `r04_150m` Loss & Perplexity Table

| Evaluation Gate | Precision | Scope | Loss | PPL (`e^Loss`) | Epistemic Badge |
| :--- | :-: | :--- | :-: | :-: | :-: |
| Random BioDSL baseline | — | `4,096` vocab | `~8.32` | `4,096` | Reference line |
| Final Training Step | `fp16` | Step `5,723` (`750,125,056` tok) | `0.3792` | `1.46` | `● Measured` |
| Quick Eval `val_iid.pt` | `fp16` | `100` samples (`400` active tok) | `0.3708` | `1.45` | `● Measured` |
| Quick Eval `val_comp.pt` | `fp16` | `100` samples (`400` active tok) | **`0.3049`** | **`1.36`** | `● Measured` |
| Full Quality Gate `val_iid.pt` | `fp32` | `10,000` active tok | **`0.3485`** | **`1.42`** | `● Full Gate` |

### 11C. Complete Local CPU Latency & Live 3-Tier E2E Matrix

| Benchmark Bucket | Runs | Min | p50 (Median) | Mean | p95 | Max |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Short (`8` tok) | 10 | `261.5 ms` | **`472.5 ms`** | `669.6 ms` | `1,668.6 ms` | `1,668.6 ms` |
| Medium (`32` tok) | 10 | `411.0 ms` | **`464.4 ms`** | `688.06 ms` | `1,393.6 ms` | `1,393.6 ms` |
| Long (`128` tok) | 6 | `1,740.8 ms` | **`1,947.9 ms`** | `3,624.08 ms` | `6,726.7 ms` | `6,726.7 ms` |

| Live HTTP Hop (Tier 1→2→3) | Measured Result | Latency / Size |
| :--- | :--- | :-: |
| `GET /v1/health/live` | `200 OK` | — |
| `GET :9001/health` | `200 OK` (`healthy=True, rung="152M"`) | `269.88 ms` |
| `POST /adapters/load` (×2) | `cached: False -> True` | verified |
| `POST :9001/generate` | `200 OK` (`[H:AD:CONFIRMED]`, `0.4776`) | `363.29 ms` HTTP (`310.8 ms` model) |
| Full run (`POST /v1/conversations/{id}/runs`) | `202 Accepted` → `run.completed` | **`2,466.72 ms` (`2.47s`)** |
| SSE stream (`GET /v1/runs/{id}/events`) | `plan.created`, `run.completed` | `23,219` bytes |
| Decrypted answer | `2` claims, `3` visuals, disclaimer | `200 OK` |
| Exports (`json` / `csv` / `fhir`) | `200 OK` | `16,941` / `1,670` / `5,674` bytes |

---

## 12. Sample Verified `/generate` Output Callout Card

Rendered cleanly inside the `r04_150m` Model Card as a collapsible **Sample Inference Receipt** (synthetic `AD` `PKD1` prompt, zero patient data):

```text
+----------------------------------------------------------------------+
| SAMPLE DIRECT /generate RECEIPT · AD PKD1 Prompt (2026-12-29)        |
| -------------------------------------------------------------------- |
| "GenInherit-152M inference completed in 310.8ms (top hypothesis: AD, |
|  margin: 0.62; neural top-3 tokens: PKD1 (0.49), LMNA (0.18),        |
|  BRCA2 (0.15))."                                                     |
| -------------------------------------------------------------------- |
| Interpretation: All 3 top predicted gene tokens are Autosomal        |
| Dominant disease genes, matching the AD pedigree prompt.             |
+----------------------------------------------------------------------+
```

---

## 13. `r07_248m` Target Readiness Checklist Panel (When Ghost Rung Selected)

```text
+----------------------------------------------------------------------+
| r07_248m (248M TARGET) · PRE-TRAINING READINESS GATE                 |
| Status: ⬚ PLANNED — NOT TRAINED                                      |
| -------------------------------------------------------------------- |
| [○] Populate real structural streams (slot/gen/field/num) in         |
|     serve_model.py (currently zeroed / NaN)                          |
| [○] Rebalance Phase-1 shards with more XLR / XLD / MT families       |
| [○] Run full fp32 calibration & ECE/Brier baseline on r04_150m       |
| [○] Benchmark CUDA fp16 / torch.compile / ONNX (target ~15-40 ms)    |
| [●] Verify 4,096-token BioDSL round-trip (0 unexpected [UNK])        |
| [●] Enforce forbidden-token masking ([IND:I-1]: 1.0000 -> 0.0000)    |
+----------------------------------------------------------------------+
```

---

## 14. Tablet & Mobile Responsive Behavior (`< 1024px`)

- **Ladder Track:** Converts from 6-column horizontal grid to snap-scrolling carousel (`scroll-snap-type: x mandatory`) auto-centered on `★ ● 152M PROD`.
- **Scaling Curve:** Maintains full aspect ratio with touch pinch-to-zoom disabled in favor of clean `[Zoom: Trained Regime 0.25–0.65]` vs `[Show Random Baseline 8.32]` toggle button.
- **Sanity Probes Table:** Collapses `Top-3 Tokens` into an expandable sub-row so `Mode`, `Top Hypothesis`, `Conf`, and `Flag` never clip horizontally at `360px`.

---

## 15. Micro-Interactions, Telemetry & Copy Rules

- **Hardware Disclosure Chip:** Every latency metric always renders with its exact measurement context badge: `CPU · torch 2.9.1+cpu` (note inline explaining `p95` reflects concurrent backend pytest CPU contention).
- **Delta Comparison Strip (`Shift + Click` two rungs):** Computes `ΔParams`, `ΔTokens`, `Δval_iid_loss`, and `ΔPPL` strictly when both rungs have `measured === true`; otherwise displays `◌ Pending` for missing deltas.
- **Telemetry Events Emitted:** `model_lab.rung_selected`, `model_lab.probe_drilldown`, `model_lab.live_health_ping` (never includes model API keys or raw prompts).

---

## 16. Automated QA & Regression Matrix

1. **Exact Number Integrity Test:** Snapshot test asserts `151,996,416`, `750.1M`, `0.3792`, `0.3485`, `1.42`, `0.3049`, `1.36`, `464.4 ms`, `2,466.72 ms` match `PERFORMANCE_REPORT.md`.
2. **No-Hallucination Test:** Assert `r00_30m`–`r03_115m` display `◌ Gate log pending` when `eval_gates` lacks `measured: true` — zero fake curves.
3. **Ghost Target Distinction:** Assert `r07_248m` uses dashed border, `opacity < 0.85`, explicit `"PLANNED — NOT TRAINED"` text node, and zero solid connectors from `152M`.
4. **Tier-2 Offline Resilience:** Mock `GET /health` returning `503`; assert UI flips cleanly to `◐ mock / offline` amber badge while keeping all recorded metrics readable.
5. **Cross-Spec Navigation:** Clicking amber `XLR` probe row routes directly to `/research/models/r04_150m/calibration?tab=confusion&highlight=XLR:AR` (File 16).

---

## 17. Model Lab Card Component Props & Scaling Plot Spec

```ts
export interface LadderTrackProps {
  rungs: ModelRungCard[];
  selectedRungId: string;
  compareRungId: string | null;
  onSelect: (rungId: string, shiftHeld: boolean) => void;
}

export interface ScalingCurveProps {
  rungs: ModelRungCard[];
  seriesVisible: {
    val_iid: boolean;
    val_comp: boolean;
    train_final: boolean;
    random_baseline: boolean;
  };
  xAxis: 'params' | 'tokens';
  yScale: 'linear' | 'log';
  selectedRungId: string;
}

export interface SanityProbeTableProps {
  rungId: string;
  probes: MoiSanityProbe[];
  onDrillToCalibration: (expectedMode: MoiSanityProbe['expected_mode']) => void;
}
```

### Exact `PERFORMANCE_REPORT.md` Verification Summary Embedded in Card Footer
Rendered inside the collapsible **Verification Provenance Drawer** of `r04_150m`:

| Check Suite | Exact Command / Artifact | Verified Result | Status |
| :--- | :--- | :--- | :-: |
| Phase-3 Backend tests | `pytest tests -q` | **`759 passed, 0 failed`** (`2m 54s`) | `● PASS` |
| Lint & formatting | `ruff check app tests tools scripts` | `All checks passed!` | `● PASS` |
| Registry completeness | `python tools/check_registry.py` | `105 functions, DAG acyclic` | `● PASS` |
| OpenAPI parity | `python tools/check_openapi.py` | `55,667 bytes matched` | `● PASS` |
| Layer boundaries | `pytest tests/test_clients.py tests/architecture/test_layers.py` | **`8 passed`** (`36.16s`) | `● PASS` |
| BioDSL Vocab round-trip | `benchmark_model.py` | `4,096` tokens, `0` unexpected `[UNK]` | `● PASS` |
| Forbidden-token masking | `benchmark_model.py` | `[IND:I-1]` `1.0000 -> 0.0000` | `● PASS` |
| Bearer Auth contract | `benchmark_model.py` | missing/wrong → `401`, valid → `200` | `● PASS` |
| `/repair` override | `benchmark_model.py` | deterministic `verdict`/`margin` applied | `● PASS` |
| Bugs caught & fixed | Integration log (`§4`) | `Deduction.posteriors` list, `api_key` forwarding, `NO_PROXY` | `● CLOSED` |

### Exact Scaling Plot Visual Specifications
- **Canvas Dimensions:** Aspect ratio `16:7` (`min-height: 300px`), right padding `64px` for direct end-of-line labels (`0.3485 IID`, `0.3049 COMP`).
- **Marker Grammar:**
  - `val_iid` full quality gate (`fp32`): solid `#2D3A8C` star/circle (`r=6px`)
  - `val_comp` quick eval (`fp16`): solid `#0D9488` diamond (`r=5.5px`)
  - `train_final`: hollow `#4A5A70` ring (`r=4.5px`)
  - `r07_248m` target: dashed `⬚` square (`#94A3B8`, `opacity: 0.75`) — **never** solid!
- **Axis Break Glyph:** Crisp double-slash (`//`) on Y-axis between `0.65` and `8.0` when `[x] Random Baseline` is toggled on, preserving linear resolution across the meaningful `0.25–0.65` training regime.
- **No-Smoothing Rule:** Connects consecutive *measured* rungs with crisp straight segments; never applies cubic spline overshoot that could imply phantom loss dips between checkpoints.

### Complete Cross-Linkage With Research Portal
- **`->` Calibration & Errors (File 16):** Single top-bar tab switch preserving `:rungId`.
- **`->` Pattern Observatory (File 11):** Footer note reminds researchers model probes test inheritance logits, *not* cohort association FDR.
- **`->` Reports & Bundles (File 17):** `[Pin Scaling Curve to Report]` exports vector SVG with exact `2026-12-29` benchmark stamp, hardware tag (`Windows CPU · torch 2.9.1+cpu`), and `r07_248m` ghost disclaimer caption.
- **`->` Research Copilot (File 18):** Quick prompt `"Summarize r04_150m limitations for r07_248m prep"` cites `PERFORMANCE_REPORT.md §5` items verbatim.

### Accessibility Notes for Ladder & Probes
- Each rung card acts as a radio-like button inside `role="radiogroup"` labeled `"Model ladder rungs"` with `aria-checked="true"` on the active rung.
- Top-3 predicted BioDSL tokens render crisp `<progress>` bars paired with literal float text (`PKD1: 0.49`) — never bar-length-only.
- Screen readers announce exact probe mismatches: `"XLR probe predicted AR compatible, confidence 0.5045 — mismatch versus expected XLR."`
