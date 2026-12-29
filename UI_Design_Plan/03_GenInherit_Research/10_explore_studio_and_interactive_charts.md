# 10 — Explore Studio and Interactive Charts

```text
====================================================================================================
 DOCUMENT  : 10_explore_studio_and_interactive_charts.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTES    : /research/explore  |  /research/explore?cohort=:id&dv=:ver
 DENSITY   : Compact default (14px base, slim control toolbar, 2-col ChartFrame observatory grid)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Purpose & Design Stance

**Explore Studio** (`/research/explore`) provides **6 curated, publication-grade, interactive cohort visualisations**—each locked inside a `ChartFrame`, paired with a live `RecipeCard`, protected by `k<5` + complementary masking, and **explicitly tagged `EXPLORATORY`**.

Every tweak to stratification, binning, or age cut-offs:
1. Updates the embedded `RecipeCard` SHA-256 hash & query parameters instantly.
2. Re-runs `Checking k-anonymity` and updates the top-bar **Privacy Meter**.
3. Increments the visible **Researcher Degrees of Freedom (DoF)** counter so exploration never masquerades as confirmatory evidence.
4. Lets researchers click **`[Promote to Analysis ->]`** to convert any promising exploratory view into a versioned, pre-registrable Analysis object (`/research/analyses`).

---

## 2. Full Page Wireframe (`/research/explore`)

```text
+--------------------------------------------------------------------------------------------------+
| EXPLORE STUDIO   ·   Cohort: [coh_brca_all (n=412) v]           [DoF Tweaks: 3] [Promote ->]     |
| [ExploratoryTag: EXPLORATORY · Unplanned views]  |  syn_cohort_v4.2  |  Privacy: [!] 2 MASKED    |
+--------------------------------------------------------------------------------------------------+
| CONTROL RIBBON (sticky below Version Bar, compact 44px)                                          |
| Stratify: [Generation v]  |  Bin width: [5 yr v]  |  Sex: [All v]  |  Epistemic: [● Only v]      |
| [x] Show 95% CI bands     [x] Show n-at-risk      [ ] Manual apply     [Reset controls]          |
+--------------------------------------------------------------------------------------------------+
| 2-COLUMN CHARTFRAME OBSERVATORY GRID                                                             |
|                                                                                                  |
| +---------------------------------------------+ +----------------------------------------------+ |
| | 1. ONSET DISTRIBUTION BY GENERATION   [Exp] | | 2. KAPLAN–MEIER PENETRANCE             [Exp] | |
| |    [Chart | Table]  [Recipe]  [Export v]    | |    [Chart | Table]  [Recipe]  [Export v]     | |
| |  Age                                        | |  1.0 |                                       | |
| |   70 |   T          T                       | |  0.8 |              ____---- (95% band)      | |
| |   50 | [███]      [███]     T               | |  0.6 |         _---/  ··············         | |
| |   30 |   ⊥        [███]   [███]   [/////]   | |  0.4 |     _--/                              | |
| |   10 |             ⊥       ⊥      <5 masked | |  0.2 | ___/                                  | |
| |      +------------------------------------  | |  0.0 +-------------------------------------  | |
| |        Gen1       Gen2    Gen3    Gen4      | |       20   30   40   50   60   70   80 yr    | |
| |  Med: 48.2 [44–52]  41.7  36.9  [/// <5]    | |  At risk: 380  312  224  148   82   34   11  | |
| |  [>] Recipe: sha256:9d4a2e18 · B=2000       | |  [>] Recipe: sha256:1b84e2c0 · Log-rank p=.02| |
| +---------------------------------------------+ +----------------------------------------------+ |
|                                                                                                  |
| +---------------------------------------------+ +----------------------------------------------+ |
| | 3. SEX-BIAS TRANSMISSION TEST         [Exp] | | 4. SEGREGATION HEATMAP (AGGREGATED)    [Exp] | |
| |    [Chart | Table]  [Recipe]  [Export v]    | |    [Chart | Table]  [Recipe]  [Export v]     | |
| |  Male trans.   [██████████] 48.1% [40–56%]  | |  Gene   | Gen1  | Gen2  | Gen3  | Gen4       | |
| |  Female trans. [███████████] 51.9% [44–60%] | |  BRCA1  | ▓▓ 42 | ██ 58 | ▓▓ 29 | [/// <5]   | |
| |  Expected 1:1  |----------:---------|       | |  BRCA2  | ▒▒ 18 | ▓▓ 31 | ▒▒ 14 | [::: <5*]  | |
| |  Exact binom p = 0.64 (not significant)     | |  LMNA   | ░░  9 | ▒▒ 12 | [///] | [::: <5*]  | |
| |  [>] Recipe: sha256:e40a11d2 · f081         | |  [>] Recipe: sha256:77c091a5 · pooled k=5    | |
| +---------------------------------------------+ +----------------------------------------------+ |
|                                                                                                  |
| +---------------------------------------------+ +----------------------------------------------+ |
| | 5. CARRIER COUNTS BY GENERATION       [Exp] | | 6. VARIANT FREQUENCY BY ANCESTRY       [Exp] | |
| |    [Chart | Table]  [Recipe]  [Export v]    | |    [Chart | Table]  [Recipe]  [Export v]     | |
| |  Stacked: ● Present | ○ Absent | ◌ Unknown  | |  [!] Population bias: EUR 68% of cohort      | |
| |  Gen1  [████████░░░░/////]  n=104           | |  EUR   [█████████████████] 0.42 [0.36–0.48]  | |
| |  Gen2  [███████████░░░░////] n=148          | |  SAS   [█████████]         0.24 [0.18–0.31]  | |
| |  Gen3  [████████░░░░░/////] n=112           | |  EAS   [██████]            0.15 [0.10–0.22]  | |
| |  Gen4  [████████////]       n=48            | |  AFR   [█████]             0.13 [0.08–0.19]  | |
| |  [>] Recipe: sha256:55f80c33 · f077         | |  OCE   [/// <5]            [SuppressionBadge]| |
| +---------------------------------------------+ +----------------------------------------------+ |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Specification of the 6 Prebuilt Observatory Charts

| # | Chart Title | Visual Geometry | Key Controls | Uncertainty & Suppression Rules | Backend Source |
| :-: | :--- | :--- | :--- | :--- | :--- |
| **1** | **Onset Distribution by Generation** | Box-and-whisker + overlaid jitter-free kernel violin | Stratify, Bin width (`5/10 yr`), Sex | Shows median + bootstrap 95% CI band; **never plots individual patient dots**; `<5` strata hatched | `f080` + **NEW** stats endpoint |
| **2** | **Kaplan–Meier Penetrance** | Step curve + shaded Greenwood 95% CI ribbon + **n-at-risk row** | Stratify (`gene`/`sex`), Max age (`60/80/100`), Censor toggle | Tail truncates or masks step drops when `n_at_risk < 5` (mandatory privacy stop!) | **NEW** survival endpoint |
| **3** | **Sex-Bias Transmission Test** | Horizontal bar pair vs dashed `50%` null line | Stratify (`gene`/`MOI`), Exact binomial / Fisher toggle | Shows Wilson 95% CI + exact p-value + caveat (`"Ascertainment may skew"`) | `f081_compare_families_deidentified` |
| **4** | **Segregation Heatmap (Aggregated)** | Ordered blue-indigo sequential matrix (`#F2F7FE -> #2D3A8C`) | Rows (`gene`/`HPO`), Cols (`Gen`/`Assay`) | Primary `<5` (`///`) + complementary `<5*` (`:::`) hatches; **no individual cell tooltips** | `f078` + `f077` + `pool_and_suppress` |
| **5** | **Carrier Counts by Generation** | 100% or count stacked bars (`● Present`, `○ Absent`, `◌ Unknown`) | Mode (`Counts` / `Proportions`), Include `◌ Unknown` | Unknown hatched clearly—never folded into Absent; masks `<5` sub-segments | `f077_aggregate_carriers_by_generation` |
| **6** | **Variant Frequency by Ancestry** | Horizontal lollipop / CI bar ramp | Metric (`Carrier prop.` / `AF`), Sort (`Value` / `N`) | Inline amber **Population Bias Warning** when cohort skewed `>=65%` or group `<5` | `f080` + `gnomAD` overlay |

> **Critical Privacy Rule for Chart 1 & Chart 2:** Standard research papers often scatter individual patient dots over boxplots or draw single-step vertical ticks for censoring events in Kaplan-Meier plots. **GenInherit Research forbids both**: Chart 1 renders smooth density / IQR summaries only, and Chart 2 suppresses step drops once `n_at_risk < 5` (ending the curve with a crisp hatched `<5 masked tail` marker).

---

## 4. Exact Styling & Control Ribbon Specs

```css
.gi-explore-ribbon {
  position: sticky;
  top: calc(var(--topbar-height) + var(--versionbar-height));
  z-index: 20;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  min-height: 44px;
  padding: 6px 16px;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(6px);
  border-bottom: 1px solid var(--line);
}

.gi-explore-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
}

@media (max-width: 1180px) {
  .gi-explore-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

.gi-heatmap-cell {
  border-radius: 3px;
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  font-variant-numeric: tabular-nums;
  text-align: center;
  transition: outline-color var(--dur-fast) var(--ease-standard);
}

.gi-heatmap-cell:hover,
.gi-heatmap-cell:focus-visible {
  outline: 2px solid var(--portal-accent-bright);
  outline-offset: -1px;
}

.gi-dof-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 26px;
  padding-inline: 10px;
  border-radius: 9999px;
  font-size: var(--text-xs);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: var(--status-warn-ink);
  background: var(--status-warn-soft);
  border: 1px dashed var(--status-warn);
}
```

---

## 5. TypeScript Data & Chart Contracts

```ts
export type ExploreStratifyBy = "none" | "generation" | "gene" | "sex" | "ancestry_proxy" | "assay_type";
export type ExploreChartId =
  | "onset_by_generation"
  | "km_penetrance"
  | "sex_bias_test"
  | "segregation_heatmap"
  | "carriers_by_generation"
  | "frequency_by_ancestry";

export interface ExploreControlState {
  cohortId: string;
  datasetVersion: string;
  stratifyBy: ExploreStratifyBy;
  binWidthYears: 5 | 10 | 15;
  sexFilter: "ALL" | "FEMALE" | "MALE";
  epistemicMode: "PRESENT_ONLY" | "PRESENT_AND_ABSENT" | "INCLUDE_UNKNOWN_SPLIT";
  showConfidenceBands: boolean;
  showNumberAtRisk: boolean;
  manualApply: boolean;
  dofTweaksCount: number;             // Increments per applied control tweak in session
}

export interface KmCurvePoint {
  ageYears: number;
  survivalProb: number;               // 0..1 (1 - penetrance) or penetrance 0..1
  ciLower: number;
  ciUpper: number;
  nAtRiskDisplay: string;             // "148" or "<5"
  tailMasked: boolean;                // True once n_at_risk < 5
}

export interface KmPenetrancePayload {
  strataLabel: string;
  curve: KmCurvePoint[];
  atRiskTicks: Array<{ age: number; display: string; suppressed: boolean }>;
  logRankPValue?: number | null;
  censoredCountDisplay: string;
  caveat: string;
}

export interface HeatmapCellDTO {
  rowKey: string;
  colKey: string;
  count: number | null;
  display: string;                    // "42" or "<5"
  suppressed: boolean;
  complementary: boolean;
  intensityRatio: number | null;      // 0..1 for sequential ramp
}

export interface ExploreChartBundle {
  chartId: ExploreChartId;
  title: string;
  altTextSummary: string;
  privacyLevel: "SAFE" | "CAUTION" | "BLOCKED";
  primarySuppressedCount: number;
  complementarySuppressedCount: number;
  recipeHash: string;
  seed: number;
  fdrAdjustedNote?: string;
  payload: unknown;                   // Typed union per chartId in implementation
}

export interface PromoteToAnalysisModalPayload {
  cohortId: string;
  datasetVersion: string;
  selectedChartIds: ExploreChartId[];
  controls: ExploreControlState;
  suggestedTitle: string;
  dofHistoryCount: number;
  targetMode: "DRAFT_EXPLORATORY" | "LOCK_PRE_REGISTERED";
}
```

---

## 6. Interaction Flows

### 6.1 Global Control Ribbon Change -> Live Recipe & Privacy Update
1. Researcher changes `Stratify` from `Generation` to `Ancestry`.
2. `dofTweaksCount` increments (`3 -> 4`), with subtle amber tooltip: *"4 exploratory adjustments made this session. Consider pre-registering before confirmatory testing."*
3. All 6 `ChartFrame`s simultaneously show compact `Checking k-anonymity` pulse overlay (never layout shift!).
4. Updated data resolves from `POST /research/explore/compute`; each `RecipeCard` updates its `sha256` hash prefix and `Parameters` JSON.
5. Top bar **Privacy Meter** updates immediately (e.g., `SAFE -> CAUTION: 4 MASKED`).

### 6.2 Full-Screen Chart Inspection (`[Expand]`)
- Clicking `[Expand]` inside any `ChartFrame` opens a wide modal (`92vw x 88vh`) with enhanced axis granularity, interactive cross-hair tooltip (displaying aggregate value + CI + epistemic mix), side-by-side **Data Table**, and direct `[Tune threshold ->]` Copilot link (sweeps penetrance/age cut-offs).

### 6.3 Cross-Filtering Guardrail
- Clicking a bar (e.g. `Gen2` in Chart 5) **does NOT silently filter all other charts** if doing so risks a differencing chain; instead it opens a tiny popover:
  - `[Inspect Provenance]` · `[Filter in Cohort Builder (checks diff. defense) ->]` · `[Ask Copilot]`.

### 6.4 Promoting Exploration to a Saved Analysis (`[Promote ->]`)
1. Click `[Promote ->]` in page header (or on a single `ChartFrame`).
2. Modal lets user pick which of the 6 charts to snapshot, enter analysis title, and choose:
   - **Save as Draft (Exploratory)** — preserves `dofTweaksCount` transparently in the analysis log!
   - **Convert to Pre-Registered Lock** — reminds user: *"Because you explored this dataset (`DoF=4`), lock it as a replication protocol on a held-out dataset or record prior exploration honestly."*
3. Submits `POST /research/analyses` (NEW) and navigates to `/research/analyses/:id`.

### 6.5 Exporting Publication Figures
- Single chart export (`SVG`, `PNG`, `CSV`, `PDF`) or `[Export all 6 bundle]` routes through server-side sanitizers that embed legends, `k<5` hatch `<defs>`, `EXPLORATORY` stamp, licence code, dataset pin, and `sha256` hashes.

---

## 7. States: Empty, Loading, Error, Offline, Reduced Motion

| State | Behavior |
| :--- | :--- |
| **No Cohort Selected** | Opens calm centered picker card listing saved authorized cohorts (`k>=5`) + `[Build a new cohort ->]`. |
| **Chart Individually Blocked (`k<5`)** | That single `ChartFrame` renders hatched calm mask `"Chart suppressed: fewer than 5 records in selected stratum."` Other unaffected charts stay visible! |
| **Loading (Initial)** | 6 `ChartFrame` skeletons in exact 2-column grid (zero CLS). |
| **Partial Error** | If Chart 2 (KM survival) times out while Charts 1, 3–6 succeed, only Chart 2 renders inline error with `ErrorCode`, `request_id`, and `[Retry]`. |
| **Offline** | Displays last cached charts read-only with `[Offline cache]` badge; disables control tweaks & exports requiring server sanitization. |
| **Reduced Motion** | Chart transitions, bar redraws, and expand modals snap instantaneously (`0ms`). |

---

## 8. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `1` – `6` | Focus ChartFrame 1 through 6 directly |
| `T` (inside ChartFrame) | Toggle Chart SVG <-> accessible `Data Table` |
| `R` (inside ChartFrame) | Expand / collapse embedded `RecipeCard` |
| `Shift+R` | Reset control ribbon to defaults |
| `P` | Open `[Promote to Analysis]` modal |
| `Esc` | Close expanded ChartFrame modal or Promote modal |

---

## 9. WCAG 2.2 AA Accessibility Rules
- Every single chart uses `<ChartFrame>` with meaningful `altTextSummary` describing trend direction, key CI span, and suppressed cell count (e.g., *"Median onset trends lower from Gen1 (48.2 yr, CI 44–52) to Gen3 (36.9 yr); Gen4 is suppressed below k=5."*).
- Series lines combine color AND distinct dash/marker shapes (`●`, `■`, `▲`, `◆`) so multi-stratum Kaplan–Meier curves stay readable in grayscale print.
- Heatmap cells (`Chart 4`) are keyboard-navigable with arrow keys (roving `tabindex`), announce row + column + value or `"suppressed below 5"`, and achieve high contrast (`#FFFFFF` text on dark `#2D3A8C` cells, `#0F1B2D` on light `#EEF0FC` cells).
- `DoF Tweaks` pill exposes full explanation in accessible tooltip/description.

---

## 10. Backend API & Function Mappings

| Chart / Feature | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| Carrier counts by generation (Chart 5) | `f077_aggregate_carriers_by_generation` (`app/functions/search_aggregate.py`) | Existing |
| Variant counts by gene (Chart 4 base) | `f078_aggregate_variants_by_gene` (`app/functions/search_aggregate.py`) | Existing |
| De-identified comparison (Chart 3 base) | `f081_compare_families_deidentified` (`app/functions/search_aggregate.py`) | Existing |
| Primary + complementary masking | `pool_and_suppress(min_cell=5)` (`app/viz/pooling.py`) | Existing |
| Explore studio batched compute | `POST /research/explore/compute` | **NEW** research-service |
| Kaplan–Meier penetrance + tail mask | `POST /research/explore/kaplan-meier` | **NEW** research-service |
| Promote exploratory view to analysis | `POST /research/analyses` | **NEW** research-service |
| Sanitized SVG/PNG/CSV chart export | `POST /research/exports/chart` | **NEW** research-service |

---

## 11. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Violates Observatory Ideology | Required Alternative |
| :--- | :--- | :--- |
| Overlaying individual patient dots/jitter on Chart 1 boxplots | Allows inferring outliers' ages and identities | Render smooth aggregated density / IQR + median CI only |
| Plotting Kaplan–Meier steps past `n_at_risk < 5` | Reveals exact age-of-onset of the last remaining individuals | Stop/mask the curve with hatched `<5 tail` once `n_at_risk < 5` |
| Omitting the `n-at-risk` row below penetrance curves | Hides dramatic variance inflation at older ages | Always display `n-at-risk` aligned to x-axis ticks (`<5` masked) |
| Letting researchers silently run 30 cuts and save only `p=0.04` | Classic p-hacking / HARKing failure | Track & display `DoF Tweaks` counter; carry into promoted Analysis |
| Removing the `EXPLORATORY` stamp on exported PNG/SVG | Causes downstream readers to assume pre-registered confirmation | Embed `EXPLORATORY` badge + `RecipeCard` hash inside exported image |
| Rendering unlabelled red-green heatmaps | Inaccessible for colorblind readers | Use monotonic blue-indigo ramp (`#F2F7FE -> #2D3A8C`) + numeric labels + hatch |

---

## 12. Secondary Wireframes & Interactive Modal Specs

### 12.1 Expanded `ChartFrame` Modal (Chart 2: Kaplan–Meier Penetrance)

```text
+--------------------------------------------------------------------------------------------------+
| KAPLAN–MEIER CUMULATIVE PENETRANCE   [ExploratoryTag]  [View: Chart | Table]  [Tune ->]    [ X ] |
| Cohort: coh_brca_all (n=412) · Stratify: Gene (BRCA1 vs BRCA2) · Curve stops when n_at_risk < 5  |
+--------------------------------------------------------------------------------------------------+
|  1.0 |                                                                      ····· 95% CI ribbon  |
|  0.8 |                                        ____________//// [Tail masked: n<5]                |
|  0.6 |                          _____________/   (BRCA1 ● solid #2D3A8C)                         |
|  0.4 |               __________/        --------/  (BRCA2 ■ dashed #2F7BEA)                      |
|  0.2 |       _______/          --------/                                                         |
|  0.0 +------/---------------------------------------------------------------------------------   |
|       20        30        40        50        60        70        80  Age (years)                |
|                                                                                                  |
|  N AT RISK (mandatory aligned table, k<5 masked):                                                |
|  BRCA1 :  240       198       142        94        51        22       [/// <5]                   |
|  BRCA2 :  172       144       108        76        44        18       [::: <5*]                  |
+--------------------------------------------------------------------------------------------------+
|  Stat: Log-rank p = 0.024 (unadjusted, exploratory)  |  Ascertainment caveat prominently noted   |
|  [>] Recipe: sha256:1b84e2c0 · syn_cohort_v4.2 · seed 42 · [Export SVG] [Export PNG] [Export CSV]|
+--------------------------------------------------------------------------------------------------+
```

### 12.2 `Promote to Analysis` Modal Wireframe

```text
+------------------------------------------------------------------+
| Promote Exploratory Views to Saved Analysis                [ X ] |
+------------------------------------------------------------------+
| Analysis Title                                                   |
| [ BRCA1/2 Onset & Penetrance Exploration (syn_v4.2)            ] |
|                                                                  |
| Select Charts to Snapshot (exact parameters & hashes pinned)     |
| [x] 1. Onset Distribution by Generation   (sha256:9d4a2e18)      |
| [x] 2. Kaplan–Meier Penetrance            (sha256:1b84e2c0)      |
| [ ] 3. Sex-Bias Transmission Test         (sha256:e40a11d2)      |
| [x] 5. Carrier Counts by Generation       (sha256:55f80c33)      |
|                                                                  |
| Methodological Provenance (automatically preserved!)             |
| • Prior exploration tweaks : DoF = 4 recorded honestly           |
| • Target status            : (•) Draft Exploratory               |
|                              ( ) Pre-Reg Replication Protocol    |
| [!] Note: You explored syn_cohort_v4.2 already. Pre-registration |
|     claims require confirming on a held-out dataset/version.     |
+------------------------------------------------------------------+
| [ Cancel ]                      [ Create Analysis Record -> ]    |
+------------------------------------------------------------------+
```

### 12.3 Cross-Filtering Guardrail Popover (on Bar / Cell Click)

```text
+-----------------------------------------------+
| Gen2 · BRCA1 Carriers (n=58)            [ X ] |
| CI: 49–67 | ● 58 Present (k>=5 OK)            |
+-----------------------------------------------+
| [i] Open ProvenancePopover                    |
| [>] Filter in Cohort Builder (diff. checked)  |
| [>_] Ask Research Copilot (/tune sensitivity) |
+-----------------------------------------------+
```

### 12.4 Export Metadata Footer Embedded Inside Every Vector SVG
Every exported SVG/PNG appends a crisp `28px` `#F2F7FE` footer strip with `#DCE5F1` top hairline:
`GenInherit Research · EXPLORATORY (DoF=4) · syn_cohort_v4.2 · ClinVar 2026.08 | gnomAD v4.1 · min_cell_k=5 · CC-BY-4.0 · hash:1b84e2c0 · 2026-12-29T18:10Z`

### 12.5 Sample `Explore` Response Fragment (Chart 2 KM)

```json
{
  "chartId": "km_penetrance",
  "privacyLevel": "CAUTION",
  "primarySuppressedCount": 1,
  "complementarySuppressedCount": 0,
  "recipeHash": "1b84e2c0f9a2117d",
  "seed": 42,
  "atRiskTicks": [
    { "age": 20, "display": "380", "suppressed": false },
    { "age": 40, "display": "224", "suppressed": false },
    { "age": 60, "display": "82", "suppressed": false },
    { "age": 80, "display": "<5", "suppressed": true }
  ],
  "logRankPValue": 0.024,
  "caveat": "Exploratory unadjusted log-rank test; ascertainment bias likely inflates penetrance."
}
```

### 12.6 API Error Handling Matrix (`/research/explore`)

| Error Code | HTTP | User-Facing Copy | Recovery Action |
| :--- | :---: | :--- | :--- |
| `E_COHORT_SUPPRESSED` | 422 | `"Selected stratum yields fewer than 5 records."` | Render calm hatched mask in single `ChartFrame` |
| `E_KM_INSUFFICIENT_EVENTS` | 422 | `"Too few events to estimate survival curve reliably."` | Show text summary + recommend wider cohort |
| `E_EXPORT_BLOCKED` | 403 | `"Export disabled while Privacy Meter is BLOCKED."` | Link to Privacy Meter breakdown popover |
| `E_COMPUTE_TIMEOUT` | 504 | `"Chart computation exceeded timeout."` | Isolate error to that `ChartFrame` with `[Retry]` |

### 12.7 Performance Budgets & Responsive Behavior
- **Chart rendering engine:** Lightweight SVG/Visx primitives with hardware-clean layout (no heavy WebGL overhead needed for pooled aggregates).
- **Grid breakpoints:** `>= 1180px` = 2-column grid; `< 1180px` = crisp single-column stack preserving `240px–300px` plot heights so labels never collide.
- **Partial streaming render:** Each chart card accepts independent resolution via `Promise.allSettled` / batched SSE `visual.ready` events so fast bar charts appear in `< 200ms` while bootstrap CI ribbons finish smoothly.
- **i18n keys:** `research.explore.title`, `research.explore.dofBadge`, `research.explore.promote`, `research.explore.chart1.title`–`chart6.title`, `research.explore.km.tailMasked`, `research.explore.caveat.ascertainment`.

### 12.8 Reference React Component Structure (`ExploreStudioPage.tsx`)

```tsx
export function ExploreStudioPage() {
  const [controls, setControls] = useState<ExploreControlState>(DEFAULT_EXPLORE_CONTROLS);
  const [promoteOpen, setPromoteOpen] = useState(false);
  const charts = useExploreCharts(controls);

  const updateControl = <K extends keyof ExploreControlState>(key: K, value: ExploreControlState[K]) => {
    setControls((prev) => ({
      ...prev,
      [key]: value,
      dofTweaksCount: key === "manualApply" ? prev.dofTweaksCount : prev.dofTweaksCount + 1,
    }));
  };

  return (
    <main id="main-content" className="flex flex-col min-h-full">
      <ExploreHeader
        cohortId={controls.cohortId}
        dofCount={controls.dofTweaksCount}
        onPromote={() => setPromoteOpen(true)}
      />
      <ExploreControlRibbon controls={controls} onChange={updateControl} onReset={() => setControls(DEFAULT_EXPLORE_CONTROLS)} />
      <section className="gi-explore-grid p-4">
        {EXPLORE_CHART_ORDER.map((chartId) => (
          <ExploreChartSlot
            key={chartId}
            chartId={chartId}
            bundle={charts.byId[chartId]}
            loading={charts.loadingById[chartId]}
            error={charts.errorById[chartId]}
            onRetry={() => charts.retryChart(chartId)}
            onPromoteSingle={() => setPromoteOpen(true)}
          />
        ))}
      </section>
      {promoteOpen && (
        <PromoteToAnalysisModal
          controls={controls}
          charts={charts.byId}
          onClose={() => setPromoteOpen(false)}
        />
      )}
    </main>
  );
}
```

### 12.9 Storybook & Automated E2E Test Matrix

| Scenario | Assertion |
| :--- | :--- |
| `AllSixChartsLoaded` | Every chart mounts inside `ChartFrame` with `EXPLORATORY` tag & `RecipeCard` |
| `KmTailMaskedBelow5` | Curve stops cleanly with hatched `<5` marker when `n_at_risk < 5` |
| `DofCounterIncrements` | Changing `Stratify` + `Bin width` bumps pill `0 -> 2` and persists into Promote modal |
| `ChartTableToggleParity` | Toggling `Data Table` displays identical `<5` and `<5*` suppressed cells |
| `SingleChartTimeout` | Only failing `ChartFrame` renders error + `[Retry]`; sibling 5 charts remain interactive |
| `HeatmapArrowKeyNav` | Arrow keys traverse cells with row/col/value or `"suppressed below 5"` aria announcement |

---

## 13. QA Acceptance Checklist
- [ ] All 6 prebuilt charts mount exclusively inside `<ChartFrame>` with working `Data Table` toggle and embedded `RecipeCard`.
- [ ] Zero individual scatter points or unmasked `<5` Kaplan–Meier tail ticks render anywhere.
- [ ] `DoF Tweaks` increments honestly on each control change and carries over when promoting to `/research/analyses`.
- [ ] `Promote to Analysis` preserves exact dataset pin, snapshot tuple, controls JSON, and `EXPLORATORY` intent tag.
- [ ] Chart 4 heatmap cells navigate cleanly via arrow keys and distinguish primary (`///`) vs complementary (`:::`) masks.
- [ ] Single-chart backend failure isolates gracefully inside that `ChartFrame` without crashing the other 5 charts.
- [ ] Exported SVGs include inline hatch `<defs>`, `EXPLORATORY` badge, licence, and SHA-256 footer.
- [ ] Clicking a chart element opens the safe cross-filter popover instead of silently executing differencing chains.
- [ ] Kaplan–Meier `n-at-risk` table stays horizontally aligned with x-axis age ticks across resize.
- [ ] Grayscale print test confirms multi-stratum series stay distinguishable via dash patterns and marker shapes.
