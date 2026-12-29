# 04 — Epistemic & Research Signature Components

```text
====================================================================================================
 DOCUMENT  : 04_epistemic_and_research_signature_components.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 COMPONENTS: EpistemicBadge, SuppressionBadge, RecipeCard, ChartFrame, ConfidenceBand,
             ExploratoryTag, PreRegLockBadge, ProvenancePopover
 DENSITY   : Compact default (14px base, 12px mono badges, 4px spacing grid)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Component Library Philosophy

GenInherit Research forbids bare, context-free numbers. Every figure, table cell, chart, and claim composes from **8 audited signature primitives** that visually enforce privacy (`k<5`), epistemic honesty (`● ○ ◌ ◐ ⬚`), statistical uncertainty (bounds, never raw point estimates), methodological intent (Exploratory vs Pre-Registered), and one-click provenance (`RecipeCard` + `ProvenancePopover`).

```text
COMPONENT COMPOSITION INSIDE A TYPICAL OBSERVATORY PANEL

+--------------------------------------------------------------------------------------------------+
| ChartFrame                                                                                       |
|  Title: Age-of-Onset Distribution by Generation   [ExploratoryTag]  [Recipe] [Table] [Export v]  |
|  ----------------------------------------------------------------------------------------------  |
|  |  Chart SVG Area (with ConfidenceBand ribbon + hatched <5 bars)                              | |
|  |                                                                                             | |
|  |  Gen1:  [█████████████████]  median 48.2 yr  [ConfidenceBand: 44.1–52.3]  (n=46)           | |
|  |  Gen2:  [██████████████]     median 41.7 yr  [ConfidenceBand: 38.0–45.4]  (n=58)           | |
|  |  Gen3:  [////////]           [SuppressionBadge: <5 primary]               (k<5 masked)     | |
|  |  Gen4:  [::::::::]           [SuppressionBadge: <5 complementary]         (diff. guard)    | |
|  ----------------------------------------------------------------------------------------------  |
|  Epistemic mix: [● 89 Present] [○ 12 Absent] [◌ 7 Unknown (hatched)]  |  ProvenancePopover ->   |
+--------------------------------------------------------------------------------------------------+
| RecipeCard (collapsed bar by default inside ChartFrame, expands smoothly below plot)             |
| [Hash] sha256:9d4a2e18 | syn_cohort_v4.2 | f080_cohort_statistics | seed 42 | [Copy BibTeX]      |
+--------------------------------------------------------------------------------------------------+
```

---

## 2. `EpistemicBadge` (Shared Core Vocabulary)

```text
  [● Present]   [○ Absent]   [◌ Unknown ///]   [◐ Conflict ~]   [◐ Inferred 0.78]   [⬚ Ghost]
```

| State | Visual Rules | Hover / Focus Tooltip |
| :--- | :--- | :--- |
| `VERIFIED_PRESENT` | Solid `#1252B8` 8px circle | *"Directly assayed and confirmed positive. Click for assay scope."* |
| `VERIFIED_ABSENT` | Hollow white circle, `2px solid #1252B8` | *"Assayed within scope and negative. Excludes unassayed regions."* |
| `UNKNOWN` | Dotted `#64748B` ring + **diagonal hatch `#C6D1E0`** | *"Not tested or out of assay scope. NEVER equivalent to absent."* |
| `CONFLICTING` | Split amber circle + zigzag ring `#B45309` | *"Discordant assertions across sources; inspect ProvenancePopover."* |
| `INFERRED` | Half-filled gradient + mini `28px` probability bar | *"Posterior inferred by engine; always inspect accompanying ConfidenceBand."* |
| `GHOST` | Dashed `#94A3B8` outline, `opacity: 0.72` | *"Unverified anecdotal mention excluded from formal aggregates."* |

```ts
export interface EpistemicBadgeProps {
  state: "VERIFIED_PRESENT" | "VERIFIED_ABSENT" | "UNKNOWN" | "CONFLICTING" | "INFERRED" | "GHOST";
  probability?: number;         // Required if state === "INFERRED" (0..1)
  count?: number | "<5";        // Aggregate count in Research tables
  compact?: boolean;            // Icon + glyph only (keeps aria-label)
  onClick?: () => void;         // Opens ProvenancePopover
}
```

---

## 3. `SuppressionBadge` (`k < 5` Primary & Complementary Masking)

Maps directly to `PooledBin` returned by `app/viz/pooling.py` (`pool_and_suppress`).

```text
PRIMARY (0 < k < 5):                      COMPLEMENTARY (subtraction defense):
+---------------------------------+       +---------------------------------+
| [///] <5   [i]                  |       | [:::] <5*  [i]                  |
+---------------------------------+       +---------------------------------+
bg: --suppression-primary-bg              bg: --suppression-comp-bg
border: 1px dashed #64748B                border: 1px dotted #4F46E5
text: #334155 (tabular-nums)              text: #2D3A8C (tabular-nums)

TOTAL SUPPRESSED (single non-zero bin < 5):
+---------------------------------+
| [Shield] Total <5               |
+---------------------------------+
```

### 3.1 Popover Explanation Copy
- **Primary (`complementary: false`):** *"Hidden because fewer than 5 records (`k < 5`) fall in this cell. Small-cell suppression protects individuals from re-identification."*
- **Complementary (`complementary: true`):** *"Secondary mask applied so the single hidden `<5` cell cannot be recovered by subtracting visible cells from the published total (`pool_and_suppress`)."*

### 3.2 TypeScript Contract
```ts
export interface SuppressionBadgeProps {
  display: string;              // e.g. "<5" (from PooledBin.display)
  minCellK?: number;            // Default 5 (never < 2)
  complementary?: boolean;      // True when masked to defeat subtraction
  isTotal?: boolean;            // True when PooledTable.total_suppressed
  binLabel: string;             // Used for aria-label and Privacy Log
  policyRef?: string;           // e.g. "pooling.py:k5_complementary"
}
```

### 3.3 Exact CSS
```css
.gi-suppression-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 22px;
  padding-inline: 7px;
  border-radius: var(--radius-cell);
  font-family: var(--font-mono);
  font-size: var(--text-xs);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
  color: #334155;
  background: var(--suppression-primary-bg);
  border: var(--suppression-primary-border);
  cursor: help;
}

.gi-suppression-badge[data-complementary="true"] {
  color: var(--portal-accent);
  background: var(--suppression-comp-bg);
  border: var(--suppression-comp-border);
}

.gi-suppression-badge:focus-visible {
  box-shadow: var(--focus-ring);
  outline: none;
}
```

---

## 4. `RecipeCard` (Every Number Has a Reproducible Recipe)

```text
COLLAPSED STRIP (36px, embedded under ChartFrame or analysis card):
+--------------------------------------------------------------------------------------------------+
| [>] RECIPE   [Hash: 9d4a2e18]   syn_cohort_v4.2   f080_cohort_statistics   seed: 42   [Copy ID]  |
+--------------------------------------------------------------------------------------------------+

EXPANDED PANEL:
+--------------------------------------------------------------------------------------------------+
| [v] RECIPE — REPRODUCIBILITY RECORD                                 [● Hash Verified 18:10 UTC]  |
+--------------------------------------------------------------------------------------------------+
|  Dataset Pin     : syn_cohort_v4.2  (sha256:44fe10c2… | SYNTHETIC | CC-BY-4.0)                   |
|  Snapshots       : ClinVar 2026.08 · gnomAD v4.1 · HPO v24                                       |
|  Function Chain  : f079_cohort_filter -> f080_cohort_statistics -> pool_and_suppress(k=5)        |
|  Parameters      : { "min_cell_k": 5, "stratify": "generation", "bootstrap_n": 2000 }            |
|  Model / Engine  : bie-1.4.0 | adapter: none (deterministic) | seed: 42                          |
|  Status / Lock   : [ExploratoryTag]  or  [PreRegLockBadge: locked 2026-12-20]                    |
|  Output SHA-256  : 9d4a2e18b73f0190c41e27b9aa68f204e10922f18a51d0e8c3d7b91a20e61c44  [Copy]      |
+--------------------------------------------------------------------------------------------------+
|  [ View code/SQL ]   [ Open in Code Studio ]   [ Download Recipe JSON ]   [ Copy Methods Text ]  |
+--------------------------------------------------------------------------------------------------+
```

```ts
export interface RecipeSnapshotRef {
  source: string;               // "ClinVar" | "gnomAD" | "HPO"
  snapshotId: string;           // "2026.08"
  licenceCode: string;          // "CC-BY-4.0"
}

export interface RecipeCardProps {
  recipeId: string;
  title: string;
  datasetId: string;
  datasetVersion: string;
  datasetClassification: "SYNTHETIC" | "CONSENTED_DEIDENTIFIED";
  licenceCode: string;
  snapshots: RecipeSnapshotRef[];
  functionIds: string[];        // e.g. ["f079_cohort_filter", "f080_cohort_statistics"]
  parameters: Record<string, string | number | boolean | null>;
  querySnippet?: string;        // Sanitized DSL / Python snippet
  codeLanguage?: "python" | "sql" | "dsl";
  engineVersion: string;        // e.g. "bie-1.4.0"
  modelVersion?: string;        // e.g. "geninherit-r04-150m"
  seed: number;
  planHash: string;             // From orchestrator Plan.plan_hash
  outputHash: string;           // SHA-256 hex
  hashVerifiedAtUtc?: string;
  intentTag: "EXPLORATORY" | "PRE_REGISTERED" | "DEVIATION";
  defaultExpanded?: boolean;
  onOpenInCodeStudio?: (recipeId: string) => void;
  onVerifyHash?: (recipeId: string) => Promise<boolean>;
}
```

---

## 5. `ChartFrame` (Mandatory Wrapper for Every Data Visual)

No bare `<svg>` or chart canvas may mount outside a `ChartFrame`.

```text
+--------------------------------------------------------------------------------------------------+
| HEADER (min 48px)                                                                                |
|  Title (16px semibold, #0A2A5E)               [ExploratoryTag | PreRegLockBadge]                 |
|  Subtitle / cohort N / k>=5 note (12px, #4A5A70)                                                 |
|  Toolbar: [View: (•) Chart | ( ) Data Table]  [Expand]  [Provenance]  [Export SVG/PNG/CSV v]     |
+--------------------------------------------------------------------------------------------------+
| CANVAS / DATA TABLE AREA (min-height 240px, bg #FFFFFF)                                          |
|  - SVG renders role="img" with aria-labelledby + aria-describedby summary text                   |
|  - Toggle switches instantaneously to semantic <table> with identical k<5 SuppressionBadges!     |
|  - Screen-reader-only summary always describes main pattern, CI span, and suppressed count       |
+--------------------------------------------------------------------------------------------------+
| FOOTER STRIP                                                                                     |
|  Alt/SR summary line (truncated 1 line, expandable) | Licence: CC-BY-4.0 | Dataset: syn_v4.2     |
+--------------------------------------------------------------------------------------------------+
| EMBEDDED RecipeCard (collapsible)                                                                |
+--------------------------------------------------------------------------------------------------+
```

```ts
export interface ChartFrameTableColumn {
  key: string;
  label: string;
  align?: "start" | "end";
  isNumeric?: boolean;
}

export interface ChartFrameTableRow {
  id: string;
  cells: Record<string, string | number | { suppressed: true; display: string; complementary?: boolean }>;
}

export interface ChartFrameProps {
  chartId: string;
  title: string;
  subtitle?: string;
  altTextSummary: string;       // Mandatory plain-language SR & caption summary
  intentTag: "EXPLORATORY" | "PRE_REGISTERED" | "DEVIATION";
  privacyLevel: "SAFE" | "CAUTION" | "BLOCKED";
  suppressedCellCount: number;
  tableColumns: ChartFrameTableColumn[];
  tableRows: ChartFrameTableRow[];
  recipe: RecipeCardProps;
  loading?: boolean;
  error?: { code: string; message: string; requestId: string };
  onRetry?: () => void;
  onExport?: (format: "svg" | "png" | "csv" | "pdf") => void;
  onPromoteToAnalysis?: () => void;
  children: React.ReactNode;    // The chart plot itself
}
```

### 5.1 Export Sanitation Rule
- Exported `SVG` and `PNG` embed the `ChartFrame` title, legend, epistemic symbols, `<5` hatch `<defs>`, `licenceCode`, `datasetVersion`, and `outputHash` footer **inside** the rendered graphic so cropped screenshots retain attribution.
- Exported `CSV` strictly uses `PooledBin.display` (`"<5"`) for suppressed cells and appends comment metadata headers (`# dataset=...`, `# hash=...`, `# min_cell_k=5`).
- If `privacyLevel === "BLOCKED"`, all export controls disable with tooltip *"Export blocked due to active differencing risk."*

---

## 6. `ConfidenceBand` (Never Show a Bare Percentage)

```text
COMPACT INLINE VARIANT (tables, summary chips):
  0.64  [───●──────]  95% CI [0.51, 0.76]   (Bootstrap B=2000)

EXPANDED VARIANT (ChartFrame callouts, Model Lab):
  Estimate: 64.2%   (Wilson 95% CI: 51.4% – 76.1%, n=58 informative)
  0% |-----------------[======●=====]-----------| 100%
                        51.4%  64.2% 76.1%
  Reason: Moderate width due to 7 unknown-status relatives (◌) and k=5 pooling.
```

```ts
export interface ConfidenceBandProps {
  estimate: number;             // Point estimate (e.g. 0.642)
  lower: number;                // Lower bound
  upper: number;                // Upper bound
  scaleMin?: number;            // Default 0
  scaleMax?: number;            // Default 1
  unit?: "ratio" | "percent" | "years" | "hr" | "or";
  methodLabel: string;          // e.g. "95% Bootstrap CI (B=2000)" | "Wilson 95% CI"
  reason: string;               // Why the band is wide or narrow
  informativeN?: number | "<5"; // Hidden if < 5
  nullReference?: number;       // Optional vertical tick (e.g. 1.0 for OR/HR)
  variant?: "inline" | "card";
}
```

> **Validation rule:** In development builds, `ConfidenceBand` logs a console warning if `lower > estimate` or `estimate > upper` or if `reason` is empty. Bare percentages without bounds fail code review.

---

## 7. `ExploratoryTag` & `PreRegLockBadge`

```text
EXPLORATORY (Amber dashed — encourages humility against fishing):
+------------------------------------+
| [Compass] EXPLORATORY · Unplanned  |
+------------------------------------+
bg: #FFFBEB | text: #92400E | border: 1px dashed #D97706

EXPLORATORY + MULTIPLE COMPARISON NOTE:
+-------------------------------------------------------+
| [Compass] EXPLORATORY · FDR q=0.042 (24 tests run)    |
+-------------------------------------------------------+

PRE-REGISTERED / LOCKED (Indigo-Teal solid — sealed protocol):
+------------------------------------+
| [Lock] PRE-REG LOCKED · v1.0       |
+------------------------------------+
bg: #EEF0FC | text: #2D3A8C | border: 1px solid #A5B4FC

DEVIATION RECORDED (Post-lock change disclosed):
+-----------------------------------------------+
| [GitBranch] DEVIATION FROM LOCK · +1 change   |
+-----------------------------------------------+
bg: #FFFBEB | text: #92400E | border: 1px solid #D97706
```

```ts
export interface ExploratoryTagProps {
  fdrAdjusted?: boolean;
  testsCount?: number;          // Researcher degrees of freedom counter
  dofCounter?: number;          // Filter/threshold tweaks made in session
  qValue?: number;
  tooltipReason?: string;
}

export interface PreRegLockBadgeProps {
  lockVersion: string;          // e.g. "v1.0"
  lockedAtUtc: string;          // ISO-8601
  planHash: string;             // SHA-256 prefix
  deviationCount?: number;      // If > 0, renders Deviation sub-state
  onInspectLock?: () => void;   // Opens lock manifest diff modal
}
```

---

## 8. `ProvenancePopover` (One-Click Audit Path)

Clicking any `EpistemicBadge`, numeric aggregate, chart datum, or `EvidenceChip` opens a crisp floating `ProvenancePopover` (`max-width: 380px`, `--shadow-overlay`).

```text
+-------------------------------------------------------+
| PROVENANCE — Median Onset (Gen2)              [ X ]   |
+-------------------------------------------------------+
| Claim        : Median age-of-onset 41.7 yr [38.0–45.4]|
| Intent       : [ExploratoryTag]                       |
| Source Path  : Cohort syn_cohort_v4.2                 |
|                -> Filter: BRCA1 + VERIFIED_PRESENT    |
|                -> Function: f080_cohort_statistics    |
|                -> Pooling: pool_and_suppress(k=5)     |
| Epistemic    : ● 58 Present | ○ 6 Absent | ◌ 7 Unk    |
| Assay Scope  : Mixed panel + WES (deletions covered)  |
| Snapshots    : ClinVar 2026.08 | gnomAD v4.1          |
| Record Tier  : Tier 1 (de-identified aggregate)       |
| Version Pin  : syn_cohort_v4.2 (hash 9d4a2e18)        |
+-------------------------------------------------------+
| [ Open Recipe ]  [ Inspect in Privacy Log ]  [ Copy ] |
+-------------------------------------------------------+
```

```ts
export interface ProvenanceStep {
  label: string;
  value: string;
  mono?: boolean;
}

export interface ProvenancePopoverProps {
  triggerLabel: string;
  claimSummary: string;
  intentTag: "EXPLORATORY" | "PRE_REGISTERED" | "DEVIATION";
  steps: ProvenanceStep[];      // Ordered claim -> function -> pooling -> dataset
  epistemicCounts: Partial<Record<"VERIFIED_PRESENT" | "VERIFIED_ABSENT" | "UNKNOWN" | "CONFLICTING", number | "<5">>;
  assayScopeNote?: string;
  recordTier: string;           // Never reveals individual ID in Research
  versionPin: string;
  hashPrefix: string;
  onOpenRecipe?: () => void;
  onClose: () => void;
}
```

---

## 9. Interaction Flows & Focus Management

1. **Keyboard Triggering:** Every `SuppressionBadge`, `EpistemicBadge`, and provenance-enabled value renders as a semantic `<button type="button">` (or link) with `aria-haspopup="dialog"` / `aria-expanded`.
2. **Popover Focus Trap & Return:** Pressing `Enter`/`Space` opens `ProvenancePopover`, moves focus into the popover header, allows `Tab` through actions (`Open Recipe`, `Copy`), and pressing `Esc` closes it and returns focus cleanly to the triggering badge.
3. **Chart-to-Table Sync:** Inside `ChartFrame`, toggling `Data Table` preserves keyboard focus on the toggle segmented control and announces `"Showing accessible data table with N rows, M suppressed cells"` via `aria-live="polite"`.
4. **Copy Hash Confirmation:** Clicking `[Copy]` on `RecipeCard` changes the icon briefly to `Check` (`#0D9488`) for `1800ms` (or static text `"Copied"` under reduced motion) and announces via status region.

---

## 10. States: Empty, Loading, Error, Offline, Reduced Motion

| Component | Loading | Empty / N/A | Error | Offline |
| :--- | :--- | :--- | :--- | :--- |
| `ChartFrame` | Skeleton matching exact plot aspect ratio + shimmer header | Calm box explaining why 0 bins match + `[Reset filters]` | Error card with `ErrorCode`, `request_id`, `[Retry]` | Renders last cached snapshot with `[Offline cache]` tag; disables live re-run |
| `RecipeCard` | 1-line pulse strip | Never empty (required on every output) | Shows `"Hash verification failed"` in `#DC2626` + `[Re-verify]` | Disables `[Verify Hash]`; keeps cached hash copyable |
| `SuppressionBadge` | Skeleton pill `36x22px` | Not rendered when `k >= 5` | If pooling error: displays `BLOCKED` badge | Static `<5` tooltip remains functional |
| `ConfidenceBand` | Grey bar + text stub | `"Interval not estimable (k<5)"` | `"CI computation failed"` + request ID | Displays cached bounds |
| `ProvenancePopover` | Mini 3-line skeleton | N/A | Shows fallback cached summary + retry link | Works offline from attached bundle metadata |

---

## 11. Keyboard Shortcuts

| Shortcut | Component | Action |
| :--- | :--- | :--- |
| `Enter` / `Space` | All badges & chips | Open explanatory tooltip / `ProvenancePopover` |
| `Esc` | `ProvenancePopover` | Dismiss popover and restore focus to trigger |
| `T` (focused in ChartFrame) | `ChartFrame` | Toggle between Chart SVG and accessible Data Table |
| `R` (focused in ChartFrame) | `ChartFrame` | Expand / collapse embedded `RecipeCard` |
| `C` (focused on RecipeCard) | `RecipeCard` | Copy full SHA-256 `outputHash` |

---

## 12. WCAG 2.2 AA Rules
- **Non-color encoding:** `SuppressionBadge` uses hatch + dashed/dotted border + `<5` text; `ExploratoryTag` uses compass icon + dashed border + uppercase label; `PreRegLockBadge` uses padlock icon + solid border.
- **Chart SVG semantics:** `<svg role="img" aria-labelledby="title-id desc-id">` accompanied by the toggleable semantic `<table>` with `<th scope="col">` and `<th scope="row">`.
- **Contrast check:** `#92400E` on `#FFFBEB` = `6.91:1` (AA+); `#2D3A8C` on `#EEF0FC` = `8.78:1` (AAA); `#334155` on `#F1F5F9` = `9.42:1` (AAA).
- **Focus order:** `ChartFrame` toolbar buttons precede chart interactive nodes, which precede the `RecipeCard` summary strip.

---

## 13. Backend API & Function Mappings

| Component | Backend Source / Contract | Status |
| :--- | :--- | :--- |
| `SuppressionBadge` | `PooledBin` / `PooledTable` (`app/viz/pooling.py`, `min_cell=5`) | Existing |
| `ProvenancePopover` | `GET /runs/:id/provenance` + `f076–f082` output envelopes | Existing (extended metadata for cohorts) |
| `RecipeCard` | `Plan.plan_hash`, `snapshot_id`, `seed`, `engine_version` | Existing + **NEW** `GET /research/recipes/:id/verify` |
| `ChartFrame` export | Server-side SVG/CSV sanitized export respecting `k<5` | **NEW** `POST /research/exports/chart` |
| `ExploratoryTag` / `PreRegLockBadge` | Analysis lock manifest & DoF counter | **NEW** `/research/analyses/:id/lock` |

---

## 14. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Violates Observatory Ideology | Required Alternative |
| :--- | :--- | :--- |
| Rendering a chart without a `Data Table` toggle | Excludes screen-reader users and hides exact tabular values | Wrap every chart in `ChartFrame` with synchronized `<table>` |
| Rendering a bare percentage like `"64%"` | Hides uncertainty and sample precision | Always pair with `ConfidenceBand` (bounds + method + reason) |
| Replacing `<5` with `0` or blank cell | Fabricates absent data and violates k-anonymity honesty | Render `SuppressionBadge` (`<5` primary or `<5*` complementary) |
| Allowing `ProvenancePopover` to leak `individual_id` | Breaks strict Researcher aggregate boundary | Strip `individual_id` server-side (matching `f076_family_search`) |
| Letting `ExploratoryTag` look like a subtle grey caption | Researchers overlook unplanned p-hacking risks | Use crisp amber dashed pill with `testsCount` / DoF disclosure |
| Copying unmasked raw CSV on `ChartFrame` export | Leaks small cells outside the UI | Route CSV exports strictly through `pool_and_suppress` |

---

## 15. QA Acceptance Checklist
- [ ] Every one of the 8 components has Storybook stories covering default, compact, hover, focus, loading, error, and reduced-motion states.
- [ ] `SuppressionBadge` accurately differentiates `complementary: false` vs `complementary: true` in both color and hatch angle.
- [ ] `ChartFrame` `Data Table` view mirrors the exact same suppressed cells as the SVG plot.
- [ ] `ConfidenceBand` renders null reference tick cleanly for OR/HR plots (`nullReference = 1.0`).
- [ ] `PreRegLockBadge` visibly transitions to Deviation state when `deviationCount > 0`.
- [ ] `ProvenancePopover` traps focus safely and restores focus to the trigger on `Esc`.
- [ ] Exported SVG retains inline `<defs>` hatch patterns and footer hash when opened standalone.
