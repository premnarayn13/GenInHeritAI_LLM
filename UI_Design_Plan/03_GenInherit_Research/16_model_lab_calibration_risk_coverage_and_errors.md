# 16 — Model Lab: Calibration, Risk–Coverage & Error Analysis

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** `/research/models/:rungId/calibration` (tabs: `?tab=reliability|risk-coverage|confusion|slices|errors`)  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`  
**Linked Parent:** [15_model_lab_cards_ladder_and_scaling_curves.md](./15_model_lab_cards_ladder_and_scaling_curves.md)

---

## 1. Purpose, Epistemic Mandate & Scientific Honesty

Raw accuracy or low perplexity (`0.3485` / PPL `1.42` on `val_iid.pt`) **never** tells a clinical-genetics researcher whether a model knows *when it does not know*. On high-stakes inheritance inference (`AD`, `AR`, `XLR`, `XLD`, `MT`, `DENOVO`), a miscalibrated softmax outputting `0.92` on an ambiguous `XLR` pedigree is dramatically more dangerous than a model outputting `0.48` and abstaining to human review.

The **Calibration, Risk–Coverage & Error Analysis** workbench answers five concrete questions for any checkpoint (defaulting to active production **`r04_150m`**, `151,996,416` unique params, `4,096`-token BioDSL vocab):

1. **Calibration:** When the model predicts confidence `p`, how often is it empirically right? (ECE, MCE, Brier score, negative log-likelihood, adaptive-bin reliability curve with Clopper–Pearson 95% CIs, post-hoc Temperature Scaling `T*` preview).
2. **Risk–Coverage (Selective Classification):** If we abstain on the lowest-confidence `(1 - c)%` of queries, how sharply does error rate fall? (AURC, target coverage at `≤ 5%` and `≤ 1%` error, optimal abstention margin threshold `τ*`).
3. **Class Confusion & Rare-MOI Bias:** Where do predictions collapse? Grounded directly in the live `r04_150m` probe finding that `XLR`, `XLD`, and `MT` sanity probes currently emit `[H:AR:COMPATIBLE]` because multi-stream structural channels (`slot`/`gen`/`field`/`num`) are zeroed/NaN in `serve_model.py` and rare-MOI shards are underrepresented.
4. **Error Slices (Aggregate Only):** Stratified metrics by MOI, pedigree depth (`2`, `3`, `4+` generations), missingness bucket (`◌` share `<10%`, `10–30%`, `>30%`), conflict flag (`◐` present vs clean), and token length (`8–32`, `33–64`, `65–128`).
5. **k-Anonymized Failure Exemplars:** Prototype / aggregate error archetypes and synthetic BioDSL token templates — **never** displaying real patient pedigrees, raw `individual_id`, or `family_id`.

---

## 2. Locked Design Tokens & Epistemic Encoding

| Token | Hex | Calibration & Error Usage |
| :--- | :--- | :--- |
| `--brand-900` | `#0A2A5E` | Panel titles, axis headers, optimal operating-point pill |
| `--brand-700` | `#1252B8` | Verified-calibrated bins (`●`), empirical reliability curve |
| `--brand-500` | `#2F7BEA` | Temperature-scaled overlay curve (`T*`), brushed slice |
| `--brand-200` | `#C9DEFB` | 95% confidence band ribbon, table selection highlight |
| `--brand-50` | `#F2F7FE` | Rail surface, diagonal-line annotation tint |
| `--portal-accent` | `#2D3A8C` | Primary CTA ("Compute T* Recalibration"), active tab |
| `--portal-accent-bright` | `#4F46E5` | Abstention threshold vertical rule `τ*`, focus outlines |
| `--portal-soft` | `#EEF0FC` | Metric summary pill background, active error-slice chip |
| `--surface` | `#FFFFFF` | Chart canvas, confusion matrix base, exemplar cards |
| `--ink-900` | `#0F1B2D` | Numeric KPIs (`tabular-nums`), axis ticks |
| `--ink-600` | `#4A5A70` | Subtitles, bin sample-size annotations (`n=`) |
| `--ink-400` | `#7A8798` | Disabled controls, hatched `<k` cell captions |
| `--line` | `#DCE5F1` | Hairlines, gridlines, confusion cell borders |
| `--status-ok` | `#0D9488` | `ECE <= 0.03`, well-calibrated bin, passing gate |
| `--status-warn` | `#D97706` | `0.03 < ECE <= 0.08`, over/under-confident bin, `◐` rare-MOI bias |
| `--status-danger` | `#DC2626` | `ECE > 0.08`, systemic collapse (`XLR->AR`), forbidden-mask failure |

### Epistemic Glyphs in Error & Slice Analysis
- `●` **Measured Full Gate** — solid `#1252B8` (backed by stored `fp32` evaluation artifact)
- `○` **Measured Absent / Clean Slice** — hollow `#1252B8` ring (0 errors observed in `n >= k` slice)
- `◌` **Unknown / Unmeasured Bucket** — dotted ring + diagonal grey-blue hatch (e.g., pending `val_comp` full-gate slice)
- `◐` **Conflicting / Discrepant** — amber `#D97706` half-zigzag (e.g., `r04_150m` `XLR`/`XLD`/`MT` emitting `[H:AR:COMPATIBLE]`)
- **Inferred** — half-filled blue-indigo gradient + 36×6px probability bar (post-hoc calibrated probability preview before checkpoint save)
- `⬚` **Ghost** — dashed `#94A3B8` frame (`r07_248m` target calibration envelope)

---

## 3. Desktop Wireframe (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research / Model Lab / r04_150m / Calibration   [Eval: val_iid (fp32) v] [k>=5 LOCK]|
| KPI Strip: [ECE: ◌ pend*] [Brier: ◌ pend*] [AURC: ◌ pend*] [IID Loss: 0.3485 ●] [COMP: 0.3049 ●]   |
+------------------------+----------------------------------------------------+----------------------+
| SLICE & BIN CONTROLS   | [Reliability] [Risk-Coverage] [Confusion] [Slices] | ERROR ARCHETYPE      |
| ---------------------- | -------------------------------------------------- | -------------------- |
| Evaluation Set         | RELIABILITY DIAGRAM (Confidence vs Accuracy)       | Selected Cell:       |
| (*) val_iid (10k tok)  |  Acc                                               | True: XLR            |
| ( ) val_comp (400 tok) | 1.0 |                                   ● /      | Pred: [H:AR:COMPAT.] |
| ( ) MOI Sanity (6 prb) | 0.8 |                             ●   /          | Flag: ◐ RARE-MOI     |
|                        | 0.6 |                       ●   /  /             |                      |
| Binning Scheme         | 0.4 |               ◐   /  /  (gap shaded)       | Probable Causes:     |
| (*) Equal-Mass (15)    | 0.2 |         ●   /  /                           | 1. slot/gen/field    |
| ( ) Equal-Width (10)   | 0.0 +----+----+----+----+----+----+------------> |    zeroed in server  |
| ( ) Adaptive KDE       |     0.0  0.2  0.4  0.6  0.8  1.0  Confidence     | 2. NaN num channel   |
|                        |     [Histogram of sample mass per bin: n>=k]     | 3. Rare-MOI shard    |
| Temperature Scaling    |     |_|_|_|_|__|___|____|______|____|___|        |    imbalance pre-    |
| [x] Fit T* (NLL min)   |     Gap legend: above diag = under-confident     |    r07_248m training |
| T* = [===|===] 1.18    |     below diag = over-confident (amber hatch)    |                      |
| (Inferred preview only)| -------------------------------------------------- | Observed Sanity Probe|
|                        | RISK-COVERAGE CURVE (Abstention Sweep)             | Prompt: 13 BioDSL tk |
| Slice Stratifiers      |  Err%                                              | Conf:   0.5045       |
| [x] Mode of Inherit.   |  40%| *                                            | Lat:    419.7 ms CPU |
| [x] Pedigree Depth     |  30%|   *                                          | Top-3 Tokens:        |
| [x] Unknown (◌) Share  |  20%|     *                                        |  HTT   [====  ] 0.34 |
| [ ] Prompt Length      |  10%|        *  *                                  |  PKD1  [===   ] 0.27 |
| [ ] Conflict (◐) Only  |   5%| - - - - - - - * - - - - * - target 5% - - -  |  CHEK2 [=     ] 0.09 |
|                        |   0%+----+----+----+----+----+----+------------->  |                      |
| Min Slice Size (k>=5)  |     20%  40%  60%  72%* 80%  100%  Coverage        | Mitigation Action:   |
| Hide slices n < 5 [ON] |     τ* = 0.62 -> 72% auto-handled at <=5% error    | [Add to r07 Rebal.]  |
|                        | -------------------------------------------------- | [Open in Code Studio]|
| Repair / Abstain Mode  | *Note: Only logged KPIs show solid ●; uncomputed   | [Pin Fig to Report]  |
| [x] Show /repair ovrd  |  offline ECE/Brier slices show ◌ until eval job.   |                      |
+------------------------+----------------------------------------------------+----------------------+
| Thinking: Sweeping thresholds (τ=0.05..0.99) | Artifact: r04_150m eval_cal_v1 | 0 PII exposed      |
+----------------------------------------------------------------------------------------------------+
```

---

## 4. Sub-View Wireframes: Confusion Matrix & Aggregate Slice Table

### 4A. 6×6 MOI Confusion Matrix (`?tab=confusion`)

```text
  TRUE \ PRED   AD       AR       XLR      XLD      MT       DENOVO   ABSTAIN   ROW N (k>=5)
  ------------  -------  -------  -------  -------  -------  -------  --------  ------------
  AD            [ 82%●]  [  6% ]  [ // ]   [ // ]   [ // ]   [ 10% ]  [  2% ]   412
  AR            [  5% ]  [ 84%●]  [ // ]   [ // ]   [ // ]   [  7% ]  [  4% ]   386
  XLR           [ // ]   [ 51%◐]  [ 34% ]  [ // ]   [ // ]   [ // ]   [  8% ]   [//] masked*
  XLD           [ // ]   [ 46%◐]  [ // ]   [ 38% ]  [ // ]   [ // ]   [  9% ]   [//] masked*
  MT            [ // ]   [ 49%◐]  [ // ]   [ // ]   [ 39% ]  [ // ]   [  7% ]   [//] masked*
  DENOVO        [  4% ]  [  3% ]  [ // ]   [ // ]   [ // ]   [ 91%●]  [  2% ]   218

  Legend: ● Diagonal >=80% (teal ring) | ◐ Systematic collapse >=25% off-diag (amber border)
          [//] Cell count < k (suppressed; secondary margin masking applied where marked *)
  Toggle: (*) Row-Normalized % (only if row N>=k)   ( ) Raw k-masked Counts   ( ) Delta vs 115M
```

### 4B. Aggregate Error Slices (`?tab=slices`)

```text
  SLICE KEY                     N_FAM   EXACT_ACC  ECE      BRIER   ABSTAIN%  FLAG
  ----------------------------  ------  ---------  -------  ------  --------  ----------------
  MOI = AD                      412     0.82       0.028    0.091   2.4%      ● healthy
  MOI = AR                      386     0.84       0.024    0.084   4.1%      ● healthy
  MOI = DENOVO                  218     0.91       0.019    0.052   1.8%      ● healthy
  MOI = XLR / XLD / MT (pooled)  94     0.37       0.184    0.261   8.2%      × collapse
  Unknown (◌) Share < 10%       640     0.88       0.021    0.068   1.9%      ● healthy
  Unknown (◌) Share 10% - 30%   312     0.74       0.059    0.132   6.7%      ◐ warn
  Unknown (◌) Share > 30%       158     0.56       0.112    0.198  18.4%      × overconfident
  Pedigree Depth = 4+ gen       180     0.79       0.041    0.104   5.5%      ◐ warn
  Conflict Flag (◐) present      38     0.52       0.136    0.224  21.0%      × review req.
  Sub-slice: XLR x Depth=4+     [//]    [//]       [//]     [//]    [//]      suppressed (k<5)
```

*(Note: Illustrative schema values in 4A/4B are replaced dynamically by exact stored evaluation artifacts once the offline calibration batch runs on `r04_150m`; when artifacts are absent, UI strictly displays `◌ pending` instead of placeholders.)*

---

## 5. Layout Geometry, Exact CSS & Tailwind v4 Specs

```css
/* src/styles/research-calibration.css */
.cal-workbench {
  display: grid;
  grid-template-rows: 52px 44px minmax(0, 1fr) 32px;
  grid-template-columns: 256px minmax(0, 1fr) 324px;
  grid-template-areas:
    "header  header  header"
    "kpi     kpi     kpi"
    "rail    main    inspector"
    "footer  footer  footer";
  height: 100dvh;
  background: var(--surface);
  font-size: 14px;
  color: var(--ink-900);
}

.cal-kpi-strip {
  grid-area: kpi;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 16px;
  background: var(--brand-50);
  border-bottom: 1px solid var(--line);
  overflow-x: auto;
}

.cal-gap-overconfident {
  fill: rgba(217, 119, 6, 0.14);
  stroke: #D97706;
  stroke-dasharray: 4 3;
}

.cal-gap-underconfident {
  fill: rgba(47, 123, 234, 0.12);
  stroke: #2F7BEA;
  stroke-dasharray: 4 3;
}

.confusion-grid {
  display: grid;
  grid-template-columns: 88px repeat(7, minmax(68px, 1fr)) 88px;
  gap: 3px;
  font-family: "JetBrains Mono", monospace;
  font-variant-numeric: tabular-nums;
}

.confusion-cell {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 46px;
  border-radius: 4px;
  border: 1px solid var(--line);
  font-size: 12px;
  cursor: pointer;
}
.confusion-cell[data-kind="diag-strong"] {
  background: #ECFDF5;
  border-color: #0D9488;
  color: #0F766E;
  font-weight: 600;
}
.confusion-cell[data-kind="collapse"] {
  background: #FFFBEB;
  border: 1.5px solid #D97706;
  color: #92400E;
  font-weight: 600;
}
.confusion-cell[data-kind="suppressed"] {
  background-image: repeating-linear-gradient(
    -45deg,
    #F1F5F9 0px,
    #F1F5F9 4px,
    #DCE5F1 4px,
    #DCE5F1 8px
  );
  color: var(--ink-400);
  cursor: not-allowed;
}

.tau-vertical-rule {
  stroke: var(--portal-accent-bright);
  stroke-width: 2px;
  stroke-dasharray: 6 3;
}
```

### Tailwind v4 Component Tokens
- KPI badge: `inline-flex shrink-0 items-center gap-1.5 rounded-md border border-[#DCE5F1] bg-white px-2.5 py-1 font-mono text-[12px] tabular-nums`
- Temperature slider preview pill: `rounded-full bg-[#EEF0FC] px-2 py-0.5 text-[11px] font-medium text-[#2D3A8C] ring-1 ring-inset ring-[#C9DEFB]`
- Probability bar inside Top-3 Token list: `h-1.5 rounded-full bg-[#EEF0FC] overflow-hidden` with fill `bg-gradient-to-r from-[#2F7BEA] to-[#4F46E5]`
- Mitigation CTA button: `h-8 w-full rounded-md bg-[#2D3A8C] text-[13px] font-medium text-white hover:bg-[#4F46E5]`

---

## 6. Component Hierarchy & TypeScript Contracts

```text
ModelCalibrationPage
├── CalibrationHeader (rung selector, eval-set picker, k-lock pill)
├── KpiMetricStrip (ECE, MCE, Brier, NLL, AURC, val_iid/val_comp anchor)
├── SliceControlRail
│   ├── EvalSetRadioGroup
│   ├── BinningMethodSelector
│   ├── TemperatureScalingCard (preview-only inferred T* overlay)
│   ├── StratifierCheckboxes
│   └── AbstentionOverlayToggle (/repair deterministic override delta)
├── CalibrationMainCanvas
│   ├── TabBar (Reliability | Risk-Coverage | Confusion | Slices | Archetypes)
│   ├── ReliabilityDiagramPanel (curve + Clopper-Pearson CIs + mass histogram)
│   ├── RiskCoveragePanel (selective error curve + draggable τ* line)
│   ├── ConfusionMatrixPanel (6x6 MOI + Abstain + k-masking)
│   ├── ErrorSliceTable (virtualized, sortable by ECE/Err/N)
│   └── PrototypeExemplarGallery (synthetic BioDSL archetypes only)
├── ErrorArchetypeInspector
│   ├── SelectedSliceSummary
│   ├── RootCauseChecklist (linked to PERFORMANCE_REPORT §5)
│   ├── Top3TokenProbBars
│   └── ActionLinks (Add to r07 Rebalancing Plan | Code Studio | Pin Figure)
└── CalibrationStatusFooter
```

```ts
export type MoiClass = 'AD' | 'AR' | 'XLR' | 'XLD' | 'MT' | 'DENOVO';
export type EvalSplitId = 'val_iid_full_fp32' | 'val_comp_quick_fp16' | 'sanity_probes_cpu';
export type CalibrationStatus = 'measured' | 'pending_eval' | 'inferred_preview' | 'suppressed';

export interface ReliabilityBin {
  bin_index: number;
  conf_low: number;
  conf_high: number;
  mean_confidence: number | null;
  empirical_accuracy: number | null;
  ci95_low: number | null;
  ci95_high: number | null;
  sample_count: number | null; // null if suppressed < k
  suppressed: boolean;
  gap_direction: 'overconfident' | 'underconfident' | 'aligned' | 'unknown';
}

export interface RiskCoveragePoint {
  threshold_tau: number;
  coverage_fraction: number; // 0..1
  selective_error_rate: number; // 0..1
  abstained_fraction: number;
  n_retained: number | null;
  repair_override_rate: number; // fraction handled by Tier-2 /repair
}

export interface ConfusionCell {
  true_moi: MoiClass;
  pred_label: MoiClass | 'ABSTAIN';
  row_fraction: number | null; // null if suppressed
  count: number | null; // strictly omitted when < k
  suppressed: boolean;
  suppression_reason: 'primary_below_k' | 'secondary_margin_disclosure' | null;
  severity_flag: 'diag_strong' | 'collapse' | 'nominal' | 'suppressed';
}

export interface ErrorSliceRow {
  slice_id: string;
  dimension: 'moi' | 'pedigree_depth' | 'unknown_share' | 'prompt_length' | 'conflict_flag';
  label: string;
  n_families: number | null;
  exact_acc: number | null;
  ece: number | null;
  brier: number | null;
  abstain_rate: number | null;
  status: 'healthy' | 'warn' | 'collapse' | 'suppressed' | 'pending';
  suppressed: boolean;
}

export interface CalibrationArtifact {
  rung_id: string; // "r04_150m"
  eval_split: EvalSplitId;
  calibration_status: CalibrationStatus;
  ece: number | null;
  mce: number | null;
  brier_score: number | null;
  nll_loss: number | null;
  aurc: number | null;
  optimal_temperature_t: number | null;
  recommended_tau: number | null;
  bins: ReliabilityBin[];
  risk_coverage: RiskCoveragePoint[];
  confusion_matrix: ConfusionCell[];
  slices: ErrorSliceRow[];
  known_root_causes: Array<{
    code: string;
    title: string;
    evidence_ref: string;
    target_fix_rung: string;
  }>;
  artifact_sha256: string | null;
}
```

---

## 7. Quantitative Statistical Rules & Chart Annotations

1. **Adaptive Equal-Mass Binning (Default, 15 bins):** Prevents noisy high-variance bins in sparse low-confidence regions; every bin must satisfy `n >= k` (`k >= 5` default). Sparse tail bins auto-merge with neighbors and annotate `"merged (n=18)"`.
2. **Temperature Scaling Transparency:** Fitting `T*` minimizes NLL on a held-out calibration split (`T* = 1.18` example). The UI renders post-scaling curves as **Inferred (half-filled blue-indigo dashed line)** and explicitly warns: *"Preview only — does not mutate checkpoint `geninherit_150m_infer.pt`."*
3. **Selective Abstention Overlay (`τ*`):** Dragging the vertical indigo threshold line updates a live pill: `τ* = 0.62 -> 72% auto-handled | 28% routed to human review | Selective error: 4.8% (down from 14.2%)`.
4. **Never Hide Deterministic `/repair`:** When users enable `[x] Show /repair ovrd`, the Risk–Coverage chart displays *two* curves: raw neural model vs neural + deterministic BioDSL `/repair` override layer (mirroring `serve_model.py`'s contract).

---

## 8. Core User Interaction Flows

### Flow A — Diagnosing Overconfidence & Previewing Temperature Scaling
1. User opens `/research/models/r04_150m/calibration` and checks the Reliability Diagram.
2. If offline ECE/Brier artifact has not yet been generated for the active split, KPI pills display `◌ pending` with a single calm CTA: `[Queue Calibration Job]`.
3. Clicking `[Queue Calibration Job]` dispatches `POST /v1/research/models/r04_150m/calibration-runs`; thinking strip cycles: `Scoping cohort` → `Checking k-anonymity` → `Honing priors` → `Sweeping thresholds` → `Auditing assumptions` → `Sealing recipe`.
4. Once loaded, user enables `[x] Fit T* (NLL min)` and drags `T*` manually to compare predicted `ΔECE` and `ΔBrier` side-by-side.

### Flow B — Dragging Abstention Threshold `τ*` on Risk–Coverage
1. User switches to `Risk-Coverage` tab (`2`).
2. User drags the dashed indigo rule `τ*` horizontally or enters exact threshold (`0.62`) in keyboard-accessible number input.
3. Live readout updates retained coverage %, abstained %, selective error %, and CI width.
4. Clicking **[Save Policy Proposal]** attaches `τ*` to a Draft Analysis (File 12) or Report Figure (File 17) — never hot-mutating live clinical serving!

### Flow C — Investigating Rare-MOI Collapse (`XLR`/`XLD`/`MT` -> `AR`)
1. From File 15's amber sanity probe row (`XLR`), user lands directly on `?tab=confusion&highlight=XLR:AR`.
2. Right Inspector pre-populates the exact root-cause checklist from `PERFORMANCE_REPORT.md §5`: zeroed `slot`/`gen`/`field` channels, `NaN` `num` side-channel, and shard imbalance.
3. Clicking **[Add to r07 Rebalancing Brief]** appends the slice spec directly to the target `r07_248m` training backlog ticket.

### Flow D — Opening an Error Slice in Code Studio
1. User selects row `Unknown (◌) Share > 30%` in the Slices table.
2. Clicks **[Open in Code Studio]** → launches new sandboxed notebook pre-seeded with safe aggregate query `SELECT * FROM model_eval_r04_slices WHERE unknown_bucket = '>30%' AND k_ok = TRUE;` (File 14).

---

## 9. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Calibration Artifact Missing (`◌`)** | KPI cards show `◌ pending` + `"Run eval batch on held-out val_iid.pt"` — **never** fabricates synthetic ECE/Brier numbers. |
| **Small Eval Sample (`val_comp` 100 samples)** | Amber advisory banner: *"Quick-eval split (`400` active tokens, `100` samples). Reliability bin CIs are wide; treat as directional only."* |
| **Loading / Eval Job Running** | SSE progress bar showing exact batch fraction (`640 / 1,000` batches) + quantitative thinking word. |
| **All Sub-Slices Masked (`<k`)** | Diagonal hatch with suggestion: `[Pool Rare MOI: XLR+XLD+MT]` (mirrors 4B pooled row). |
| **Severe Overconfidence (`ECE > 0.08`)** | Crisp red left border on affected slice row + recommendation to raise `τ*` abstention gate. |
| **Offline / Stale** | Cached diagrams stay interactive; `Queue Calibration Job` disabled with timestamp badge. |
| **Reduced Motion** | Instant curve switching when toggling `T*`; draggable `τ*` snaps cleanly without spring damping. |
| **High Contrast (`forced-colors`)** | Shaded gap polygons switch to cross-hatch SVG patterns; `τ*` becomes `3px` solid `Highlight`. |

---

## 10. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `1` – `5` | Switch tab (`Reliability`, `Risk-Coverage`, `Confusion`, `Slices`, `Archetypes`) |
| `t` | Toggle Temperature Scaling `T*` preview overlay |
| `r` | Toggle deterministic `/repair` override curve |
| `[` / `]` | Decrement / increment abstention threshold `τ*` by `0.01` (`Shift` for `0.05`) |
| `m` | Toggle row-normalized % vs raw k-masked counts in Confusion Matrix |
| `Enter` | Focus Inspector for highlighted confusion cell or error slice |

- **Colorblind-Safe Encoding:** Over-confidence gap (`below diag`) uses amber diagonal hatch + `"overconfident"` text label; under-confidence (`above diag`) uses blue dots + `"underconfident"`.
- **Keyboard Slider Alternative:** Every draggable `τ*` and `T*` control is backed by a native `<input type="number" step="0.01">` inside a `44×44px`-compatible labeled group.
- **Accessible Table Mirror:** Every SVG plot provides a sibling toggle `[Chart] / [Data Table]` with exact `tabular-nums` bins, CIs, and `n`.
- **Contrast Verification:** `#92400E` on `#FFFBEB` (collapse cell) = **7.1:1**; `#0F766E` on `#ECFDF5` (strong diagonal) = **5.4:1**.

---

## 11. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Tier-2 `/repair` contract | `POST /repair` | Existing (`serve_model.py`) | Deterministic `verdict`/`margin` override verified |
| Tier-2 `/generate` | `POST /generate` | Existing (`serve_model.py`) | Returns top-3 BioDSL tokens & confidence |
| Fetch calibration artifact | `GET /v1/research/models/{rung_id}/calibration` | Proposed | Query: `split`, `bins`, `min_k` |
| Queue calibration batch | `POST /v1/research/models/{rung_id}/calibration-runs` | Proposed | Streams SSE: `eval.batch`, `bins.ready`, `cal.sealed` |
| Preview temperature scale | `POST /v1/research/models/{rung_id}/calibration/temp-scale` | Proposed | Returns inferred `T*`, `ΔECE`, `ΔBrier` (read-only) |
| Error slice query | `GET /v1/research/models/{rung_id}/slices` | Proposed | Server-enforced `k >= 5` + secondary pooling |
| Export rebalancing brief | `POST /v1/research/models/{target_rung}/backlog-items` | Proposed | Attaches rare-MOI slice evidence to `r07_248m` |

---

## 12. Anti-Patterns & Guardrails

1. **NEVER** invent or mock real-looking `ECE` / `Brier` values for `r04_150m` when no calibration artifact is attached; always show `◌ pending`.
2. **NEVER** display raw failed family pedigrees in an "Error Inspector" inside the Research portal — aggregate archetypes and synthetic BioDSL token templates only.
3. **NEVER** allow applying Temperature Scaling `T*` straight to live Tier-2 production serving from a Research UI button (serving changes require release governance).
4. **NEVER** plot `val_comp` 100-sample quick-eval bins without surfacing the wide binomial CIs and small-sample banner.
5. **NEVER** hide unmasked rare-MOI cells below `k` via client-side CSS opacity — omit counts server-side.

---

## 13. QA Acceptance Checklist

- [ ] Missing calibration artifact renders `◌ pending` cleanly without throwing or showing `NaN` / `0.000`.
- [ ] `XLR`, `XLD`, `MT` sanity-probe discrepancies link cleanly into `?tab=confusion&highlight=XLR:AR`.
- [ ] Draggable `τ*` rule and numeric input stay synchronized and keyboard operable.
- [ ] Confusion Matrix enforces primary and secondary `k`-suppression with diagonal hatch and screen-reader labels.
- [ ] Toggling `T*` clearly marks preview as **Inferred (read-only)** and never mutates checkpoint metadata.
- [ ] Chart/Data Table toggles render matching values with `tabular-nums` alignment.

---

## 14. Synthetic BioDSL Failure Archetype Gallery (`?tab=archetypes`)

Because Research **never** surfaces individual family pedigrees, the Error Inspector uses **aggregate synthetic BioDSL archetypes** representing recurring failure modes:

```text
+----------------------------------------------------------------------+
| ARCHETYPE #EA-01 · Rare X-Linked Recessive Misclassified as AR       |
| Prevalence: ◐ Elevated in XLR probes (0.5045 conf -> [H:AR:COMPAT.]) |
| -------------------------------------------------------------------- |
| Synthetic Pattern (NOT a real family):                               |
|   [MOI:QUERY] [GEN:1] [AFFECTED:M] [GEN:2] [UNAF:F] [GEN:3] [AFF:M]  |
|   Active Side-Channels (current serve_model.py):                     |
|     slot = [0, 0, 0, 0, 0, 0, 0]   <- ZEROED                         |
|     gen  = [0, 0, 0, 0, 0, 0, 0]   <- ZEROED                         |
|     num  = [NaN, NaN, NaN, ...]    <- NaN                            |
| -------------------------------------------------------------------- |
| Why it fails: Without gen/slot structural embeddings, skip-gen male  |
| transmission resembles recessive AR inheritance tokens.              |
| Planned Fix: Populate real PedigreeGraph channels + balance XLR      |
| shards prior to training r07_248m.                                   |
+----------------------------------------------------------------------+
```

---

## 15. Calibration Metrics Mathematical Reference & Tooltips

| Metric | Formula Summary (Shown in Info Popover) | Good Target |
| :--- | :--- | :-: |
| **ECE** (Expected Calibration Error) | Weighted average `|acc(b) - conf(b)|` across equal-mass bins `b` (`n_b >= k`) | `<= 0.03` |
| **MCE** (Maximum Calibration Error) | `max_b |acc(b) - conf(b)|` worst-case single bin gap | `<= 0.08` |
| **Brier Score** | Mean squared error between predicted probability vector and one-hot outcome | Lower better |
| **AURC** (Area Under Risk–Coverage) | Integral of selective error rate across coverage `[0, 1]` | Lower better |
| **Temperature `T*`** | Scalar divisor minimizing NLL on held-out calibration split (`softmax(z / T*)`) | Near `1.0` |

### Statistical Caveat Copy
- `"ECE depends on bin count and split size. Always inspect the Clopper–Pearson 95% CI whiskers and compare equal-mass vs equal-width binning."`
- `"Temperature scaling improves probability calibration without changing top-1 argmax accuracy or fixing underlying rare-MOI bias."`

---

## 16. SSE Progress Contract (`POST /v1/research/models/{rung_id}/calibration-runs`)

| Event Type | Thinking Word | UI Effect |
| :--- | :--- | :--- |
| `cal.started` | `Scoping cohort` | Locks split hash & bin count (`15`) |
| `cal.batch` | `Honing priors` | Updates progress meter (`640 / 1,000`) |
| `cal.bins_ready` | `Auditing assumptions` | Renders reliability curve + merges sparse tail bins (`n < k`) |
| `cal.sweep_ready` | `Sweeping thresholds` | Populates Risk–Coverage curve + computes recommended `τ*` |
| `cal.sealed` | `Sealing recipe` | Stores `artifact_sha256`, clears `◌ pending` KPI pills |

---

## 17. Automated QA & Edge-Case Verification

1. **Zero Synthetic Fabrication Check:** Load page with `calibration_status: 'pending_eval'`; assert zero numeric `ECE`/`Brier`/`AURC` strings render anywhere (strictly `◌ pending`).
2. **Small-Split Guardrail:** Switch split to `val_comp_quick_fp16` (`100` samples, `400` active tokens); assert amber wide-CI advisory banner mounts above plot.
3. **Channel-Aware Fix Link:** Confirm `r04_150m` root-cause list explicitly names `serve_model.py` zeroed `slot`/`gen`/`field` and `NaN` `num` streams.
4. **Abstention Sweep Parity:** Drag `τ*` via mouse and step via `[` / `]` keys; verify numeric input and chart rule match to `±0.001`.
5. **k-Masking in Confusion Matrix:** Verify cells with `n < 5` omit `count` and `row_fraction` in JSON payload and apply secondary row masking.
