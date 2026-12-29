# 11 — Pattern Observatory & Multiple-Testing Workbench

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** `/research/patterns` (with query state `?cohort=&fdr=&alpha=&test=&view=&selected=`)  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` with `font-variant-numeric: tabular-nums`  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`  
**Parent Spec:** Design System Lock v1.0 (`brand-900: #0A2A5E`, `surface: #FFFFFF`, `line: #DCE5F1`)

---

## 1. Purpose, Scientific Mandate & Scope

The **Pattern Observatory** is GenInherit Research's hypothesis-screening surface for discovering statistically defensible phenotype–gene, mode-of-inheritance (`AD`, `AR`, `XLR`, `XLD`, `MT`, `DENOVO`), pedigree-structure, and penetrance signals across **k-anonymized cohorts** without ever exposing a single individual, family ID, or unperturbed small cell.

Every statistical claim rendered on this page carries:
1. **An explicit recipe hash** (`recipe_sha256` truncated to 10 chars, copyable full digest) binding cohort snapshot ID, inclusion/exclusion predicates, imputation policy, test statistic, and multiple-testing correction procedure.
2. **Simultaneous raw and adjusted inference** (`p_raw`, `q_value`, `BH` / `BY` / `Bonferroni` / `Holm`, effect size + 95% CI, bootstrap stability score).
3. **Mandatory k-anonymity enforcement** (`k >= 5` default, configurable stricter up to `k >= 20` by workspace policy). Cells below `k` render as **Suppressed (`<k`)** with diagonal grey-blue hatch — never inferred by subtraction from row/column totals (secondary suppression active).
4. **Epistemic integrity tags** using the locked Research glyph vocabulary so missing/unknown phenotypes are never confused with verified absence during contingency-table counting.

---

## 2. Locked Design Tokens & Epistemic Visuals

| Token | Value | Observatory Usage |
| :--- | :--- | :--- |
| `--brand-900` | `#0A2A5E` | Topbar headings, axis titles, locked-recipe pills |
| `--brand-700` | `#1252B8` | Verified-present glyph `●`, primary links |
| `--brand-500` | `#2F7BEA` | Significant signal markers, active brush border |
| `--brand-200` | `#C9DEFB` | CI whisker tracks, selected table row border |
| `--brand-50` | `#F2F7FE` | Filter rail tint, alternating data-grid rows |
| `--portal-accent` | `#2D3A8C` | Primary CTA ("Run Sweep"), active view tab underline |
| `--portal-accent-bright` | `#4F46E5` | FDR threshold line, focus rings, hovered volcano point |
| `--portal-soft` | `#EEF0FC` | Active hypothesis badge fill, FDR summary strip |
| `--surface` | `#FFFFFF` | Card background, plot canvas, table surface |
| `--ink-900` | `#0F1B2D` | Primary metrics, table values (`tabular-nums`) |
| `--ink-600` | `#4A5A70` | Axis labels, subtitles, recipe metadata |
| `--ink-400` | `#7A8798` | Disabled controls, suppressed cell hint text |
| `--line` | `#DCE5F1` | 1px card hairlines, gridlines, table dividers |
| `--status-ok` | `#0D9488` | Survives FDR + bootstrap stability ≥ 0.80 |
| `--status-warn` | `#D97706` | Nominal `p < α` only (fails FDR) or `◐` conflicting |
| `--status-danger` | `#DC2626` | Over-dispersion warning, secondary suppression breach |

### Epistemic Glyphs in Contingency & Feature Cards
- `●` **Verified present** — solid `#1252B8` circle (counted in `n_present`)
- `○` **Verified absent** — hollow `#1252B8` 2px ring (counted in `n_absent`)
- `◌` **Unknown** — dotted `#64748B` ring + 45° grey-blue diagonal hatch (`repeating-linear-gradient(-45deg, #F1F5F9, #F1F5F9 4px, #DCE5F1 4px, #DCE5F1 8px)`). **Never** pooled with `○` absent unless user explicitly enables a sensitivity toggle logged in the recipe hash.
- `◐` **Conflicting** — amber `#D97706` half-circle with zigzag divider (excluded from primary `2×2` Fisher test; counted in conflict sensitivity column)
- **Inferred** — half-filled blue-indigo gradient circle + inline 36×6px probability bar
- `⬚` **Ghost** — dashed `#94A3B8` rounded square at 60% opacity (imputed placeholder or pending hypothesis under prereg draft)

---

## 3. Desktop Wireframe (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Pattern Observatory     [Cohort: gih-coh-2026.12 v]  [k>=5 LOCK]  [?]  |
| Recipe: sha256:8f31c9a20b  |  Tests m=1,248  |  FDR: BH q<0.05  |  Snapshots: 4  |  [Lock Analysis]|
+------------------------+----------------------------------------------------+----------------------+
| SCOPE & CORRECTION     |  [Volcano] [Manhattan] [Heatmap] [Forest] [QQ]     | INSPECTOR / SIGNAL   |
| ---------------------- |  ------------------------------------------------  | -------------------- |
| Cohort N=1,420 fam     |  +----------------------------------------------+  | PKD1 x Renal Cyst    |
| (0 individuals shown)  |  | -log10(p)                                    |  | MOI: AD  |  ● 84%    |
|                        |  | 10 |                      * PKD1:cyst        |  |                      |
| Test Family            |  |  8 |             *   *                       |  | Odds Ratio: 6.42     |
| (*) Fisher Exact       |  |  6 |       o   *       *                     |  | 95% CI [4.18, 9.86]  |
| ( ) Chi-Sq (Yates)     |  |  4 | - - - - - - - - - - - - - - q=0.05 - - |  | p_raw:  1.12e-11     |
| ( ) Cochran-Mantel-H.  |  |  2 |     .  .. : .  .. . :  ..   o           |  | q_BH:   1.40e-08     |
| ( ) Firth Logistic     |  |  0 +----+----+----+----+----+----+---------> |  | Boot stab: 0.96      |
|                        |  |   -4   -2    0   +2   +4   +6  log2(OR)      |  | -------------------- |
| Correction (m = 1,248) |  +----------------------------------------------+  | 2x2 Cohort Table     |
| [x] Benjamini-Hochberg |  [x] Show FDR=0.05  [x] Label top 8  [ ] Hide ns   | (k>=5 masked)        |
| [ ] Benjamini-Yekut.   |  Brushed: 0 pts  |  Nominal: 142  |  FDR pass: 38  |       Yes   No   ◌   |
| [ ] Holm-Bonferroni    |  ------------------------------------------------  | Pres  184  [//]  19  |
| [ ] Storey q-value     |  HYPOTHESIS LEDGER (sorted by q_BH asc)            | Abs    41  210   28  |
|                        |  Signal           MOI  log2OR  95% CI    p_raw  q  | Conf    6   [//]  0  |
| Alpha / q slider       |  ---------------  ---  ------  --------  ----- --- |                      |
| 0.001 [====|===] 0.20  |  PKD1:renal_cyst  AD   +2.68   2.0..3.3  1e-11 1e-8| [//]=Suppressed (k<5)|
| q* = 0.050             |  HTT:chorea       AD   +3.12   2.4..3.8  4e-10 2e-7| 2ndary mask applied  |
|                        |  BRCA2:breast_ca  AD   +1.84   1.2..2.5  8e-08 3e-5| -------------------- |
| Unknown (◌) Policy     |  CHEK2:mod_onset  AR   +1.21   0.6..1.8  3e-04 0.02| Sensitivity Check    |
| (*) Exclude (primary)  |  LMNA:cardiomyop  AD   +1.15   0.5..1.7  9e-04 0.04| ◌ -> Absent: q=2e-8  |
| ( ) Treat as Absent*   |  HFE:liver_iron   AR   +0.91   0.2..1.6  0.004 0.09| ◌ -> Present: q=9e-8 |
| ( ) MICE Impute (m=5)* |  [//] Suppressed  XLD  [//]    [//]      [//]  [//]| Stability: ROBUST    |
|                        |                                                    | -------------------- |
| Min Effect |log2OR|    |  +----------------------------------------------+  | [Send to Analysis]   |
| [ 0.50 ]               |  | Active thinking: Adjusting FDR (m=1,248)...  |  | [Pin to Report Fig]  |
|                        |  +----------------------------------------------+  | [Inspect in Code]    |
+------------------------+----------------------------------------------------+----------------------+
| Status: 38/1,248 survive BH q<0.05 | 14 cells suppressed (k<5, 4 secondary) | Last sync: 12:04:19Z |
+----------------------------------------------------------------------------------------------------+
```

---

## 4. Compact Split View (1024px–1279px) & Tablet Drawer

- Below `1280px`, the **Scope & Correction** rail collapses into a slide-over drawer toggled by `[Filters (5)]` in the sub-header; the **Inspector** opens as a right sheet (`400px` wide) when a row or plot point is selected.
- The plot canvas retains a minimum height of `340px` and never compresses below `560px` width without switching to the stacked **Cards + Spark-CI** ledger layout.

---

## 5. Layout Geometry, CSS & Tailwind Specs

```css
/* src/styles/research-observatory.css */
.observatory-shell {
  display: grid;
  grid-template-rows: 52px auto 1fr 32px;
  grid-template-columns: 264px minmax(0, 1fr) 320px;
  grid-template-areas:
    "header  header  header"
    "banner  banner  banner"
    "rail    canvas  inspector"
    "footer  footer  footer";
  height: 100dvh;
  background: var(--surface);
  color: var(--ink-900);
  font-size: 14px;
  line-height: 1.45;
}

@media (max-width: 1279px) {
  .observatory-shell {
    grid-template-columns: minmax(0, 1fr);
    grid-template-areas:
      "header"
      "banner"
      "canvas"
      "footer";
  }
}

.suppressed-cell {
  background-image: repeating-linear-gradient(
    -45deg,
    #F1F5F9 0px,
    #F1F5F9 5px,
    #DCE5F1 5px,
    #DCE5F1 10px
  );
  color: var(--ink-400);
  font-family: "JetBrains Mono", monospace;
  font-variant-numeric: tabular-nums;
  user-select: none;
}

.fdr-threshold-line {
  stroke: var(--portal-accent-bright);
  stroke-width: 1.5px;
  stroke-dasharray: 6 4;
}

.unknown-glyph-hatch {
  fill: url(#hatch-unknown-diag);
  stroke: #64748B;
  stroke-dasharray: 2 2;
}
```

### Tailwind v4 Surface Classes
- Plot card container: `rounded-lg border border-[#DCE5F1] bg-white p-4 shadow-[0_1px_2px_rgba(15,27,45,0.04)]`
- Recipe pill: `inline-flex items-center gap-1.5 rounded-full bg-[#EEF0FC] px-2.5 py-0.5 font-mono text-[12px] text-[#2D3A8C] ring-1 ring-inset ring-[#C9DEFB]`
- Hypothesis table row: `h-9 border-b border-[#DCE5F1] text-[13px] tabular-nums hover:bg-[#F2F7FE] focus-visible:outline-2 focus-visible:outline-[#4F46E5]`
- Primary button ("Run Sweep"): `h-8 rounded-md bg-[#2D3A8C] px-3 text-[13px] font-medium text-white hover:bg-[#4F46E5] disabled:bg-[#DCE5F1] disabled:text-[#7A8798]`
- Numeric cells: `font-mono text-right tabular-nums tracking-[-0.01em]`

---

## 6. Component Hierarchy & TypeScript Contracts

```text
PatternObservatoryPage
├── ObservatoryHeader (cohort picker, k-lock badge, recipe SHA pill, Lock CTA)
├── RecipeBanner (test count m, correction method, snapshot timestamp, drift alert)
├── ScopeCorrectionRail
│   ├── CohortScopeSummary (aggregates only; zero PII)
│   ├── TestFamilySelector
│   ├── MultipleTestingControls (BH/BY/Holm/Bonferroni/Storey + q slider)
│   ├── UnknownPolicyRadio (exclude | treat_absent | treat_present | mice)
│   └── EffectSizeThresholdInput
├── ObservatoryCanvas
│   ├── ViewSwitcherTabs (Volcano | Manhattan | Heatmap | Forest | QQ)
│   ├── VolcanoPlotCanvas (Canvas2D + SVG overlay axes/labels for 10k+ points)
│   ├── ManhattanMOIPlot
│   ├── PhenotypeGeneHeatmap (primary + secondary k-masking)
│   ├── ForestCIPlot
│   ├── QQInflationPlot (genomic inflation factor λ_GC readout)
│   └── HypothesisLedgerTable (virtualized via TanStack Virtual)
├── SignalInspectorPanel
│   ├── SignalSummaryHeader
│   ├── Contingency2x2Grid (with unknown ◌ & conflict ◐ rows)
│   ├── SensitivitySparkStrip
│   ├── EpistemicBreakdownBar
│   └── DownstreamActionBar (Send to Analysis, Pin to Report, Open in Code)
└── StatusTelemetryFooter
```

```ts
export type MultipleTestingMethod =
  | 'benjamini_hochberg'
  | 'benjamini_yekutieli'
  | 'holm_bonferroni'
  | 'bonferroni'
  | 'storey_q';

export type AssociationTestFamily =
  | 'fisher_exact'
  | 'chi_square_yates'
  | 'cochran_mantel_haenszel'
  | 'firth_logistic';

export type UnknownPolicy =
  | 'exclude'
  | 'treat_as_absent'
  | 'treat_as_present'
  | 'mice_impute';

export type EpistemicBucket =
  | 'verified_present'
  | 'verified_absent'
  | 'unknown'
  | 'conflicting'
  | 'inferred'
  | 'ghost';

export type SuppressionReason =
  | 'primary_below_k'
  | 'secondary_margin_disclosure'
  | 'policy_locked_gene';

export interface MaskedCount {
  status: 'visible' | 'suppressed';
  value?: number; // strictly omitted server-side when status === 'suppressed'
  threshold_k?: number;
  reason?: SuppressionReason;
}

export interface HypothesisSignal {
  signal_id: string;
  locus_or_gene: string;
  phenotype_hpo: string;
  phenotype_label: string;
  moi: 'AD' | 'AR' | 'XLR' | 'XLD' | 'MT' | 'DENOVO';
  log2_odds_ratio: number | null;
  ci95_low: number | null;
  ci95_high: number | null;
  p_raw: number | null;
  q_adjusted: number | null;
  fdr_pass: boolean;
  bootstrap_stability: number; // 0.0 - 1.0 over B resamples
  n_families_total: number;
  suppression: SuppressionReason | null;
  epistemic_share: Record<EpistemicBucket, number>; // sums to 1.0
  contingency_2x2: {
    present_pos: MaskedCount;
    present_neg: MaskedCount;
    present_unknown: MaskedCount;
    absent_pos: MaskedCount;
    absent_neg: MaskedCount;
    absent_unknown: MaskedCount;
    conflict_pos: MaskedCount;
    conflict_neg: MaskedCount;
  };
  sensitivity: Array<{
    policy: UnknownPolicy;
    q_adjusted: number | null;
    log2_or: number | null;
    verdict: 'robust' | 'attenuated' | 'flipped' | 'suppressed';
  }>;
}

export interface PatternSweepRecipe {
  recipe_sha256: string;
  cohort_snapshot_id: string;
  cohort_version: string;
  k_threshold: number;
  test_family: AssociationTestFamily;
  correction: MultipleTestingMethod;
  alpha_q: number;
  min_abs_log2_or: number;
  unknown_policy: UnknownPolicy;
  n_hypotheses_m: number;
  bootstrap_resamples: number;
  random_seed: number;
  lambda_gc: number;
  suppressed_primary_count: number;
  suppressed_secondary_count: number;
}
```

---

## 7. Visualization Rules (5 Observatory Views)

| View | Primary Encoding | Critical Research Safeguard |
| :--- | :--- | :--- |
| **Volcano** | X = `log2(OR)`, Y = `-log10(p_raw)`, dashed indigo line at empirical `p` cutoff corresponding to `q = α` | Points with `suppressed` state are **never plotted** (not even jittered near zero); count shown in footer legend (`14 masked`). |
| **Manhattan (MOI-Faceted)** | X = Gene/HPO grouped by MOI lane (`AD`/`AR`/`XLR`/`XLD`/`MT`/`DENOVO`), Y = `-log10(q_adj)` | Displays `λ_GC` genomic inflation badge; warns amber if `λ_GC > 1.15` (unmodeled stratification). |
| **Heatmap** | Rows = Genes, Cols = HPO clusters, Color = signed `-log10(q) * sign(log2OR)` diverging (`#DC2626` ↔ `#FFFFFF` ↔ `#1252B8`) | Cells below `k` render diagonal hatch (`//`) + **secondary suppression** marks paired cells so margins cannot back-solve hidden counts. |
| **Forest Plot** | Horizontal 95% CI bars with diamond point estimate, vertical null line at `OR = 1.0` | Diamond fill encodes stability: solid `#0D9488` (≥ 0.80), amber outline (0.50–0.79), hollow dashed (< 0.50). |
| **Q–Q Plot** | Observed `-log10(p)` vs Uniform(0,1) expected `-log10(p)` with 95% concentration band | Mandatory diagnostic tab whenever user switches test family or runs `treat_as_absent` sensitivity. |

### Tooltip Specification
- Hovering a Volcano point displays a compact `260px` card anchored 12px off-cursor (flips at viewport edges): Gene × HPO, MOI pill, `log2OR` [95% CI], `p_raw`, `q_BH`, bootstrap stability, and epistemic mini-bar showing `% ● / ○ / ◌ / ◐`.
- Tooltips **never** show raw family counts if the signal includes any suppressed 2×2 cell.

---

## 8. Core Interaction Flows

### Flow A — Adjusting FDR & Multiple-Testing Method
1. User toggles correction from `Benjamini-Hochberg` to `Benjamini-Yekutieli` or drags `q*` slider (`0.001`–`0.20`).
2. Local client previews the BH/BY **threshold line movement** immediately via 60fps overlay update only (marks recipe pill as `Preview — Unsealed`).
3. Clicking **Apply & Reseal** (or auto-commit after 600ms debounce if live mode on) calls `POST /v1/research/patterns/sweep`.
4. Inline pondering pill cycles: `Scoping cohort` → `Checking k-anonymity` → `Adjusting FDR` → `Sealing recipe`.
5. Server returns new `recipe_sha256`, updated `q_adjusted` vector, and updated secondary suppression mask; browser pushes URL query parameters for shareable deep links.

### Flow B — Unknown (`◌`) Sensitivity Comparison
1. User selects a significant signal (`PKD1:renal_cyst`) and checks Inspector **Sensitivity Check**.
2. User toggles `Unknown Policy: Treat as Absent*` in the Scope Rail.
3. Banner turns **amber (`#D97706`)** reading: *"Sensitivity run active: Unknown (◌) recoded as Verified Absent (○). Primary preregistered counts remain unchanged."*
4. Diff badge appears on every ledger row whose `fdr_pass` flipped (`+2 gained`, `-4 lost`).
5. User can click **Keep Primary & Log Sensitivity Note** to attach both runs to an Analysis draft (hands off to Spec `12_analyses_lifecycle_and_prereg_lock.md`).

### Flow C — Brushing a Cluster to Create a Hypothesis Set
1. User holds `Shift` + drags rectangular brush across high-`log2OR`, low-`q` cluster on the Volcano canvas.
2. Selected points lock into `--portal-accent-bright` rings; ledger filters to brushed signals (`11 selected`).
3. Action bar slides up at canvas bottom: `[Compare Policies]` · `[Save as Cohort Slice]` · `[Create Prereg Analysis]` · `[Esc Clear]`.
4. Clicking **Create Prereg Analysis** opens modal summarizing `m = 1,248` total tests run (anti-p-hacking requirement: the full test denominator `m` is carried forward, never just the `11` brushed winners!).

---

## 9. Quantitative Thinking Vocabulary

Rendered inside the slim status capsule (`height: 28px`, subtle indigo shimmer when motion allowed):
- `Scoping cohort…` (building snapshot predicate & version lock)
- `Checking k-anonymity…` (evaluating primary & secondary cell suppression)
- `Bootstrapping…` (running `B = 1,000` cluster-resampled stability draws)
- `Adjusting FDR…` (computing `BH` / `BY` / `Storey` step-up thresholds across `m` tests)
- `Auditing assumptions…` (calculating `λ_GC`, Fisher/CMH sparse-cell checks)
- `Sealing recipe…` (computing canonical `recipe_sha256` digest)

---

## 10. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty (no cohort selected)** | Centered dashed frame (`border-[#C9DEFB]`) with cohort selector, quick-load sample benchmark cohort (`gih-syn-v4`), and explanation that zero individuals are browsable. |
| **Zero Survivors (`0` pass FDR)** | Volcano renders cleanly with threshold line visible and calm teal/slate banner: *"0 of 1,248 hypotheses survive BH q < 0.05. Showing top 10 nominal candidates (unadjusted, amber). Do not interpret as confirmed."* |
| **Loading / Skeleton** | Shimmer placeholders matching exact plot axes (`380px` height) and 10 ledger rows (`h-9`); thinking pill cycles quantitative stages with SSE progress fraction (`420 / 1,248`). |
| **Streaming Partial Sweep** | Plot progressively populates points in `100`-test batches with `Live partial FDR — threshold provisional` amber badge until final step-up completes. |
| **All Cells Suppressed (`<k`)** | Full diagonal-hatch matrix state with exact reason (`Cohort slice N=12 too small for k>=5 cross-tabulation`) and CTA `[Broaden Slice]` or `[Switch to Marginal Totals]`. |
| **API / Network Error** | Inline error strip preserving last committed plot at 65% opacity with `"Stale snapshot · 14m old"`, error code (`RESEARCH_429_BUDGET` or `RESEARCH_503_SWEEP`), and `[Retry with Same Seed]`. |
| **Offline / Stale Cache** | Top banner tinted `--brand-50` with padlock icon: `"Offline — displaying cached sealed recipe 8f31c9a20b. Interactive resealing disabled."` |
| **Reduced Motion** | `@media (prefers-reduced-motion: reduce)`: disables point entrance transitions, brush easing, and shimmer pulse; uses static indigo progress bar with numeric % text. |
| **High Contrast (`forced-colors`)** | Hatch pattern converts to solid `CanvasText` diagonal SVG ticks; FDR threshold uses `3px` stroke; focus rings use `Highlight`. |

---

## 11. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `/` | Focus hypothesis ledger search input |
| `1` – `5` | Switch plot view (`Volcano`, `Manhattan`, `Heatmap`, `Forest`, `QQ`) |
| `j` / `k` or `↑` / `↓` | Move active selection across ledger rows & sync plot highlight |
| `Enter` | Open/focus Signal Inspector for active row |
| `f` | Toggle FDR-survivors-only filter |
| `s` | Open Unknown (`◌`) sensitivity comparison popover |
| `l` | Open "Lock as Preregistered Analysis" modal |
| `Esc` | Clear Volcano brush selection or close drawer |

### Accessibility Requirements (WCAG 2.2 AA)
- **Contrast:** Primary text `#0F1B2D` on `#FFFFFF` = **16.9:1**; `--portal-accent` `#2D3A8C` on `#EEF0FC` = **8.9:1**; amber warning text uses `#92400E` on `#FEF3C7` (never bare `#D97706` body text).
- **Non-Color Encoding:** Significant vs nominal vs suppressed differ by **shape + stroke + fill pattern** (`●` solid, `○` ring, `//` diagonal hatch, `◐` amber half-zigzag), never hue alone.
- **Plot Keyboard Access:** Hidden-until-focused skip link `"Jump from plot to accessible data table"`; Volcano view pairs with virtualized ARIA table (`role="grid"`, `aria-rowcount`, `aria-colcount`) representing every unmasked point.
- **Live Regions:** `aria-live="polite"` announces sweep completion (`"Sweep sealed: 38 of 1,248 hypotheses survive BH q under 0.05; 14 cells suppressed."`); `aria-live="assertive"` only on suppression-policy breach or error.
- **Target Sizes:** Slider thumb `20×20px` inside `32px` hit area; toolbar buttons `≥ 32×32px` desktop, `44×44px` touch.

---

## 12. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Registry inspection | `GET /v1/registry` | Existing (Phase-3) | Lists 105 deterministic functions for recipe validation |
| Health & readiness | `GET /v1/health/ready` | Existing (Phase-3) | Confirms backend availability before sweep dispatch |
| Audit chain verify | `GET /v1/admin/audit/verify` | Existing (Phase-3) | Verifies immutable event chain for recipe lineage |
| Run pattern sweep | `POST /v1/research/patterns/sweep` | Proposed Research Service | Body: `PatternSweepRequest`; returns `202` + `sweep_id` |
| Stream sweep progress | `GET /v1/research/patterns/sweeps/{id}/events` | Proposed Research Service | SSE: `scope.resolved`, `kcheck.done`, `batch.scored`, `fdr.sealed` |
| Fetch sweep results | `GET /v1/research/patterns/sweeps/{id}` | Proposed Research Service | Returns `recipe` + masked `signals[]` + `qq_points[]` |
| Signal 2×2 detail | `GET /v1/research/patterns/sweeps/{id}/signals/{signal_id}` | Proposed Research Service | Enforces server-side secondary suppression (omits values) |
| Pin figure snapshot | `POST /v1/research/reports/figures` | Proposed Research Service | Hands off immutable SVG+data-hash payload to File 17 |

### Error Envelope Contract
```json
{
  "error": {
    "code": "RESEARCH_SUPPRESSION_BLOCKED",
    "message": "Requested stratification yields <5 families in >=60% of cells.",
    "recipe_sha256": null,
    "min_k_required": 5,
    "retryable": false
  }
}
```

---

## 13. Anti-Patterns & Design Guardrails

1. **NEVER** return suppressed cell counts in JSON and merely hide them with CSS `blur()` or `opacity: 0` — counts MUST be stripped server-side before transport.
2. **NEVER** display a raw `p < 0.05` badge in green without simultaneously showing `q_adjusted` and total test count `m` (prevents accidental p-hacking).
3. **NEVER** pool Unknown (`◌`) with Verified Absent (`○`) silently; any recoding MUST display an amber sensitivity banner and change `recipe_sha256`.
4. **NEVER** allow exporting only brushed "winner" rows without carrying the parent sweep's full denominator `m` into the analysis or report caption.
5. **NEVER** compute row/column marginal sums in the client from unmasked cells when secondary suppression is active — render server-verified marginals only.
6. **NEVER** render a Volcano plot without an accompanying accessible tabular ledger and Q–Q diagnostic tab.

---

## 14. QA Acceptance Checklist

- [ ] Every visible cell respects `k >= policy.k_threshold` and secondary margin suppression verified by differential privacy unit tests.
- [ ] Switching `UnknownPolicy` changes `recipe_sha256` and triggers amber sensitivity indicator.
- [ ] All 5 plot views (`Volcano`, `Manhattan`, `Heatmap`, `Forest`, `QQ`) synchronize hover/selection bidirectionally with the virtualized ledger.
- [ ] Zero raw `individual_id`, `family_id`, or `patient_name` tokens appear anywhere in DOM, tooltips, network payloads, or exported SVGs.
- [ ] Keyboard-only sweep, inspect, sensitivity check, and handoff to Analysis work without trapping focus.
- [ ] `prefers-reduced-motion: reduce` disables point animations and shimmer while preserving textual progress updates.

---

## 15. SSE Streaming Event Contracts (`GET /v1/research/patterns/sweeps/{id}/events`)

All sweep events share a canonical envelope compatible with Phase-3's `Last-Event-ID` resume semantics:

```json
{
  "event_id": "evt_01JXYZ8A4C",
  "event_type": "fdr.sealed",
  "sweep_id": "SWP-884",
  "emitted_at_iso": "2026-12-29T12:04:19.482Z",
  "thinking_phase": "sealing_recipe",
  "payload": {
    "recipe_sha256": "8f31c9a20b4e7d91c520a44f38d109c7e2b5416a9f0c821134d7e6f0a9b2c1d4",
    "m_hypotheses": 1248,
    "correction": "benjamini_hochberg",
    "alpha_q": 0.05,
    "nominal_count": 142,
    "fdr_survivors": 38,
    "lambda_gc": 1.04,
    "suppressed_primary": 10,
    "suppressed_secondary": 4
  }
}
```

### Event Sequence Table
| Sequence | Event Type | Thinking Word | UI Mutation |
| :-: | :--- | :--- | :--- |
| 1 | `scope.resolved` | `Scoping cohort` | Locks family count `N`, clears previous brush |
| 2 | `kcheck.done` | `Checking k-anonymity` | Reserves hatched cells, displays `suppressed_primary` + `suppressed_secondary` counts |
| 3 | `batch.scored` | `Bootstrapping` | Appends 100 scored points to Canvas2D buffer; updates progress `%` |
| 4 | `assumptions.ready` | `Auditing assumptions` | Populates Q–Q plot and `λ_GC` genomic inflation badge |
| 5 | `fdr.sealed` | `Adjusting FDR` → `Sealing recipe` | Draws final dashed indigo cutoff line, removes `provisional` banner, enables Lock CTA |

---

## 16. Micro-Interaction Timing & Canvas Performance Rules

| Interaction | Spec | Reduced-Motion Fallback |
| :--- | :--- | :--- |
| Plot hover hit-testing | Spatial quadtree (`d3-quadtree`), `<= 2ms` lookup on 10k points | Identical (pure data lookup) |
| Tooltip appear/hide | `60ms` delay in, `120ms` delay out (prevents flicker) | `0ms` instant show/hide |
| Threshold slider drag | `60fps` SVG line overlay preview; `600ms` debounce server reseal | Instant line jump |
| Brush selection ring | `1px` crisp `#4F46E5` stroke + `rgba(79,70,229,0.08)` fill | Identical |
| Ledger row focus sync | `scrollIntoView({ block: 'nearest' })` + highlight matching Volcano marker | `behavior: 'auto'` |

---

## 17. Statistical Guardrail Copy Deck

| Trigger Condition | Exact UI Message | Tone |
| :--- | :--- | :--- |
| `λ_GC > 1.15` | `"Elevated genomic inflation (λ_GC = 1.24). Consider Cochran–Mantel–Haenszel stratification by pedigree depth before interpreting q-values."` | Advisory amber |
| `Unknown` recoded | `"Sensitivity run active: Unknown (◌) recoded as Verified Absent (○). Primary preregistered counts remain unchanged."` | Explicit amber |
| `0` FDR survivors | `"0 of 1,248 hypotheses survive BH q < 0.05. Showing top 10 nominal candidates (unadjusted, amber). Do not interpret as confirmed."` | Calm neutral |
| `Suppressed cell` tooltip | `"Suppressed to preserve k>=5 anonymity. Secondary margin masking may also apply so hidden counts cannot be inferred."` | Educational |
| `Brushed winner` lock warning | `"Full test denominator (m = 1,248) will be carried into the Analysis draft alongside the 11 selected signals."` | Firm scientific |

---

## 18. Security & Statistical Integrity Threat Matrix

| Threat | Mitigation in UI + Service | Verification Test |
| :--- | :--- | :--- |
| **Back-solving `<k` cell from totals** | Secondary suppression removes paired cells; marginals sent server-verified only | Unit test sums unmasked rows/cols and asserts ≥ 2 masked cells per affected row/col |
| **Client devtools peeking at raw counts** | Server omits `value` key entirely when `status === 'suppressed'` | API contract test asserts `!('value' in maskedCell)` |
| **Cherry-picking / p-hacking export** | Export/Lock modals always bind parent `m_hypotheses` and `recipe_sha256` | Integration test verifies brushed subset carries `m = 1,248` |
| **Silent denominator drift** | Any filter change marks recipe badge `Unsealed Preview` until resealed | Playwright test edits `min_abs_log2_or` and verifies `Unsealed` chip |

---

## 19. Automated E2E & Visual Regression Scenarios

1. **Snapshot Matrix:** Capture Playwright screenshots at `1440×900` and `1024×768` for `Volcano`, `Heatmap` (with visible `//` hatch), `Zero Survivors`, and `Unknown Sensitivity Active`.
2. **Keyboard Walkthrough:** Tab from header → switch view with `3` (`Heatmap`) → arrow-navigate ledger → open Inspector (`Enter`) → trigger sensitivity popover (`s`) → clear with `Esc`.
3. **Forced-Colors Check:** Run automated CSS `forced-colors: active` audit confirming hatch contrast and `3px` threshold stroke visibility.
4. **Performance Gate:** Seed `10,000` synthetic signals; assert initial Canvas2D render `<= 250ms` and pointer hover hit-test `p95 <= 4ms`.
