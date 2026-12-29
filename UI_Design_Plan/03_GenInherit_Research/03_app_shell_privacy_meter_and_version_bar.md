# 03 — App Shell, Privacy Meter, and Version Bar

```text
====================================================================================================
 DOCUMENT  : 03_app_shell_privacy_meter_and_version_bar.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTES    : Persistent chrome across all /research/* routes
 DENSITY   : Compact default (52px top bar, 36px version bar, 236px sidebar, 360px context drawer)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Shell Anatomy

The Research shell turns abstract governance rules—**dataset snapshot pinning, licence attribution, synthetic-vs-consented status, and real-time privacy protection**—into calm, tangible chrome that stays visible without stealing canvas space.

```text
+==================================================================================================+
| TOP BAR (52px, bg #FFFFFF, border-b #DCE5F1)                                                     |
| [≡] [GI] RESEARCH | [Project: BRCA-Meta v] | [Search / Cmd  Ctrl+K] | [Privacy Meter] [SYN] [🔔] [U] |
+--------------------------------------------------------------------------------------------------+
| VERSION & LICENCE BAR (36px, bg #F2F7FE, border-b #DCE5F1)                                       |
| [Dataset: syn_cohort_v4.2 v]  [Snapshot: clinvar-2026.08 | gnomad-4.1]  [CC-BY-4.0]  [● Locked]  |
+--------------+--------------------------------------------------------------+--------------------+
| SIDEBAR      | MAIN CANVAS (bg #F2F7FE outer / #FFFFFF cards, scroll Y)     | CONTEXT DRAWER     |
| (236px,      |                                                              | (360px, optional)  |
| collapses to |   Page header + content + ChartFrames + tables               |                    |
| 56px icons)  |                                                              | Tabs:              |
|              |                                                              |  [Recipe]          |
| DISCOVER     |                                                              |  [Privacy Log]     |
|  Overview    |                                                              |  [Glossary]        |
|  Catalogue   |                                                              |                    |
|  Knowledge   |                                                              | Pin SHA-256,       |
| ANALYSE      |                                                              | suppressed cells,  |
|  Cohorts     |                                                              | epistemic legend   |
|  Explore     |                                                              |                    |
|  Patterns    |--------------------------------------------------------------|                    |
|  Analyses    | ASSISTANT DOCK (44px collapsed bar; Ctrl+/ expands panel)    |                    |
| BUILD        | [>_ Research Copilot]  Ask, /plan, /hunt, /tune, /run...     | [Open full page]   |
|  Code studio |--------------------------------------------------------------+--------------------+
| EVALUATE     |
|  Model lab   |
| SHARE        |
|  Reports     |
| GOVERN       |
|  Access/Priv |
| ME           |
|  API/Tokens  |
|  Settings    |
+--------------+
```

### 1.1 Responsive Breakpoints

| Viewport Width | Sidebar | Context Drawer | Version Bar | Privacy Meter |
| :--- | :--- | :--- | :--- | :--- |
| `>= 1440px` (Wide) | Expanded (`236px`) | Docked side-by-side (`360px`) | Single row, full labels | Full pill + cell stats |
| `1024px – 1439px` (Laptop) | Expanded or collapsed (`56px`) | Overlay slide-over (`360px`) | Single row, compact snapshot chips | Full pill (`Privacy: Safe`) |
| `768px – 1023px` (Tablet) | Collapsible drawer | Full-height overlay sheet | Two compact wrapped lines | Icon + status dot + label |
| `< 768px` (Small / Review) | Off-canvas menu sheet | Bottom sheet | Horizontal scroll strip | Compact pill + tap popover |

---

## 2. Sidebar Navigation Specification

Menu items the user's server role cannot access are **absent** (never disabled) to avoid probing or teasing. Active item uses a `3px` left border bar in `#2D3A8C`, `#EEF0FC` fill, and `#2D3A8C` medium text.

| Group | Nav Label | Route | Icon | Badge / Counter Behavior |
| :--- | :--- | :--- | :--- | :--- |
| **Discover** | Overview | `/research/overview` | `LayoutDashboard` | Dot if stale analysis detected |
| **Discover** | Data catalogue | `/research/catalogue` | `Database` | None |
| **Discover** | Knowledge explorer | `/research/knowledge` | `BookOpen` | Amber dot if new snapshot release |
| **Analyse** | Cohort builder | `/research/cohorts` | `Filter` | Active cohort count pill |
| **Analyse** | Explore | `/research/explore` | `BarChart3` | None |
| **Analyse** | Pattern observatory | `/research/patterns` | `Sparkles` | Subtle `Exp` micro-tag |
| **Analyse** | Analyses | `/research/analyses` | `FlaskConical` | Count of running jobs |
| **Build** | Code studio | `/research/code` | `Terminal` | Running kernel dot (`#0D9488`) |
| **Evaluate** | Model lab | `/research/models` | `Gauge` | None |
| **Share** | Reports & exports | `/research/reports` | `FileOutput` | Draft bundle count |
| **Govern** | Access & privacy | `/research/access` | `ShieldCheck` | Amber badge on pending requests |
| **Me** | API & tokens | `/research/api` | `KeyRound` | None |
| **Me** | Settings | `/research/settings` | `Settings` | None |

---

## 3. Tangible Privacy Meter (Top Bar Signature Element)

The **Privacy Meter** is live, stateful, and clickable. It calculates its reading strictly from the active view's server-computed `PooledTable` metadata, cohort narrowing ratio, and query privacy-budget telemetry.

```text
STATE 1: SAFE (Teal #0D9488)
+-----------------------------------------+
| [ShieldCheck] Privacy: SAFE   k >= 5    |
+-----------------------------------------+

STATE 2: CAUTION (Amber #D97706 — small cells suppressed OR complementary mask applied)
+-----------------------------------------+
| [AlertTriangle] Privacy: 3 MASKED (k<5) |
+-----------------------------------------+

STATE 3: BLOCKED (Red #DC2626 — differencing risk or narrow cohort budget hit)
+-----------------------------------------+
| [Ban] Privacy: BLOCKED  Diff. risk      |
+-----------------------------------------+
```

### 3.1 Privacy Meter Popover Breakdown (on click or `Alt+P`)

```text
+-------------------------------------------------------------------+
| PRIVACY METER — CURRENT VIEW                       [k>=5 Policy]  |
| Status: [!] CAUTION — Small-cell suppression active               |
+-------------------------------------------------------------------+
| Min Cell Threshold    : k = 5 (server-enforced, read-only)        |
| Primary Suppressed    : 2 bins (<5 records hidden)                |
| Complementary Masked  : 1 bin (prevents subtraction from total)   |
| Active Cohort Size    : 142 records (18% of syn_cohort_v4.2)      |
| Differencing Check    : [● PASS] No singleton overlap with prev.  |
| Session Query Budget  : [■■■■■■□□□□]  12 / 20 narrow queries/hr   |
+-------------------------------------------------------------------+
| [ View suppression log -> ]        [ Learn about k-anonymity ]    |
+-------------------------------------------------------------------+
```

---

## 4. Dataset Version & Licence Bar (`36px` Sticky Strip)

Every number on screen is `"as of"` an immutable dataset version and pinned knowledge snapshots. Switching the dataset version reloads the current route's data and displays a calm diff banner if an active analysis was run on an older version.

```text
+--------------------------------------------------------------------------------------------------+
| [DB] syn_cohort_v4.2 (as of 2026-11-12) v  |  Snapshots: ClinVar 2026.08 · gnomAD v4.1 · HPO v24 |
|                                            |  Licence: [CC-BY-4.0]  [SYNTHETIC]  [Compare v4.1]  |
+--------------------------------------------------------------------------------------------------+
```

- **Drift warning inline state:** If an open saved analysis references `syn_cohort_v4.1` while the selector is on `syn_cohort_v4.2`, the bar highlights with a `2px` bottom border in `#D97706` and renders `[!] Viewing stale snapshot (v4.1) — [Compare diff] [Re-run on v4.2]`.
- **Licence pill click:** Opens a compact attribution popover containing exact citation BibTeX, commercial-use restriction summary, and `Cross-checking licences` verification timestamp.
- **Persistent `SYNTHETIC DATA` pill:** Shown in the top bar (and echoed in the version bar) on all demo/synthetic datasets with crisp outline styling (`bg-[#EEF0FC] text-[#2D3A8C] border border-[#A5B4FC]`). Consented de-identified cohorts replace it with `[DE-IDENTIFIED CONSENTED]` in `#0F5E57` on `#F0FDFA`.

---

## 5. Exact CSS & Tailwind Layout Specs

```css
.gi-research-shell {
  display: grid;
  grid-template-rows: var(--topbar-height) var(--versionbar-height) 1fr;
  grid-template-columns: var(--sidebar-width) minmax(0, 1fr) var(--drawer-width);
  grid-template-areas:
    "topbar     topbar      topbar"
    "versionbar versionbar  versionbar"
    "sidebar    main        drawer";
  height: 100dvh;
  overflow: hidden;
  background: var(--brand-50);
  color: var(--ink-900);
}

.gi-research-shell[data-sidebar="collapsed"] {
  --sidebar-width: var(--sidebar-collapsed);
}

.gi-research-shell[data-drawer="closed"] {
  --drawer-width: 0px;
}

.gi-topbar {
  grid-area: topbar;
  display: flex;
  align-items: center;
  gap: 12px;
  padding-inline: 12px;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
  z-index: 30;
}

.gi-versionbar {
  grid-area: versionbar;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-inline: 16px;
  background: var(--brand-50);
  border-bottom: 1px solid var(--line);
  font-size: var(--text-xs);
  z-index: 25;
}

.gi-privacy-meter[data-level="SAFE"] {
  background: var(--status-ok-soft);
  border: 1px solid #99F6E4;
  color: var(--status-ok-ink);
}

.gi-privacy-meter[data-level="CAUTION"] {
  background: var(--status-warn-soft);
  border: 1px solid #FCD34D;
  color: var(--status-warn-ink);
}

.gi-privacy-meter[data-level="BLOCKED"] {
  background: var(--status-danger-soft);
  border: 1px solid #FECACA;
  color: var(--status-danger-ink);
}
```

---

## 6. TypeScript Shell & Context Contracts

```ts
export type PrivacyLevel = "SAFE" | "CAUTION" | "BLOCKED";
export type DataClassification = "SYNTHETIC" | "CONSENTED_DEIDENTIFIED";

export interface PrivacyMeterReading {
  level: PrivacyLevel;
  minCellK: number;                     // Always >= 5
  primarySuppressedCount: number;
  complementarySuppressedCount: number;
  cohortCountDisplay: string;           // e.g. "142" or "<5"
  cohortFractionPct: number | null;     // null if suppressed
  differencingStatus: "PASS" | "WARN" | "BLOCKED";
  differencingReason?: string;
  queryBudgetUsed: number;
  queryBudgetLimit: number;
  lastCheckedUtc: string;
}

export interface DatasetVersionPin {
  datasetId: string;
  datasetName: string;
  version: string;                      // e.g. "v4.2"
  releasedAtUtc: string;
  classification: DataClassification;
  licenceCode: string;                  // e.g. "CC-BY-4.0", "DUO:0000007"
  licenceSummary: string;
  sha256Prefix: string;                 // 8-char preview
  snapshots: Array<{
    source: "ClinVar" | "gnomAD" | "HPO" | "OMIM" | "ClinGen";
    snapshotId: string;
    licenceCode: string;
  }>;
  latestAvailableVersion?: string;
}

export interface ResearchShellState {
  activeProjectId: string;
  activeProjectName: string;
  datasetPin: DatasetVersionPin;
  privacyReading: PrivacyMeterReading;
  sidebarCollapsed: boolean;
  contextDrawerOpen: boolean;
  contextDrawerTab: "recipe" | "privacy" | "glossary";
  assistantDockMode: "collapsed" | "panel" | "fullpage";
  commandPaletteOpen: boolean;
  degradedMode: boolean;                // Deterministic mode if narrator/LLM down
  offline: boolean;
  unreadNotifications: number;
}
```

---

## 7. Interaction Flows

### 7.1 Switching Dataset Version Mid-Work
1. User clicks version pill in Version Bar (`syn_cohort_v4.2`) or presses `Alt+V`.
2. Dropdown shows all authorized versions with release date, `SYNTHETIC`/`CONSENTED` tag, licence badge, and delta summary (`+120 synthetic families`).
3. Selecting `v4.1` triggers `router.replace` updating query param `?dv=v4.1`, refreshes active view's server aggregates, and updates the Privacy Meter immediately.
4. Any unsaved Cohort Builder filter predicates remain intact; live counts recompute against `v4.1`.

### 7.2 Global Search & Command Palette (`Ctrl+K`)
- Strictly scoped to the `RESEARCHER` role and active `cohort_scopes` (zero individual names or clinical MRNs indexed).
- Supports jumping to pages (`Go to Cohort builder`), switching datasets (`Dataset: syn_cohort_v4.2`), inspecting functions (`Fn: f080_cohort_statistics`), and invoking Research Copilot slash verbs (`/plan`, `/hunt`, `/tune`, `/run`).

### 7.3 Degraded Deterministic Mode Banner
If the narrator/LLM endpoint is unavailable while the deterministic biology engine and backend remain healthy, a slim non-blocking bar appears directly under the Version Bar:
> `[Info] Deterministic mode: cohort calculations, k<5 suppression, and charts are available; narrative explanations are limited.`

### 7.4 Assistant Dock (`Ctrl+/`)
- **Collapsed (`44px`):** Slim bottom prompt bar inside main canvas (`"Ask Research Copilot, or type /plan, /hunt, /tune, /run…"`).
- **Panel:** Slides up/right at `420px` beside the canvas so the user keeps charts and tables visible.
- **Full page:** Navigates to `/research/analyses?view=assistant` for long multi-step planning sessions.

### 7.5 Command Palette Wireframe (`Ctrl+K`)

```text
+------------------------------------------------------------------------+
| [Search icon] Type a route, dataset, function, or /command...   [Esc]  |
+------------------------------------------------------------------------+
| QUICK VERBS (Research Copilot)                                         |
|   /plan    Draft an analysis plan before execution                     |
|   /hunt    Scan cohort detectors (labeled Exploratory + FDR)           |
|   /tune    Sweep penetrance or threshold assumptions                   |
|   /run     Execute sandboxed Python cell on current aggregate          |
|                                                                        |
| DATASETS & VERSIONS (scoped to your cohort_scopes)                     |
|   syn_cohort_v4.2   [Current]   SYNTHETIC   CC-BY-4.0   4,200 rec      |
|   syn_cohort_v4.1   [Previous]  SYNTHETIC   CC-BY-4.0   4,080 rec      |
|                                                                        |
| PAGES & FUNCTIONS                                                      |
|   Cohort Builder          /research/cohorts                  [G -> C]  |
|   Explore Studio          /research/explore                  [G -> E]  |
|   f079_cohort_filter      SEARCH    "Scoping cohort"                   |
|   f080_cohort_statistics  COMPUTE   "Checking k-anonymity"             |
+------------------------------------------------------------------------+
| ↑↓ Navigate   ↵ Select   Tab Filter group   (No individual IDs indexed)|
+------------------------------------------------------------------------+
```

### 7.6 Right Context Drawer (`360px`) — Three Persistent Tabs

```text
+------------------------------------------+
| [Recipe]   [Privacy Log]   [Glossary]  X |
+------------------------------------------+
| SELECTED ELEMENT: Onset by Gen (Chart)   |
| Hash: sha256:9d4a2e18… [Copy]            |
| Dataset: syn_cohort_v4.2                 |
| Snapshots: clinvar-2026.08, gnomad-4.1   |
| Function: f080_cohort_statistics         |
| Suppression: 2 primary, 1 comp. (k=5)    |
| Seed: 42   |   Engine: bie-1.4.0         |
|                                          |
| [ View full RecipeCard ]  [ Copy JSON ]  |
+------------------------------------------+
```

- **Recipe tab:** Shows the active element's `sha256` hash, snapshot tuple, seed, function ID, and one-click JSON/YAML export.
- **Privacy Log tab:** Chronological list of suppressed cells encountered during the current view session (`bin_label`, `reason: primary_k<5 | complementary`, `policy: min_cell=5`).
- **Glossary tab:** Concise quantitative definitions (FDR Benjamini-Hochberg, Wilson score CI, Kaplan-Meier censoring, epistemic Unknown vs Absent, complementary suppression).

### 7.7 Top Bar Notification Popover & User Menu

```text
NOTIFICATIONS POPOVER (bell icon)
+--------------------------------------------------+
| Notifications                    [Mark all read] |
+--------------------------------------------------+
| [!] Dataset updated to syn_cohort_v4.2           |
|     2 saved analyses pinned to v4.1 may be stale |
|     [Compare diff]               12 min ago      |
| [●] Snapshot released: ClinVar 2026.08           |
|     [Inspect in Knowledge]       3 hours ago     |
| [✓] Reproducibility check passed: an_8812        |
|     Hash match confirmed         Yesterday       |
+--------------------------------------------------+

USER MENU
+------------------------------------+
| Dr. A. Nair                        |
| [Role badge: RESEARCHER]           |
| Scope: syn_cohort, lit_curated     |
+------------------------------------+
| [ ] Compact density (14px / 32px)  |
| [ ] Comfortable density            |
| API & tokens        (/research/api)|
| Access & privacy    (/research/acc)|
| Privacy Pledge v2026.1             |
| Sign out                           |
+------------------------------------+
```

### 7.8 Shell Layout & Privacy State Transition Rules

| Trigger | Shell Effect | Live Region Announcement |
| :--- | :--- | :--- |
| Filter narrows any bin to `1..4` | Privacy Meter morphs `SAFE -> CAUTION`; pill reads `N MASKED (k<5)` | Polite: `"Privacy meter caution: N bins suppressed below k equals 5."` |
| Differencing attack detected | Privacy Meter morphs `-> BLOCKED`; export/save buttons disable | Assertive: `"Privacy meter blocked: query creates differencing risk."` |
| Dataset version changed | Main canvas shows thin indigo reload strip; URL updates `?dv=` | Polite: `"Dataset version switched to syn_cohort_v4.1."` |
| Narrator health drops | Slim amber bar under Version Bar; deterministic engine stays up | Polite: `"Deterministic mode active. Narrative explanations limited."` |
| Context drawer opened via click | Focus moves cleanly to drawer close button or heading | None (focus change announces title) |

### 7.9 Context Drawer & Sidebar Visual Spec (Tailwind v4)

```tsx
export function ShellFrameClasses() {
  return {
    sidebar:
      "grid-area-[sidebar] bg-surface border-r border-line flex flex-col overflow-y-auto select-none",
    navGroupLabel:
      "px-3 pt-4 pb-1 text-[11px] font-semibold tracking-[0.06em] uppercase text-ink-600",
    navItemBase:
      "mx-2 px-2.5 h-8 rounded-[6px] flex items-center gap-2.5 text-[14px] text-ink-600 hover:bg-brand-50 hover:text-ink-900 transition-colors duration-[120ms]",
    navItemActive:
      "bg-portal-soft text-portal-accent font-medium relative before:absolute before:left-[-8px] before:top-1 before:bottom-1 before:w-[3px] before:rounded-r before:bg-portal-accent",
    syntheticPill:
      "inline-flex items-center gap-1.5 h-6 px-2 rounded-full text-[11px] font-semibold tracking-wide bg-portal-soft text-portal-accent border border-[#A5B4FC]",
    consentedPill:
      "inline-flex items-center gap-1.5 h-6 px-2 rounded-full text-[11px] font-semibold tracking-wide bg-[#F0FDFA] text-[#0F5E57] border border-[#99F6E4]",
    drawer:
      "bg-surface border-l border-line flex flex-col h-full overflow-hidden",
  };
}
```

### 7.10 Canonical Privacy Status API Payload

```json
{
  "level": "CAUTION",
  "minCellK": 5,
  "primarySuppressedCount": 2,
  "complementarySuppressedCount": 1,
  "cohortCountDisplay": "142",
  "cohortFractionPct": 18.4,
  "differencingStatus": "PASS",
  "queryBudgetUsed": 12,
  "queryBudgetLimit": 20,
  "lastCheckedUtc": "2026-12-29T18:10:42Z",
  "suppressedBins": [
    { "label": "Gen4 (affected)", "display": "<5", "complementary": false },
    { "label": "Ancestry: OCE", "display": "<5", "complementary": false },
    { "label": "Ancestry: AMR", "display": "<5", "complementary": true }
  ]
}
```

---

## 8. States: Loading, Empty, Error, Offline, Reduced Motion

| State | Shell Behavior |
| :--- | :--- |
| **Initial Hydration** | Sidebar and top bar render immediately with skeleton pills for Project, Version, and Privacy Meter (`bg-[#E6EEF8]`). |
| **No Active Project** | Center empty canvas card guides user to create or join a Research project; sidebar disables project-scoped links gracefully. |
| **Context Drawer Empty** | `"Select any number, chart, or badge to inspect its recipe, hash, and suppression rule."` |
| **Privacy Meter Fetch Error** | **Fail closed!** Privacy Meter defaults to `BLOCKED` (`"Verification unavailable"`) and masks dynamic export controls until server check recovers. |
| **Offline** | Top bar adds crisp amber strip `"Offline — read-only cached view; queries & assistant paused."` Assistant composer disables cleanly. |
| **Reduced Motion** | Drawer/sidebar open instantaneously (`0ms`); Privacy Meter state shifts without pulsing halo. |

---

## 9. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+K` | Open global Command Palette |
| `Ctrl+/` | Cycle Assistant Dock (`collapsed` <-> `panel`) |
| `Ctrl+B` | Toggle Sidebar collapse (`236px` <-> `56px`) |
| `Alt+P` | Open Privacy Meter breakdown popover |
| `Alt+V` | Open Dataset Version selector |
| `Alt+R` | Toggle right Context Drawer (`Recipe` tab) |
| `G` then `O` / `C` / `E` / `P` / `A` | Jump to Overview / Cohorts / Explore / Patterns / Analyses |

---

## 10. WCAG 2.2 AA Accessibility Rules
- Landmark regions explicitly set: `<header role="banner">`, `<nav aria-label="Research primary">`, `<div role="region" aria-label="Dataset version and licence">`, `<main id="main-content" tabindex="-1">`, `<aside aria-label="Context inspector">`.
- Include a visually hidden **"Skip to main content"** link as the first tab stop.
- Privacy Meter announces transitions (`SAFE` -> `CAUTION` -> `BLOCKED`) via `aria-live="polite"` (or `assertive` only when transitioning to `BLOCKED`).
- Sidebar icon-only collapsed mode keeps `aria-label` and keyboard-focusable tooltip titles on every link.
- Notification bell exposes unread count in accessible name (`"Notifications, 2 unread"`).

---

## 11. Backend API & New Research-Service Mappings

| Shell Feature | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| Caller role & cohort scopes | `GET /me` | Existing (`app/api/routers/auth.py`) |
| Registry for Command Palette `Fn:` search | `GET /registry` | Existing (`app/api/routers/auth.py`) |
| Degraded narrator flag | `feature_flags.narrator_enabled` from `GET /me` | Existing |
| Projects list & switcher | `GET /research/projects` | **NEW** research-service |
| Dataset version & snapshot metadata | `GET /research/datasets/:id/versions` | **NEW** research-service |
| Live Privacy Meter telemetry | `GET /research/privacy/status?route=...&cohort_id=...` | **NEW** research-service |
| Notifications feed (stale analyses, releases) | `GET /research/notifications` | **NEW** research-service |

---

## 12. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Violates Observatory Design | Required Alternative |
| :--- | :--- | :--- |
| Displaying a Privacy Meter that fails open to `SAFE` | Could reassure a researcher when suppression checks timed out | Always fail closed to `BLOCKED` on check failure |
| Hiding the dataset version behind a Settings menu | Breaks reproducibility—screenshots lose their `"as of"` context | Keep the 36px Version & Licence Bar visible on every page |
| Showing Care/Learn navigation items greyed out | Leaks unauthorized surfaces and encourages probing | Omit unauthorized links completely |
| Auto-playing blinking alerts on `CAUTION` | Fatigues researchers doing prolonged cohort exploration | Calm static amber badge + concise tooltip count |
| Letting Command Palette search individual IDs | Violates "no individual is ever visible" | Index only pages, projects, datasets, cohorts, functions, analyses |
| Allowing Assistant Dock to cover the Privacy Meter | Hides safety state during automated runs | Never overlay the top bar or version bar |

---

## 13. QA Acceptance Checklist
- [ ] Skip-to-main link focuses `<main>` cleanly on first `Tab`.
- [ ] Privacy Meter transitions correctly through `SAFE`, `CAUTION`, and `BLOCKED` and fails closed on API error.
- [ ] Dataset version bar always reflects active `?dv=` param and warns when open analysis is on an older version.
- [ ] `SYNTHETIC DATA` pill persists whenever active dataset classification is `SYNTHETIC`.
- [ ] All shortcuts (`Ctrl+K`, `Ctrl+/`, `Ctrl+B`, `Alt+P`, `Alt+V`, `Alt+R`) work without colliding with text input typing.
- [ ] Collapsed sidebar icons show accessible labels on hover AND keyboard focus.
- [ ] Layout renders cleanly with zero horizontal scrollbar down to `1024px` wide.
- [ ] Command Palette (`Ctrl+K`) never indexes individual names, MRNs, or unsuppressed cell counts.
- [ ] Notification bell announces unread count in `aria-label` and opens/closes cleanly with `Esc`.
- [ ] Context drawer retains selected element provenance when switching between `Recipe`, `Privacy Log`, and `Glossary` tabs.
