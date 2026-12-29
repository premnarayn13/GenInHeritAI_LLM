# 06 — Research Overview and Project Dashboard

```text
====================================================================================================
 DOCUMENT  : 06_research_overview_and_project_dashboard.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTE     : /research/overview  (default home after sign-in & pledge)
 DENSITY   : Compact default (14px base, 28-32px table rows, 16px card padding, 12-col grid)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Purpose & Design Stance

`/research/overview` is the researcher's mission control — **not a marketing dashboard of vanity KPIs**. Within 5 seconds of landing, a researcher should know:
1. **Which project and pinned dataset version** they are working in (and whether any saved analyses drifted behind a new release).
2. **Which analyses are pre-registered/locked vs. exploratory drafts**, plus current run status or hash-verification health.
3. **Current privacy posture** across the active project (small-cell suppressions triggered, query budget remaining).
4. **Model Lab & Knowledge snapshot alerts** affecting ongoing evaluations.
5. **Fast entry points** to build a cohort, explore charts, open a guarded notebook, or launch a planned Copilot run.

---

## 2. Full Page Wireframe (`/research/overview`)

```text
+--------------------------------------------------------------------------------------------------+
| OVERVIEW  ·  Project: BRCA-Meta Observatory                     [+ New Analysis]  [Build Cohort] |
| Active dataset: syn_cohort_v4.2 (SYNTHETIC · CC-BY-4.0)  |  Last verified: 18:04 UTC             |
+--------------------------------------------------------------------------------------------------+
| [! STALE ALERT BANNER — shown only when drift exists]                                            |
| Dataset syn_cohort_v4.2 replaced v4.1 on 2026-11-12. 2 saved analyses pinned to v4.1 may be      |
| stale (an_8790, an_8803).                        [ Compare v4.1 -> v4.2 ]   [ Review stale (2) ] |
+--------------------------------------------------------------------------------------------------+
| KPI SUMMARY STRIP (4 cards, hairline #DCE5F1, strictly tabular-nums, zero bare vanity stats)     |
| +----------------------+ +----------------------+ +----------------------+ +-------------------+ |
| | AUTHORIZED COHORTS   | | ACTIVE ANALYSES      | | PRIVACY SUPPRESSIONS | | QUERY BUDGET (HR) | |
| | 4 cohorts            | | 7 total              | | 6 cells (<5)         | | 12 / 20 narrow    | |
| | 4,200 pooled rec     | | [Lock] 2 Pre-Reg     | | 4 prim · 2 comp      | | [■■■■■■□□□□] 60%  | |
| | k>=5 enforced        | | [Exp]  5 Exploratory | | 0 diff. blocks (7d)  | | Resets 19:00 UTC  | |
| +----------------------+ +----------------------+ +----------------------+ +-------------------+ |
+--------------------------------------------------------------------------------------------------+
| MAIN 12-COL GRID: Left 8 cols (Recent Analyses)                | Right 4 cols (Alerts & Starts)  |
| +------------------------------------------------------------+ | +-----------------------------+ |
| | RECENT ANALYSES & RUNS        [All] [Locked] [Exploratory] | | | QUICK STARTS                | |
| | ---------------------------------------------------------- | | | [>] Build a new cohort      | |
| | TITLE / ID               TYPE         DATA    STATUS   HASH| | | [>] Explore interactive plot| |
| | Onset shift Gen1–Gen3    [Pre-Reg]    v4.2    ✓ Repro  9d4a| | | [>] Open Code Studio (safe) | |
| | an_8812 · Updated 14m    🔒 v1.0              ● Match      | | | [>] Plan with Copilot (/pl) | |
| | ---------------------------------------------------------- | | +-----------------------------+ |
| | X-linked bias check      [Exploratory] v4.2   ◉ Run    —   | | | KNOWLEDGE & MODEL ALERTS    | |
| | an_8819 · Bootstrapping  FDR q=0.04   64%     (Cancel)     | | | [!] ClinVar 2026.08 out     | |
| | ---------------------------------------------------------- | | |     3 analyses use 2026.04  | |
| | Consang. loop cluster    [Exploratory] v4.1!  ● Draft  c18b| | | [●] Model rung r07 card     | |
| | an_8803 · STALE SNAPSHOT ⚠ v4.1 pinned        Re-run ->    | | |     ECE 0.031 [0.024–0.039] | |
| | ---------------------------------------------------------- | | | [!] Pop. bias note: AFR/EAS | |
| | Carrier rate by ancestry [Pre-Reg]    v4.1!   ✓ Run    44a2| | |     under-rep. in lit_v2    | |
| | an_8790 · STALE SNAPSHOT 🔒 v1.0              Diff ->      | | +-----------------------------+ |
| | ---------------------------------------------------------- | | | EPISTEMIC HEALTH (v4.2)     | |
| |  [ View all 7 analyses -> ]                                | | | ● Present  62%  2,604       | |
| +------------------------------------------------------------+ | | ○ Absent   21%    882       | |
|                                                                | | ◌ Unknown  14%    588 (///) | |
| +------------------------------------------------------------+ | | ◐ Conflict  3%    126 (~)   | |
| | PROJECT REPRODUCIBILITY & ACTIVITY FEED                    | | | [Open Data Catalogue ->]    | |
| | 18:04  ✓ Hash verified on an_8812 (sha256:9d4a2e18)        | | +-----------------------------+ |
| | 17:42  [!] Privacy Meter flagged CAUTION on coh_brca_gen   | |                                 |
| | 16:15  [Lock] an_8812 locked as Pre-Reg v1.0 (plan a71f)   | |                                 |
| | 14:30  [DB] Dataset syn_cohort_v4.2 indexed (3 snapshots)  | |                                 |
| +------------------------------------------------------------+ |                                 |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Card & Layout Specifications

### 3.1 Grid & Spacing Rules
- Main container: `max-w-[1440px] mx-auto px-5 py-4 flex flex-col gap-4`.
- KPI Strip: `grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-3`.
- Main Content Grid: `grid grid-cols-1 lg:grid-cols-12 gap-4` (Left `lg:col-span-8`, Right `lg:col-span-4`).
- Card surface: `bg-surface border border-line rounded-[10px] p-4`.
- Table rows in Recent Analyses: `min-h-[48px]` (2-line structured cell: title + ID/meta subline), `border-b border-line last:border-b-0`, hover fill `#F2F7FE`.

### 3.2 Stale Dataset Drift Banner
- Appears **only** when `staleAnalysisCount > 0`.
- Style: `bg-[#FFFBEB] border border-[#FCD34D] border-l-4 border-l-[#D97706] rounded-[8px] px-4 py-3 text-sm text-[#92400E]`.
- Never auto-migrates pinned analyses! Clicking `[Compare v4.1 -> v4.2]` opens the Version Diff Drawer showing added/retired records, changed snapshot IDs, and affected cohort sizes (`k>=5` suppressed).

### 3.3 Epistemic Health Mini-Strip (Right Rail)
Displays the active dataset's pooled observation mix using **exact locked glyphs and hatches** so researchers spot high missingness (`◌ Unknown`) before designing cohorts:
- Uses a stacked horizontal bar with solid `#1252B8` (Present), white `#FFFFFF` with `#1252B8` inner stroke (Absent), **45° diagonal hatch `#C6D1E0`** (Unknown), and amber zigzag token `#D97706` (Conflict).
- Any category with `0 < count < 5` masks cleanly via `SuppressionBadge` (`<5`).

---

## 4. TypeScript Data & Component Contracts

```ts
export type AnalysisStatus =
  | "DRAFT"
  | "PLANNED_LOCKED"
  | "RUNNING"
  | "RUN_COMPLETE"
  | "REPRODUCED"
  | "ARCHIVED"
  | "FAILED";

export interface OverviewKpiSummary {
  authorizedCohorts: number;
  pooledRecordCountDisplay: string;    // "4,200" or "<5"
  activeAnalysesTotal: number;
  preRegisteredCount: number;
  exploratoryCount: number;
  primarySuppressions7d: number;
  complementarySuppressions7d: number;
  differencingBlocks7d: number;
  queryBudgetUsed: number;
  queryBudgetLimit: number;
  queryBudgetResetsAtUtc: string;
}

export interface RecentAnalysisRow {
  id: string;
  title: string;
  intentTag: "EXPLORATORY" | "PRE_REGISTERED" | "DEVIATION";
  lockVersion?: string;
  fdrSummary?: string;                 // e.g. "FDR q=0.04"
  datasetVersion: string;
  isStale: boolean;                    // datasetVersion !== activeLatestVersion
  status: AnalysisStatus;
  progressPct?: number;                // Present when status === "RUNNING"
  runId?: string;                      // Enables inline Cancel / Trace jump
  hashPrefix?: string;                 // 8-char SHA-256 prefix
  hashMatchVerified?: boolean;
  updatedAtUtc: string;
}

export interface OverviewAlertItem {
  id: string;
  category: "SNAPSHOT_UPDATE" | "MODEL_LAB" | "POPULATION_BIAS" | "ACCESS_DECISION";
  severity: "info" | "warn" | "danger";
  title: string;
  detail: string;
  actionLabel: string;
  actionHref: string;
  timestampUtc: string;
}

export interface EpistemicHealthSlice {
  state: "VERIFIED_PRESENT" | "VERIFIED_ABSENT" | "UNKNOWN" | "CONFLICTING";
  countDisplay: string;                // e.g. "2,604" or "<5"
  pct: number | null;                  // null if suppressed
  suppressed: boolean;
}

export interface ResearchActivityEvent {
  id: string;
  timestampUtc: string;
  kind: "HASH_VERIFIED" | "PRIVACY_CAUTION" | "PRIVACY_BLOCKED" | "ANALYSIS_LOCKED" | "DATASET_INDEXED" | "RUN_COMPLETED";
  summary: string;
  href?: string;
  metaCode?: string;                   // e.g. "sha256:9d4a2e18"
}

export interface ResearchOverviewPayload {
  projectId: string;
  projectName: string;
  activeDatasetVersion: string;
  latestDatasetVersion: string;
  staleAnalyses: Array<{ id: string; pinnedVersion: string; title: string }>;
  kpis: OverviewKpiSummary;
  recentAnalyses: RecentAnalysisRow[];
  alerts: OverviewAlertItem[];
  epistemicHealth: EpistemicHealthSlice[];
  activityFeed: ResearchActivityEvent[];
  lastVerifiedUtc: string;
}
```

---

## 5. Exact Tailwind v4 Styling Specs

```tsx
export const overviewClasses = {
  kpiCard:
    "bg-surface border border-line rounded-[10px] p-3.5 flex flex-col gap-1 min-w-0",
  kpiLabel:
    "text-[11px] font-semibold tracking-[0.05em] uppercase text-ink-600",
  kpiValue:
    "text-[24px] leading-[1.2] font-semibold text-brand-900 tabular-nums",
  kpiSub:
    "text-[12px] text-ink-600 flex items-center gap-2 flex-wrap",
  filterTabBase:
    "px-2.5 h-7 rounded-[6px] text-[12px] font-medium text-ink-600 hover:bg-brand-50",
  filterTabActive:
    "px-2.5 h-7 rounded-[6px] text-[12px] font-medium bg-portal-soft text-portal-accent",
  quickStartBtn:
    "w-full px-3 py-2 rounded-[8px] border border-line bg-surface hover:bg-portal-soft hover:border-[#A5B4FC] flex items-center justify-between text-[14px] text-ink-900 transition-colors duration-[120ms]",
  staleChip:
    "inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[11px] font-mono bg-[#FFFBEB] text-[#92400E] border border-[#FCD34D]",
  reproChip:
    "inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[11px] font-mono bg-[#F0FDFA] text-[#0F5E57] border border-[#99F6E4]",
};
```

---

## 6. Interaction Flows

### 6.1 Inline Filter Tabs on Recent Analyses
- Tabs: `All (7)` · `Locked (2)` · `Exploratory (5)` · `Stale (2)` · `Running (1)`.
- Filters client-side on cached payload with instant URL sync (`?tab=stale`) and preserves keyboard focus on the tablist.

### 6.2 Inline Running Job Progress & Cancel
- Any row with `status === "RUNNING"` subscribes lightly to run SSE (or shares the shell's active run store) and renders a compact `6px` progress bar + `%` (`tabular-nums`) + direct `[Cancel]` link.
- Clicking row title navigates to `/research/analyses/:id` with live `PonderingPanel` open.

### 6.3 Quick Start `[Plan with Copilot (/plan)]`
- Opens the Assistant Dock in panel mode pre-seeded with `/plan ` and contextual chip `@project:BRCA-Meta` + active dataset pin (`syn_cohort_v4.2`).

### 6.4 Handling Stale Analyses
1. Researcher clicks `[Review stale (2)]` on the amber drift banner.
2. Recent Analyses switches to `Stale` tab.
3. Clicking `[Re-run ->]` on `an_8803` opens a confirmation modal:
   - Shows diff between `v4.1` and `v4.2` (record count delta, snapshot changes).
   - Emphasizes: *"Creates a new version (`an_8803-r2`) on `v4.2`. The original `v4.1` record and its hash stay immutable."*

---

## 7. States: Empty, Loading, Error, Offline, Reduced Motion

| State | Rendering |
| :--- | :--- |
| **Empty (Brand-New Project)** | Keep KPI strip visible (`0 cohorts`, `0 analyses`, `k>=5 enforced`). Replace Recent Analyses table with clean onboarding checklist: (1) Browse Data Catalogue -> (2) Build First Cohort -> (3) Run Pre-Planned Analysis. |
| **Empty (No Matching Filter Tab)** | `"No analyses match 'Stale' in this project."` + `[Reset filter]` button. |
| **Loading** | 4 KPI shimmer cards + 4×48px skeleton rows + 3 alert card skeletons matching exact final dimensions (zero CLS). |
| **Error** | Inline red-bordered card inside main canvas: `"Could not load project overview (E_TIMEOUT)."` + `request_id` chip + `[Retry]`. Shell top bar & Privacy Meter remain usable (Privacy Meter fails closed if affected). |
| **Offline** | Displays last cached overview with calm `[Offline cache · saved 18:04 UTC]` pill; disables `[+ New Analysis]` and inline `[Cancel]`. |
| **Reduced Motion** | Running row progress bar updates smoothly with `transition: none`; pulse dots render static. |

---

## 8. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `N` | Open `[+ New Analysis]` modal |
| `B` | Navigate to Cohort Builder (`/research/cohorts`) |
| `1` / `2` / `3` / `4` | Switch Recent Analyses filter (`All` / `Locked` / `Exploratory` / `Stale`) |
| `ArrowUp` / `ArrowDown` | Move focus across Recent Analyses rows |
| `Enter` | Open focused analysis or Quick Start link |

---

## 9. WCAG 2.2 AA Accessibility Rules
- Page heading `<h1>` receives `id="overview-heading"` inside `<main aria-labelledby="overview-heading">`.
- Each KPI card uses `<dl>` or `<section aria-label="...">` so screen readers pair label, value, and subtitle logically.
- Epistemic Health stacked bar pairs with an accessible `<ul>` summary listing exact state, count (or `<5`), and percentage so color/hatch is never the only channel.
- Stale Analysis rows include explicit text `"STALE SNAPSHOT"` — never rely solely on amber `!` icon.
- Query budget bar uses `role="progressbar"` with `aria-valuenow`, `aria-valuemin="0"`, `aria-valuemax`, and descriptive `aria-label="Hourly narrow query budget"`.

---

## 10. Backend API & New Research-Service Mappings

| Dashboard Widget | Endpoint / Source | Status |
| :--- | :--- | :--- |
| Project overview aggregate | `GET /research/projects/:id/overview?dv=v4.2` | **NEW** research-service |
| Recent analyses list & statuses | `GET /research/projects/:id/analyses?limit=10` | **NEW** research-service |
| Active running jobs cancel | `POST /runs/:run_id/cancel` | Existing (`app/api/routers/runs.py`) |
| Dataset version diff | `GET /research/datasets/:id/diff?from=v4.1&to=v4.2` | **NEW** research-service |
| Model lab summary card alert | `GET /research/models/summary` | **NEW** research-service (reads Pillar 4 reports) |
| Epistemic health counts (`k>=5`) | `pool_and_suppress` aggregate from `f080` family | Existing pooling + **NEW** dataset-wide endpoint |
| Activity & audit feed | `GET /research/projects/:id/activity?limit=20` | **NEW** research-service |

---

## 11. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Hurts Observatory Integrity | Required Alternative |
| :--- | :--- | :--- |
| Auto-updating pinned analyses silently on new dataset release | Destroys historical reproducibility and breaks published hashes | Flag as `STALE SNAPSHOT` and create a new immutable revision on user re-run |
| Showing vanity counters like `"1,248 AI insights discovered!"` | Encourages p-hacking and misrepresents exploratory outputs | Show exact counts split by `[Pre-Reg]` vs `[Exploratory]`, plus privacy suppressions |
| Displaying raw individual names in Recent Activity | Violates `"no individual is ever visible"` | Log only analysis IDs, cohort labels, hashes, and suppression counts |
| Mixing draft and reproduced analyses with identical green checkmarks | Masks which results actually passed hash verification | Reserve `✓ Repro` (`#0F5E57`) exclusively for hash-verified re-executions |
| Omitting population-bias alerts from the home screen | Leads analysts to ignore underrepresented cohorts early | Surface active `POPULATION_BIAS` notices in the right alert rail |
| Hiding query budget until a user gets blocked | Causes frustrating surprise lockouts mid-sprint | Show compact `12 / 20 narrow` meter continuously in KPI strip & Privacy Meter |

---

## 12. Secondary Wireframes & Drill-Down Modals

### 12.1 `[+ New Analysis]` Modal

```text
+-------------------------------------------------------------------+
| Create New Analysis                                         [ X ] |
| Everything starts with a pinned dataset version and clear intent. |
+-------------------------------------------------------------------+
| Analysis Title                                                    |
| [ Age-of-onset attenuation across BRCA1 generations             ] |
|                                                                   |
| Base Cohort (must satisfy k >= 5)                                 |
| [ coh_brca_early_onset (n=142, syn_cohort_v4.2)               v ] |
|                                                                   |
| Methodological Intent                                             |
| (•) Exploratory Draft  — free iteration; DoF counter tracked      |
| ( ) Pre-Registered Plan — define metrics & lock before running    |
|                                                                   |
| Pinned Snapshots (inherited from project, editable before run)    |
| [ClinVar 2026.08]  [gnomAD v4.1]  [HPO v24]  [CC-BY-4.0]          |
|                                                                   |
| Optional starter hypothesis / research question                   |
| [ Does median age at onset shift earlier in later generations?  ] |
+-------------------------------------------------------------------+
| [ Cancel ]                            [ Create Draft Analysis -> ]|
+-------------------------------------------------------------------+
```

### 12.2 Stale Dataset Diff Drawer (`Compare v4.1 -> v4.2`)

```text
+--------------------------------------------------------+
| Dataset Version Diff: v4.1 -> v4.2               [ X ] |
+--------------------------------------------------------+
| Pooled Records      : 4,080  ->  4,200   (+120)        |
| Families            :   590  ->    610   (+20)         |
| Epistemic Unknowns  :   612  ->    588   (-24 resolved)|
| Snapshots Changed   : ClinVar 2026.04 -> 2026.08       |
|                       HPO v23.1       -> v24           |
| Licence Change      : None (CC-BY-4.0 unchanged)       |
|                                                        |
| AFFECTED SAVED ANALYSES (2 pinned to v4.1)             |
| 1. an_8803  Consang. loop cluster    [Exploratory]     |
|    Estimated cohort delta: +6 rec (k>=5 OK)            |
|    [ Create v4.2 revision -> ]                         |
| 2. an_8790  Carrier rate by ancestry [Pre-Reg v1.0]    |
|    Estimated cohort delta: +11 rec (k>=5 OK)           |
|    [ Create v4.2 replication -> ]                      |
+--------------------------------------------------------+
| Note: Original v4.1 records & hashes stay immutable.   |
+--------------------------------------------------------+
```

### 12.3 Project Switcher & Multi-Project Isolation Rules
- Each Research project owns its own **pinned dataset defaults**, saved analyses, query-budget quota attribution, and collaborator access list.
- Switching projects resets active `filterTab` to `All`, clears transient selections in the right `ContextDrawer`, and re-evaluates the top-bar `Privacy Meter`.
- Project cards inside the switcher display: Project name, collaborator count, `SYNTHETIC` vs `CONSENTED` badge, active dataset version, and open stale count.

### 12.4 Responsive Breakpoint Matrix (`/research/overview`)

| Breakpoint | KPI Strip | Main Grid | Recent Analyses Table | Alerts & Epistemic Rail |
| :--- | :--- | :--- | :--- | :--- |
| `>= 1280px` | 4 columns | 8 cols left + 4 cols right | Full 5 columns (Title, Type, Data, Status, Hash) | Stacked cleanly beside table |
| `1024px – 1279px` | 4 compact columns | 7 cols left + 5 cols right | Hash column collapses under Status subline | Full visibility |
| `768px – 1023px` | 2 × 2 grid | Single column stack | Horizontal scroll avoided via 2-line card rows | Moves below Recent Analyses |
| `< 768px` | 1–2 col swipe strip | Single column stack | Stacked summary rows | Collapsible accordions |

### 12.5 Sample Overview JSON Payload

```json
{
  "projectId": "proj_brca_meta",
  "projectName": "BRCA-Meta Observatory",
  "activeDatasetVersion": "v4.2",
  "latestDatasetVersion": "v4.2",
  "staleAnalyses": [
    { "id": "an_8803", "pinnedVersion": "v4.1", "title": "Consang. loop cluster" },
    { "id": "an_8790", "pinnedVersion": "v4.1", "title": "Carrier rate by ancestry" }
  ],
  "kpis": {
    "authorizedCohorts": 4,
    "pooledRecordCountDisplay": "4,200",
    "activeAnalysesTotal": 7,
    "preRegisteredCount": 2,
    "exploratoryCount": 5,
    "primarySuppressions7d": 4,
    "complementarySuppressions7d": 2,
    "differencingBlocks7d": 0,
    "queryBudgetUsed": 12,
    "queryBudgetLimit": 20,
    "queryBudgetResetsAtUtc": "2026-12-29T19:00:00Z"
  },
  "epistemicHealth": [
    { "state": "VERIFIED_PRESENT", "countDisplay": "2,604", "pct": 62.0, "suppressed": false },
    { "state": "VERIFIED_ABSENT", "countDisplay": "882", "pct": 21.0, "suppressed": false },
    { "state": "UNKNOWN", "countDisplay": "588", "pct": 14.0, "suppressed": false },
    { "state": "CONFLICTING", "countDisplay": "126", "pct": 3.0, "suppressed": false }
  ],
  "lastVerifiedUtc": "2026-12-29T18:04:12Z"
}
```

### 12.6 API Error Handling Matrix (`/research/overview`)

| Error Code | HTTP | User-Facing Copy | Recovery Action |
| :--- | :---: | :--- | :--- |
| `E_SCOPE_DENIED` | 403 | `"You no longer have access to this project."` | Redirect calmly to `/research/projects` |
| `E_TIMEOUT` | 504 | `"Overview aggregates timed out. Try refreshing."` | `[Retry]` button + preserves cached shell |
| `E_DATASET_MISSING` | 404 | `"Pinned dataset version is unavailable."` | Offer switch to latest authorized version |
| `E_PRIVACY_CHECK_FAIL` | 503 | `"Privacy status temporarily unreachable."` | Privacy Meter fails closed to `BLOCKED` |

### 12.7 Internationalisation (i18n) Key Namespace
- `research.overview.title`, `research.overview.staleBanner`, `research.overview.kpi.cohorts`, `research.overview.kpi.analyses`, `research.overview.kpi.suppressions`, `research.overview.kpi.budget`
- `research.overview.quickStart.cohort`, `research.overview.quickStart.explore`, `research.overview.quickStart.code`, `research.overview.quickStart.plan`
- `research.overview.empty.step1`, `research.overview.empty.step2`, `research.overview.empty.step3`

### 12.8 Performance Budgets & Caching Rules
- **Initial overview payload target:** `< 25 KB` gzipped JSON; TTFB `< 250ms` P95 (backed by materialized dataset summary tables).
- **Stale-while-revalidate:** Cache last overview snapshot in TanStack Query (`staleTime: 30_000ms`), refreshing automatically on SSE `run.completed` or `dataset.updated` notifications.
- **CLS budget:** Strictly `< 0.02` via exact-height KPI and row skeletons.
- **Bundle budget:** Route chunk `< 60 KB` gzipped (no heavy chart library loaded on Overview; Epistemic Health bar is pure semantic HTML/CSS).

### 12.9 Reference React Component Structure (`OverviewPage.tsx`)

```tsx
export function ResearchOverviewPage({ projectId }: { projectId: string }) {
  const [filterTab, setFilterTab] = useState<"all" | "locked" | "exploratory" | "stale">("all");
  const { data, isLoading, error, refetch } = useResearchOverview(projectId);

  if (isLoading) return <OverviewSkeleton />;
  if (error || !data) {
    return (
      <ErrorCard
        code={error?.code ?? "E_TIMEOUT"}
        requestId={error?.requestId ?? "unknown"}
        onRetry={refetch}
      />
    );
  }

  const visibleAnalyses = data.recentAnalyses.filter((row) => {
    if (filterTab === "locked") return row.intentTag === "PRE_REGISTERED";
    if (filterTab === "exploratory") return row.intentTag === "EXPLORATORY";
    if (filterTab === "stale") return row.isStale;
    return true;
  });

  return (
    <main id="main-content" aria-labelledby="overview-heading" className="mx-auto max-w-[1440px] px-5 py-4 flex flex-col gap-4">
      <OverviewHeader projectName={data.projectName} datasetVersion={data.activeDatasetVersion} />
      {data.staleAnalyses.length > 0 && <StaleDriftBanner staleAnalyses={data.staleAnalyses} />}
      <OverviewKpiStrip kpis={data.kpis} />
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
        <section className="lg:col-span-8 flex flex-col gap-4">
          <RecentAnalysesCard rows={visibleAnalyses} tab={filterTab} onTabChange={setFilterTab} />
          <ActivityFeedCard events={data.activityFeed} />
        </section>
        <aside className="lg:col-span-4 flex flex-col gap-4">
          <QuickStartsCard />
          <AlertsCard alerts={data.alerts} />
          <EpistemicHealthCard slices={data.epistemicHealth} />
        </aside>
      </div>
    </main>
  );
}
```

### 12.10 Storybook & Automated E2E Test Matrix

| Scenario | Assertion |
| :--- | :--- |
| `DefaultLoaded` | 4 KPI cards visible, `tabular-nums` applied, zero axe violations |
| `WithStaleDrift` | Amber drift banner renders count `2` and clicking `[Review stale]` switches tab |
| `RunningJobLive` | Inline progress updates from `64% -> 100%` without shifting row height |
| `BrandNewEmptyProject` | 3-step onboarding card renders cleanly with primary `[Browse Catalogue]` CTA |
| `OfflineCached` | Displays `[Offline cache]` badge and disables `[+ New Analysis]` + `[Cancel]` |
| `ApiTimeout504` | Error card exposes `request_id` chip and `[Retry]` recovers cleanly |

---

## 13. QA Acceptance Checklist
- [ ] Stale banner renders accurately when `staleAnalyses.length > 0` and disappears cleanly when 0.
- [ ] Re-running a stale analysis always creates a new revision without overwriting the old hash.
- [ ] All KPI values render with `tabular-nums` and zero bare percentages lacking context.
- [ ] Epistemic Health bar distinctly renders hatched `UNKNOWN` vs hollow `ABSENT`.
- [ ] Keyboard shortcuts `1–4`, `N`, and `B` do not trigger when typing inside an `<input>` or Copilot composer.
- [ ] Empty brand-new project shows guided 3-step onboarding checklist instead of blank table space.
- [ ] Offline fallback preserves cached overview and disables live mutation triggers.
- [ ] `[+ New Analysis]` modal enforces selecting a `k >= 5` cohort and records methodological intent upfront.
- [ ] Stale Diff Drawer never leaks unsuppressed small-cell counts during version delta previews.
- [ ] Zero console warnings or contrast violations across `1280px`, `1024px`, and `768px` viewports.
