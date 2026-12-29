# 03 — App Shell, Navigation & Command Palette (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode & `PATIENT_MEDIATED` Family mode)
> **Scope**: Persistent application chrome, grouped sidebar, family context top bar, ledger version & completeness meters, notification tray, right Context Drawer, Assistant Dock (`Case Copilot`), `Ctrl+K` Command Palette, Family mode mobile shell, and route guards.
> **Ideology**: Instant spatial orientation without clutter—every tool in Care is reachable within two keystrokes, while the patient/family context and version truth stay pinned to your peripheral vision.
> **Backend anchor**: `GET /v1/me`, `GET /v1/families`, `GET /v1/families/{family_id}`, `GET /v1/conversations/search`, `GET /v1/registry`, `GET /v1/health/ready`, `F001`, `F002`, `F005`, `F010`, `F024`, `F099`, `F105`.

---

## 1. Clinician App Shell Anatomy

```text
+-------------------------------------------------------------------------------------------------------------+
| TOP BAR (56px, sticky, glass bg, 1px bottom line)                                                           |
| [≡] [◆ Care] | [Fam: F-042 ▾] [v7] [● Admissible] | [⌕ Search or command...  Ctrl+K] | [SYNTHETIC DATA]     |
|                                                                       [🔔 3] [?] [Dr. M. Nair · Clinician ▾]|
+----------------+--------------------------------------------------------------------+-----------------------+
| SIDEBAR        | [optional slim banner: Degraded mode / Offline / Version outdated] | CONTEXT DRAWER        |
| (248px / 64px) +--------------------------------------------------------------------+ (380px, spring,       |
|                |                                                                    |  collapsible)         |
| WORK           |                                                                    |                       |
| ▸ Today        |                                                                    | Selected: III-1       |
|   Families     |                  MAIN CANVAS (scrollable)                          | Evidence / Provenance |
|   Case chat    |                  max readability; bento grids                      | / Tune / Glossary     |
|   Review queue |                  hairline 1px borders on brand-50                  |                       |
|                |                                                                    |                       |
| FAMILY (F-042) |                                                                    |                       |
|   Overview     |                                                                    |                       |
|   Pedigree     |                                                                    |                       |
|   Ledger       |                                                                    |                       |
|   Insights  [4]|                                                                    |                       |
|   Risk & tests |                                                                    |                       |
|   Versions     |                                                                    |                       |
|   Reports      |                                                                    |                       |
|                |                                                                    |                       |
| ADMIN          +--------------------------------------------------------------------+                       |
|   Audit        | ASSISTANT DOCK — Case Copilot (collapsed 44px bar | expanded panel)|                       |
|   Settings     | [✦ Ask Case Copilot about F-042... (@ person, # gene, /) ] [Ctrl+/]|                       |
+----------------+--------------------------------------------------------------------+-----------------------+
```

### 1.1 Exact Region Dimensions & Glassmorphism Rules
- **Top Bar**: `height: 56px`, `position: sticky; top: 0; z-index: 100`, `background: var(--glass-bg)`, `backdrop-filter: blur(12px) saturate(140%)`, `border-bottom: 1px solid var(--line)`.
- **Sidebar**: Expanded `248px` (`xl`), collapsed icon rail `64px` (`lg` or user toggle `[`), off-canvas drawer (`md`/`sm`). Background `var(--surface)` with `border-inline-end: 1px solid var(--line)`. Zero drop shadow when docked.
- **Main Canvas**: `background: var(--brand-50)`, flex-grow, minimum width `560px` on desktop; scrolls independently (`overscroll-behavior: contain`).
- **Context Drawer** (right): `380px` (`460px` in What-If Tune mode). Collapses to `0px`; opens with `drawerSpring` physics. On `< 1280px` slides over Main Canvas with `--shadow-drawer`.
- **Assistant Dock**: Pinned bottom of Main Canvas (not overlapping Sidebar or Drawer). Three states: **Collapsed bar (`44px`)**, **Docked panel (`340px` height or right-split `420px` width)**, **Full page (`/care/families/:id/chat`)**.

---

## 2. Grouped Sidebar Specification (Clinician Mode)

Items a role cannot access are **absent from the DOM** (never disabled/greyed), mirroring backend authorization to prevent probing.

| Group | Label | Route | Badge / Counter | Shortcut | Role Guard |
| :--- | :--- | :--- | :--- | :-: | :--- |
| **Work** | Today | `/care/today` | Urgent action dot | `G` then `T` | `CLINICIAN` |
| **Work** | Families | `/care/families` | — | `G` then `F` | `CLINICIAN` |
| **Work** | Case chat | `/care/chat` | Active SSE dot | `G` then `C` | `CLINICIAN` |
| **Work** | Review queue | `/care/review` | Pending count pill | `G` then `Q` | `CLINICIAN` |
| **Family** *(shown when family open)* | Overview | `/care/families/:id` | — | `G` then `O` | `CLINICIAN` |
| **Family** | Pedigree studio | `/care/families/:id/pedigree` | — | `G` then `P` | `CLINICIAN` |
| **Family** | Ledger | `/care/families/:id/ledger` | Conflict count (`#D97706`) | `G` then `L` | `CLINICIAN` |
| **Family** | Insights | `/care/families/:id/insights` | Stale dot or new count | `G` then `I` | `CLINICIAN` |
| **Family** | Risk and tests | `/care/families/:id/risk` | `UNRESOLVED` micro-tag | `G` then `R` | `CLINICIAN` |
| **Family** | Timeline & versions | `/care/families/:id/versions` | Active `vN` chip | `G` then `V` | `CLINICIAN` |
| **Family** | Reports & release | `/care/families/:id/reports` | Draft dot | `G` then `E` | `CLINICIAN` |
| **Admin** | Audit & compliance | `/care/audit` | Chain icon (`ok`/`warn`) | `G` then `A` | `CLINICIAN` / Admin |
| **Admin** | Settings | `/care/settings` | — | `G` then `,` | `CLINICIAN` |

### 2.1 Active State Styling
- Left `3px` vertical accent rail in `--portal-accent` (`#1252B8`), radius `0 3px 3px 0`.
- Row background `--portal-soft` (`#EBF3FF`), icon `--brand-700`, label `--brand-900` weight `600`.
- Hover on inactive row: background `#F6F9FE`, ink shifts `#4A5A70 -> #0F1B2D`.
- Collapsed `64px` rail displays crisp `18px` Lucide icons with instant glassmorphic tooltip labels (`delay: 120ms`) and preserves badge dots.

---

## 3. Top Bar Controls & Popovers

### 3.1 Family Context Switcher (`[Fam: F-042 ▾]`)
Opens a glassmorphic dropdown (`320px` wide) listing:
- Active family pinned at top with version `v7`, proband label, completeness status, and open items count.
- **Recent 5 families** switched via keyboard arrows (`↑`/`↓` + `Enter`).
- Quick inline filter input (**label only** — never queries free-text PHI).
- Footer action: `View all families ->` (`/care/families`).

### 3.2 Ledger Version Badge (`[v7]`)
- Mono pill (`JetBrains Mono 12px 600`, tabular): `#EBF3FF` bg + `#C9DEFB` border at latest version.
- When time-travelling to an older version (e.g., `v5 of 7`), shifts to `#FEF3C7` tint with `#D97706` border, clock icon, and text `v5 · Historical` so a clinician never mistakes past truth for current truth.
- Clicking opens/toggles the **Version Scrubber** (detailed in [10_version_scrubber_and_diff_viewer.md](file:///E:/@_Project_Documentations/Chakra/LLM_Forge/UI_Design_Plan/01_GenInherit_Care/10_version_scrubber_and_diff_viewer.md)).

### 3.3 Data Completeness Meter (`[● Admissible]`)
Reflects `F024` (`verify_mvc_admissibility`) live:
- Pass: `●` teal (`#0D9488`) + `Admissible` (text `#0F766E`).
- Gaps: `◐` amber (`#D97706`) + `Needs data: 3` (click opens popover listing missing required slots and `Jump to Ledger` link).
- Blocked: `✕` red (`#DC2626`) + `Blocked: 1` (e.g., cyclic pedigree or critical conflict).

### 3.4 Notification Tray (`[🔔 3]`)
Glassmorphic popover (`360px` wide) grouped by type: *New lab results*, *Stale insights*, *Pending review requests*, *Family questions waiting*. Each item navigates directly to its target route and marks read. Includes `Mark all read` and `Notification rules` link.

### 3.5 Persistent Chrome Pills
- **`SYNTHETIC DATA`**: Always rendered in top bar when `me.feature_flags.synthetic_only === true`. Tooltip clarifies: *"All families and records in this workspace are synthetic demo cases."*
- **User menu (`[Dr. M. Nair · Clinician ▾]`)**: Shows role badge (`Clinician`), MFA verified badge (`MFA active`), quick density toggle (`Compact` / `Comfortable`), `Intended use` link, `Lock screen` (`Ctrl+Alt+L`), and `Sign out`.

---

## 4. `Ctrl+K` Command Palette

```text
+------------------------------------------------------------------------+
|  [⌕]  Jump to family, page, action, or /command...               [Esc] |
+------------------------------------------------------------------------+
|  RECENT FAMILIES                                                       |
|  ▸ [Fam] F-042 · Cardiac pedigree (v7)      Admissible     Open  ↵     |
|    [Fam] F-019 · Consanguineous trio (v4)   Needs data: 2              |
|                                                                        |
|  ACTIONS IN F-042                                                      |
|    [✦] Ask Case Copilot: /hunt skipped-generation evidence             |
|    [◷] Open Version Scrubber (compare v6 → v7)                         |
|    [⊕] Start ingestion (upload VCF / PED / CSV / JSON)                 |
|    [◫] Switch Pedigree overlay → Probability                           |
|    [▤] Preview current report as family                                |
|                                                                        |
|  NAVIGATION                                                            |
|    [→] Today worklist                                          G T     |
|    [→] Review queue (3 pending)                                G Q     |
|    [→] Audit & compliance                                      G A     |
|                                                                        |
|  [↑↓] Navigate   [↵] Run   [Tab] Filter category   [Scoped to Clinician]|
+------------------------------------------------------------------------+
```

### 4.1 Palette Architecture & Rules
- Centered `max-w-[620px]`, anchored `14vh` from top, `z-index: 500`, `border-radius: 14px`, `box-shadow: var(--shadow-palette)`, `background: var(--glass-bg-strong)` + `backdrop-filter: blur(18px)`.
- **Role-scoped indexing**: Queries only local allowed routes + `GET /v1/families` (label/ID search) + `GET /v1/conversations/search` (metadata-token `entities_json` index) + `GET /v1/registry` (role-visible functions). Never leaks PHI or disallowed routes!
- **Fuzzy scoring**: Exact prefix (`+100`) > word boundary (`+60`) > subsequence (`+20`) + recency bonus (`+15`).
- **Actionable slash commands**: Typing `/` switches directly to assistant commands (`/plan`, `/hunt`, `/tune`, `/compare`, `/export`) and routes straight to the expanded Assistant Dock pre-populated.
- **Category tabs** (`Tab` cycles): `All`, `Families`, `Pages`, `Actions`, `Commands`, `Conversations`.

---

## 5. Family Mode Shell (Mobile-First Responsive Variant)

When `role === 'PATIENT_MEDIATED'`, the entire Clinician chrome swaps to a serene, large-text shell (`data-density="family"`, body `17px`, zero admin/ledger/risk routes):

```text
DESKTOP (>= 1024px)                            MOBILE (< 768px)
+-----------------------------------------+    +----------------------------+
| [Logo] GenInherit Family   [A-|A|A+] [?]|    | [◆] Our Family    [A+] [?] |
+----------+------------------------------+    +----------------------------+
| Home     |                              |    |                            |
| Our tree |   Calm, single-column        |    |   Warm large-type cards    |
| What we  |   plain-language content     |    |   (min 48px tap targets)   |
|  know    |   (released blocks only)     |    |                            |
| Questions|                              |    |                            |
| Learn    |                              |    |                            |
| Next     |                              |    +----------------------------+
|  steps   |                              |    | [Home][Tree][Know][Ask][+] |
+----------+------------------------------+    +----------------------------+
```

- **No** `Ctrl+K` palette clutter, **no** `Admissible` / `v7` badges, **no** sidebar counters or staleness warnings.
- Bottom tab bar on mobile (`64px` height + `env(safe-area-inset-bottom)`), active icon in `#1252B8` with pill fill `#EBF3FF`.

---

## 6. Exact CSS / Tailwind Specs

```css
.app-shell {
  display: grid;
  grid-template-rows: var(--topbar-h) 1fr;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr) auto;
  height: 100dvh;
  width: 100vw;
  overflow: hidden;
  background: var(--brand-50);
}
.app-shell[data-sidebar="collapsed"] {
  grid-template-columns: var(--sidebar-w-compact) minmax(0, 1fr) auto;
}
.app-topbar {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding-inline: 14px;
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur-chrome);
  -webkit-backdrop-filter: var(--glass-blur-chrome);
  border-bottom: 1px solid var(--line);
  z-index: 100;
}
.app-sidebar {
  background: var(--surface);
  border-inline-end: 1px solid var(--line);
  overflow-y: auto;
  padding: 12px 8px;
  transition: width var(--dur-base) var(--ease-clinical);
}
.nav-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  height: 36px;
  padding-inline: 10px;
  border-radius: var(--radius-ctrl);
  color: var(--ink-600);
  font-size: 13.5px;
  font-weight: 500;
  transition: background-color var(--dur-fast) var(--ease-clinical),
              color var(--dur-fast) var(--ease-clinical);
}
.nav-item[aria-current="page"] {
  background: var(--portal-soft);
  color: var(--brand-900);
  font-weight: 600;
}
.nav-item[aria-current="page"]::before {
  content: "";
  position: absolute;
  inset-inline-start: -8px;
  top: 6px;
  bottom: 6px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--portal-accent);
}
.cmd-palette-panel {
  width: min(620px, calc(100vw - 32px));
  max-height: min(540px, 72dvh);
  background: var(--glass-bg-strong);
  backdrop-filter: var(--glass-blur-pop);
  border: 1px solid var(--brand-200);
  border-radius: var(--radius-modal);
  box-shadow: var(--shadow-palette);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.assistant-dock-bar {
  height: 44px;
  background: var(--surface);
  border-top: 1px solid var(--line);
  display: flex;
  align-items: center;
  gap: 10px;
  padding-inline: 16px;
}
```

---

## 7. TypeScript Prop & Data Contracts

```ts
export type NavGroupId = 'work' | 'family' | 'admin';

export interface NavItemConfig {
  id: string;
  group: NavGroupId;
  label: string;
  href: string;
  icon: string;
  shortcut?: [string, string];         // e.g. ['g', 'p']
  badgeCount?: number;
  badgeTone?: 'neutral' | 'warn' | 'accent';
  microTag?: 'UNRESOLVED' | 'STALE' | 'DRAFT';
  requiresFamily: boolean;
  allowedRoles: Array<'CLINICIAN' | 'PATIENT_MEDIATED'>;
}

export interface ActiveFamilyContext {
  family_id: string;
  label: string;                       // Non-PHI label e.g. 'F-042'
  current_version: number;
  viewing_version: number;             // Equals current_version unless time-travelling
  admissibility: 'pass' | 'needs_data' | 'blocked';
  missing_slot_count: number;
  open_conflict_count: number;
  stale_insight_count: number;
}

export type CommandCategory = 'all' | 'families' | 'pages' | 'actions' | 'commands' | 'conversations';

export interface CommandItem {
  id: string;
  category: Exclude<CommandCategory, 'all'>;
  title: string;
  subtitle?: string;
  metaRight?: string;                  // Shortcut hint or version pill
  keywords: string[];
  icon: string;
  execute: () => void | Promise<void>;
}

export interface ContextDrawerState {
  isOpen: boolean;
  tab: 'evidence' | 'person' | 'tune' | 'glossary' | 'recipe';
  entityRef: { kind: 'individual' | 'variant' | 'claim' | 'insight'; id: string } | null;
  widthPx: 380 | 460;
}

export interface AppShellProps {
  me: MeResponse;
  activeFamily: ActiveFamilyContext | null;
  degradedMode: boolean;
  isOffline: boolean;
  drawer: ContextDrawerState;
  assistantState: 'collapsed' | 'panel' | 'fullscreen';
  children: React.ReactNode;
}
```

---

## 8. Interaction Flows

### 8.1 Opening a Family From Anywhere
1. User presses `Ctrl+K`, types `042`, hits `Enter`.
2. Palette executes `navigate('/care/families/fam_042')` and closes immediately (zero lag).
3. Top bar updates switcher to `F-042`, displays `v7` + admissibility pill, Sidebar smoothly reveals the **Family** group.
4. `F005` (`resolve_family_context`) + `GET /v1/families/fam_042` hydrate metadata; main canvas shows bento skeleton until ready.

### 8.2 Assistant Dock Expansion (`Ctrl+/`)
- Pressing `Ctrl+/` from **Collapsed (`44px`)** opens the **Side/Bottom Panel** and focuses the `ChipComposer` textarea.
- Selected pedigree person (e.g., `III-1`) automatically attaches as a removable subtle context pill (`Scope: F-042 · v7 · @III-1`).
- Pressing `Ctrl+Shift+/` promotes the thread to full-page `/care/families/:id/chat` without interrupting an active SSE stream.

### 8.3 Context Drawer Auto-Coordination
- Clicking an `EvidenceChip`, pedigree node, or Insight card opens the right **Context Drawer** on the corresponding tab (`evidence` / `person`).
- Clicking the **Tune** button on any prediction switches drawer width to `460px` (`spring`), activates an amber `"Simulation — record unchanged"` header strip, and keeps the chart visible beside it.

---

## 9. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Treatment |
| :--- | :--- |
| **No Family Open** | Top bar switcher reads `Select family...`; `Family` sidebar group stays collapsed; version/admissibility pills hide cleanly until a family is chosen. |
| **Palette Empty Search** | Displays `"No matches for 'xyz'"` with two instant fallbacks: `Open Families directory` and `Ask Case Copilot instead`. |
| **Shell Hydration Loading** | Sidebar renders static nav labels immediately (zero layout jump); family pills show `64px` subtle shimmer ovals. |
| **Route Error / `403 E_POLICY` / `404 E_SCOPE`** | Inside Main Canvas (keeping chrome intact!), shows calm centered card: `"This family isn't accessible with your current role."` + `Back to Today` + copyable `request_id`. |
| **Offline Mode** | Slim `#FEF3C7` banner directly under Top Bar: `"Offline — viewing cached screen. Live queries, runs, and commits paused."` Command Palette disables API actions and marks them `(offline)`. |
| **Degraded Model Mode** | Slim `#EBF3FF`/`#FEF3C7` banner when `/v1/health/ready` reports `degraded`: `"Deterministic mode: calculations are available, narrative explanations are limited."` |
| **Reduced Motion** | Sidebar collapses instantaneously, drawers appear without horizontal slide, palette fades in `0ms`, tooltips render without bounce. |

---

## 10. Keyboard Shortcuts

| Shortcut | Action | Notes |
| :--- | :--- | :--- |
| `Ctrl+K` / `Cmd+K` | Open/close Command Palette | Global; traps focus inside palette |
| `Ctrl+/` / `Cmd+/` | Toggle Assistant Dock (`Case Copilot`) | Preserves active run stream |
| `Ctrl+Shift+/` | Toggle full-page Case Chat | Seamless hand-off |
| `Ctrl+B` | Toggle Sidebar expanded ↔ `64px` rail | Persists per user |
| `Ctrl+Alt+L` | Lock Care screen immediately | Covers screen with opaque privacy veil |
| `Alt+]` | Toggle right Context Drawer | Restores last active tab |
| `G` then `T / F / C / Q` | Go to Today / Families / Case chat / Review queue | Ignored when typing inside inputs |
| `G` then `O / P / L / I / R / V / E` | Go to Overview / Pedigree / Ledger / Insights / Risk / Versions / Reports | Only active when a family is open |
| `Escape` | Close topmost overlay (Palette → Popover → Drawer) | Strictly layered stack |

---

## 11. WCAG 2.2 AA Rules

- **Skip link**: First focusable DOM element is visually hidden `"Skip to main content"` (`<a href="#main-canvas">`), revealed cleanly at top-left on focus with `var(--focus-ring)`.
- **Landmarks**: Semantic `<header>`, `<nav aria-label="Care navigation">`, `<main id="main-canvas">`, `<aside aria-label="Context inspector">`, and `<section aria-label="Case Copilot assistant">`.
- **Active nav**: Sets `aria-current="page"` on the matching route link.
- **Command Palette ARIA**: Uses `role="dialog" aria-modal="true" aria-label="Command palette"`, input has `role="combobox" aria-expanded="true" aria-controls="cmd-list" aria-activedescendant="..."`, options use `role="option"`.
- **Badge announcements**: Unread counts append screen-reader context (`"Insights, 4 new findings"` rather than just `"Insights 4"`).
- **Focus restoration**: Closing the palette, notification tray, or drawer returns focus cleanly to the exact triggering button.

---

## 12. Backend API & Function Mappings

| Shell Element | Endpoint / Event | F-Number / Contract |
| :--- | :--- | :--- |
| Session identity, role, feature flags | `GET /v1/me` | `F001`, `F002`, `F010` |
| Family switcher list | `GET /v1/families` | `F005` (`resolve_family_context`), `F099` |
| Admissibility pill & family version | `GET /v1/families/{family_id}` | `F024` (`verify_mvc_admissibility`) |
| Command Palette conversation search | `GET /v1/conversations/search?q=` | Metadata-token index (`entities_json`), zero PHI leak |
| Command Palette visible tools/functions | `GET /v1/registry` | Role-filtered `RegistryEntryOut` list |
| Degraded mode banner | `GET /v1/health/ready` | Reports `healthy` / `degraded` + knowledge snapshot ID |
| Navigation & sensitive view audit | Middleware / server routes | `F105` (`audit_logger`) |
| Route-level guard fallback | `401`/`403`/`404` RFC 9457 | `E_AUTH`, `E_POLICY`, `E_SCOPE` |

---

## 13. Anti-Patterns to Avoid

1. **NO disabling unauthorized menu items**: Remove disallowed routes completely from the DOM—never tease Clinician/Admin tools to Family users.
2. **NO global free-text PHI search in the Command Palette**: Search family labels, IDs, routes, and metadata tokens only.
3. **NO interrupting active SSE runs on route navigation**: Keep the run stream anchored inside a top-level shell provider so switching from Overview to Pedigree never drops a live answer.
4. **NO unlabelled icon-only sidebar rails**: Every collapsed rail icon requires a fast accessible tooltip and `aria-label`.
5. **NO ambiguous historical version browsing**: When viewing `v5` instead of latest `v7`, never leave the top bar badge plain blue—highlight it unmistakably as `v5 · Historical`.
6. **NO overlapping fixed widgets**: Keep Assistant Dock, Context Drawer, and Pedigree Canvas inside explicit CSS Grid / flex tracks so buttons are never obscured.
7. **NO stealing single-key shortcuts inside inputs**: Guard `G+*` chords against `<input>`, `<textarea>`, and `[contenteditable]`.
8. **NO mixing Family mode chrome with Clinician chrome**: Family mode is a separate serene shell—never render technical badges like `Admissible` or `v7` to invited relatives.
9. **NO double scrollbars**: Only the Sidebar, Main Canvas, and Context Drawer scroll internally; `body` itself locks to `100dvh`.
10. **NO forgetting `SYNTHETIC DATA`**: Until a validated clinical deployment flips the backend flag off, keep the pill visible on every shell header.

---

## 14. Responsive Shell State Matrix & Notification Drawer Wireframe

### 14.1 Multi-Viewport Shell Behaviour

| Viewport | Sidebar | Top Bar Search | Context Drawer | Assistant Dock |
| :--- | :--- | :--- | :--- | :--- |
| `>= 1440px` (`xl`) | Docked `248px` | Expanded pill (`320px`) | Docked `380px` | Bottom `44px` bar / `340px` split |
| `1024–1439px` (`lg`) | Collapsed `64px` rail | Compact pill (`220px`) | Overlay slide-over (`380px`) | Bottom `44px` bar / `300px` split |
| `768–1023px` (`md`) | Off-canvas drawer | Search icon (`Ctrl+K`) | Overlay sheet (`420px`) | Bottom modal sheet (`70dvh`) |
| `< 768px` (`sm`) | Clinician sheet / Family bottom tab bar | Icon button | Full-screen sheet | Full-screen chat route |

### 14.2 Notification Tray Popover Wireframe (`360px`, Glassmorphic)

```text
+-------------------------------------------------------+
| Notifications · 3 unread            [Mark all read]   |
|-------------------------------------------------------|
| NEW RESULTS                                           |
| ● F-018 · II-2 Sanger result committed (v11)   2h ago |
|   Verified absent · c.884G>A                          |
|-------------------------------------------------------|
| STALE INSIGHTS                                        |
| ◐ F-042 · Ledger moved v6 → v7 (4 stale)       14m ago|
|   P02 skipped gen, P13 conflict flagged               |
|-------------------------------------------------------|
| FAMILY QUESTIONS                                      |
| ✉ F-042 · 1 question waiting for care team     5h ago |
|-------------------------------------------------------|
| [Notification preferences ->]                         |
+-------------------------------------------------------+
```

### 14.3 Command Palette Scoring & Ranking Pseudocode

```ts
export function scoreCommandItem(item: CommandItem, rawQuery: string, recencyRank: number): number {
  const q = rawQuery.trim().toLowerCase();
  if (!q) return item.category === 'families' ? 100 - recencyRank : 50 - recencyRank;
  const title = item.title.toLowerCase();
  if (q.startsWith('/') && item.category === 'commands') {
    return title.startsWith(q) ? 140 : 20;
  }
  if (title.startsWith(q)) return 120;
  if (title.split(/\s+/).some((w) => w.startsWith(q))) return 80;
  if (item.keywords.some((k) => k.toLowerCase().includes(q))) return 60;
  if (title.includes(q)) return 40;
  return 0;
}
```

### 14.4 Production QA & Shell Acceptance Checklist
- [ ] Verify pressing `Ctrl+K` from any route opens Command Palette in `< 50ms` and traps `Tab` focus cleanly.
- [ ] Verify clicking `Lock screen` (`Ctrl+Alt+L`) immediately hides sidebar, canvas, and active drawer behind the opaque privacy veil.
- [ ] Verify active `Case Copilot` SSE run survives navigation from `/care/families/fam_042` to `/care/families/fam_042/pedigree` without restarting or dropping sequence events.
- [ ] Verify Family mode (`role === 'PATIENT_MEDIATED'`) renders **zero** Clinician nav items, zero `F-number` references, and zero `Ctrl+K` developer shortcuts.
- [ ] Verify `G` then `P` chord does **not** trigger navigation while typing `"go pedigree"` inside `ChipComposer` or any text input.
- [ ] Verify `body` reports zero vertical scrollbar (`document.documentElement.scrollHeight === window.innerHeight`) across desktop viewports.
- [ ] Verify collapsed `64px` sidebar icons expose tooltips on both hover and keyboard `:focus-visible`.
- [ ] Verify historical `v5 · Historical` top bar pill switches cleanly back to `#EBF3FF` `v7` on `Jump to latest`.

