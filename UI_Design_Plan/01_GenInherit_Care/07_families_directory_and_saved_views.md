# 07 — Families Directory & Saved Views (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode)
> **Route**: `/care/families`
> **Scope**: Fast, label-safe clinical directory table with saved smart views (chips), multi-facet filtering (completeness, open flags, epistemic unknowns, last activity, version state), sort controls, bulk/row actions (`Open`, `Ask Copilot`, `Start ingestion`), density toggle, pagination, and strict non-PHI global search guarantees.
> **Ideology**: *"Find the right family in two seconds without ever indexing free-text PHI in a global search bar."*
> **Backend anchor**: `GET /v1/families`, `GET /v1/families/{family_id}`, `POST /v1/families/{family_id}/ingestions`, `F002`, `F005`, `F020`, `F022`, `F024`, `F099`.

---

## 1. Layout & ASCII Wireframe

```text
+---------------------------------------------------------------------------------------------------+
| Families                                                [18 families]   [+ Start ingestion]       |
| Browse assigned families by label, completeness, and open clinical flags.                         |
+---------------------------------------------------------------------------------------------------+
| SAVED VIEWS (persistent filter chips; user can save custom combinations)                          |
| [● All (18)] [Needs review (4)] [Consanguineous (3)] [Awaiting parent test (6)] [Conflicts (2)]   |
| [Stale insights (3)] [+ Save current view]                                                        |
+---------------------------------------------------------------------------------------------------+
| TOOLBAR                                                                                           |
| [⌕ Filter by family label or ID (e.g. F-042)... ]  [Completeness ▾] [Flags ▾] [Activity ▾] [⊞|≡]  |
| [i] Search matches non-PHI labels & IDs only.                                                     |
+---------------------------------------------------------------------------------------------------+
| TABLE (surface #FFFFFF, 1px #DCE5F1 frame, radius 10px, tabular-nums, sticky header)              |
| +-----------------------------------------------------------------------------------------------+ |
| | FAMILY    | VER | MEMBERS (OBS / INF / UNK)     | ADMISSIBILITY  | OPEN FLAGS       | UPDATED | |
| |-----------+-----+-------------------------------+----------------+------------------+---------| |
| | ▸ F-042   | v7  | 14  [██████░░░////]           | ● Admissible   | ◐ 1 conflict     | 14m ago | |
| |   Cardiac |     |     ● 8   ◑ 2   ◌ 4           |                | ◷ 4 stale        | [···]   | |
| |-----------+-----+-------------------------------+----------------+------------------+---------| |
| |   F-019   | v4  | 9   [█████░░░░////]           | ◐ Needs data   | ↻ consanguineous | 2h ago  | |
| |   Metab.  |     |     ● 4   ◑ 2   ◌ 3           |   2 missing    | ◌ 3 untested     | [···]   | |
| |-----------+-----+-------------------------------+----------------+------------------+---------| |
| |   F-018   | v11 | 22  [█████████░░░░]           | ● Admissible   | — None           | 1d ago  | |
| |   Neuro   |     |     ● 16  ◑ 3   ◌ 3           |                |                  | [···]   | |
| |-----------+-----+-------------------------------+----------------+------------------+---------| |
| |   F-091   | v2  | 7   [███░░░░//////]           | ✕ Blocked      | ! R4 age order   | 3d ago  | |
| |   Connect.|     |     ● 2   ◑ 1   ◌ 4           |   1 violation  | ⬚ 2 ghost        | [···]   | |
| +-----------------------------------------------------------------------------------------------+ |
|                                                                                                   |
| Showing 1–18 of 18 families           Rows per page: [25 ▾]            [< Prev]  1  [Next >]      |
+---------------------------------------------------------------------------------------------------+
```

### 1.1 Row Hover Quick Actions (Right-Pinned Subtle Glass Strip)
Hovering or focusing a row smoothly reveals 3 crisp inline action buttons without shifting column widths:
- **`Open`** (`/care/families/:id`) — primary click anywhere on row
- **`Ask`** (opens Case Copilot scoped to that family & its latest version)
- **`Ingest`** (launches upload drawer bound to `POST /v1/families/:id/ingestions`)
- **`···`** overflow menu: `Open Pedigree Studio`, `View Ledger`, `Compare latest versions`, `Pin to top`.

---

## 2. Saved Views & Multi-Facet Filters

### 2.1 Built-In Saved Views (Always Available)

| View Chip | Filter Definition | Purpose |
| :--- | :--- | :--- |
| **All** | Assigned scope (`F002`) | Default complete list |
| **Needs review** | `pending_ingestions > 0 OR open_conflicts > 0` | Morning triage mirror |
| **Consanguineous** | `P05 consanguinity_loop` active | Recessive & homozygosity workflows |
| **Awaiting parent test** | `F084` flags untested parent as min test | Cascade follow-up tracking |
| **Conflicts** | `open_conflict_count > 0` (`F022`) | Assay/lab reconciliation |
| **Stale insights** | `insights_version < current_version` | Re-run hygiene |

### 2.2 Custom Saved Views Flow
1. Clinician applies filter facets (e.g., `Completeness: Needs data` + `Updated: > 14 days`).
2. **`+ Save current view`** chip appears inline (highlighted subtle `#EBF3FF`).
3. Inline popover accepts view name (max `28ch`, e.g. `"My overdue follow-ups"`), optional pin toggle, and icon dot color (strictly within neutral/brand hues).
4. Saved view persists per clinician preference (stores **filter predicates only**, zero PHI!). Right-click / edit icon supports rename or delete.

### 2.3 Privacy-First Search Contract
A quiet inline notice beneath the search input guarantees honesty:
> `Search matches non-PHI family labels, IDs, and clinical cohort tags only.`

- Never sends free-text patient names, SSNs, MRNs, or DOBs to a global search index.
- If a user pastes something shaped like an email, MRN, or full-name query with zero label hits, display a helpful gentle hint: *"No family label matches. Remember: global search uses non-PHI labels like `F-042`."*

---

## 3. Exact Table Columns & Visual Encoding

| Column | Width | Alignment | Visual / Typographic Spec |
| :--- | :-: | :-: | :--- |
| **Family** | `minmax(180px, 1.4fr)` | Start | Mono bold label (`F-042`, `brand-900`) + muted domain tag (`Cardiac`, `ink-600`, `12px`) + optional pin icon. |
| **Ver** | `68px` | Center | Compact mono pill (`v7`, `tabular-nums`, `#F2F7FE` bg, `#DCE5F1` border). |
| **Members (Epistemic)** | `230px` | Start | Total tabular count + **mini `CertaintyStrip`** (`120px × 6px`, hatched unknown segment!) + `● 8  ◑ 2  ◌ 4` caption. |
| **Admissibility** | `140px` | Start | `● Admissible` (`#0F766E`), `◐ Needs data (2)` (`#92400E`), or `✕ Blocked (1)` (`#991B1B`). |
| **Open Flags** | `180px` | Start | Max 2 compact chips (`◐ 1 conflict`, `◷ 4 stale`, `↻ consanguineous`, `⬚ 2 ghost`) + `+N` tooltip overflow. |
| **Updated** | `104px` | End | Tabular relative time (`14m ago`) with exact ISO UTC tooltip (`2026-12-29T18:02Z`). |
| **Actions** | `168px` | End | Always accessible via keyboard focus; reveals crisp ghost pills on hover. |

### 3.1 Card Grid View Toggle (`[⊞ | ≡]`)
Clicking **`⊞`** switches smoothly from the compact table to a responsive 3-column bento card grid (helpful for tablet rounds or visual scanning). Each card displays label, domain tag, `vN` pill, mini `CertaintyStrip`, admissibility badge, top 2 flags, and `Open` / `Pedigree` buttons.

---

## 4. Exact CSS / Tailwind Specs

```css
.dir-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
}
.saved-view-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 30px;
  padding: 0 12px;
  border-radius: var(--radius-pill);
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--ink-600);
  font-size: 12.5px;
  font-weight: 500;
  cursor: pointer;
  transition: border-color var(--dur-fast) var(--ease-clinical),
              background-color var(--dur-fast) var(--ease-clinical);
}
.saved-view-chip[aria-pressed="true"] {
  background: var(--portal-soft);
  border-color: var(--brand-700);
  color: var(--brand-900);
  font-weight: 600;
}
.dir-table-wrap {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  overflow-x: auto;
}
.dir-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  font-size: 13.5px;
}
.dir-table thead th {
  position: sticky;
  top: 0;
  background: #F7FAFF;
  color: var(--ink-600);
  font-size: 11.5px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 10px 14px;
  border-bottom: 1px solid var(--line);
  white-space: nowrap;
}
.dir-table tbody tr {
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease-clinical);
}
.dir-table tbody tr:hover { background: var(--brand-50); }
.dir-table tbody tr[data-selected="true"] {
  background: var(--portal-soft);
  box-shadow: inset 3px 0 0 var(--portal-accent);
}
.dir-table tbody td {
  padding: 11px 14px;
  border-bottom: 1px solid #EEF3F9;
  vertical-align: middle;
}
.dir-table tbody tr:last-child td { border-bottom: none; }
.row-actions {
  opacity: 0;
  transition: opacity var(--dur-fast) var(--ease-clinical);
}
.dir-table tbody tr:hover .row-actions,
.dir-table tbody tr:focus-within .row-actions,
.dir-table tbody tr[data-selected="true"] .row-actions {
  opacity: 1;
}
.mini-certainty-bar {
  width: 120px;
  height: 6px;
  border-radius: 3px;
  overflow: hidden;
  display: flex;
  gap: 1px;
  background: #F4F7FB;
}
```

---

## 5. TypeScript Prop & Data Contracts

```ts
export interface FamilyDirectoryRow {
  family_id: string;
  label: string;                       // Non-PHI label e.g. 'F-042'
  domain_tag?: string;                 // e.g. 'Cardiac', 'Neuro' (non-PHI category)
  current_version: number;
  member_counts: {
    total: number;
    observed: number;                  // Verified present + verified absent
    inferred: number;
    unknown: number;
    ghost: number;
  };
  admissibility: {
    status: 'pass' | 'needs_data' | 'blocked';
    missing_count: number;
    blocking_reason?: string;          // e.g. 'R4 age order'
  };
  flags: {
    open_conflicts: number;
    pending_ingestions: number;
    stale_insights: number;
    has_consanguinity: boolean;
    awaiting_parent_test: boolean;
    unresolved_hypotheses: boolean;
  };
  updated_at_iso: string;
  pinned?: boolean;
}

export interface FamilyFilterState {
  query: string;                       // Matches label / family_id only
  admissibility: Array<'pass' | 'needs_data' | 'blocked'>;
  flagFilters: Array<'conflict' | 'pending_review' | 'stale' | 'consanguineous' | 'awaiting_parent' | 'ghost'>;
  updatedWithinDays: 7 | 30 | 90 | null;
  sortBy: 'updated' | 'label' | 'version' | 'unknown_ratio' | 'flags';
  sortDir: 'asc' | 'desc';
  viewMode: 'table' | 'grid';
}

export interface SavedFamilyView {
  id: string;
  name: string;
  is_builtin: boolean;
  filters: FamilyFilterState;
  result_count?: number;
}

export interface FamiliesDirectoryProps {
  rows: FamilyDirectoryRow[];
  totalCount: number;
  savedViews: SavedFamilyView[];
  activeViewId: string;
  filters: FamilyFilterState;
  onSelectView: (viewId: string) => void;
  onSaveView: (name: string, filters: FamilyFilterState) => void;
  onOpenFamily: (familyId: string) => void;
  onAskCopilot: (familyId: string) => void;
  onStartIngestion: (familyId?: string) => void;
}
```

---

## 6. Interaction Flows

### 6.1 Column Sorting & Stable Ordering
- Clicking any sortable column header toggles `asc` ↔ `desc` with crisp chevron (`aria-sort="ascending"` / `"descending"`).
- Pinned families float calmly to the top of the current sort group with a hairline divider before unpinned rows.

### 6.2 Starting Ingestion From Directory
- Clicking **`+ Start ingestion`** opens the slide-over Ingestion Drawer (`POST /v1/families/{id}/ingestions`), allowing drag-and-drop of any supported format (`VCF`, `PED`, `CSV`, `JSON`, `FHIR`, `TSV`).
- If launched from a specific row (`Ingest`), the target family is pre-locked; if launched from the header button, includes a family selector (`Existing family` vs `Create new synthetic family`).

### 6.3 Quick Filter Reset
- When `>= 2` facets are active, a quiet **`Clear all filters`** text button renders inline next to the toolbar showing total matching count (`"Showing 3 of 18"`).

---

## 7. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Representation |
| :--- | :--- |
| **No Assigned Families** | Centered calm white card: *"No families assigned to your clinician account yet."* Actions: `[Start new synthetic ingestion]` `[Contact clinic admin]`. |
| **Zero Filter Matches** | Inside table frame: `"No families match the current filters."` Chips show active filters with individual `×` buttons + `[Clear all filters]`. |
| **Loading** | 8 shimmer table rows matching exact `56px` row height and `120px` mini-certainty bars (`CLS = 0`). |
| **Error (`GET /v1/families`)** | Inline RFC 9457 error card with safe message, `X-Request-ID`, and `[Retry]`. |
| **Offline** | Shows last-loaded directory snapshot marked `Offline snapshot`; disables `+ Start ingestion` and `Save view`. |
| **Reduced Motion** | Quick-action buttons remain crisply visible on focus/hover without fade lag; grid/table view swap renders instantly. |

---

## 8. Keyboard Shortcuts

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| `/` | Directory canvas | Focus label search input immediately |
| `J` / `K` or `↓` / `↑` | Table / Grid | Move row selection cleanly |
| `Enter` | Selected row | Open Family Overview |
| `P` | Selected row | Open directly in Pedigree Studio |
| `A` | Selected row | Open Case Copilot scoped to selected family |
| `I` | Directory canvas | Start ingestion drawer |
| `V` | Directory canvas | Toggle Table ↔ Grid view |

---

## 9. WCAG 2.2 AA Rules

- **Table semantics**: Proper `<table>`, `<thead>`, `<tbody>`, `<th scope="col">`, `aria-sort`, and `caption` (`class="sr-only"`).
- **Mini `CertaintyStrip` accessible text**: Each bar wraps `aria-label="14 members: 8 verified, 2 inferred, 4 unknown"` paired with visible tabular numerals right underneath.
- **Hidden actions must remain keyboard-reachable**: Use `opacity: 0` (never `display: none` or `visibility: hidden`!) and force `opacity: 1` on `:focus-within`.
- **Single-line overflow guard**: On narrow viewports (`< 1024px`), wrap table inside `overflow-x: auto` with subtle right-edge fade shadow indicating horizontal scrollability—or auto-switch to responsive stacked card layout below `768px`.

---

## 10. Backend API & Function Mappings

| Directory Feature | Exact Endpoint / Contract | F-Number / Source |
| :--- | :--- | :--- |
| Directory list | `GET /v1/families` | Role-scoped (`F002`, `F099`) — never leaks unauthorized families |
| Member epistemic breakdown | `GET /v1/families/{family_id}` & `/ledger` summary | `F020` (`get_epistemic_state`), `F019` (`list_ghost_nodes`) |
| Admissibility column | `GET /v1/families/{family_id}` | `F024` (`verify_mvc_admissibility`), `F026` (`R1–R9`) |
| Flag chips (conflicts / consanguinity / gaps) | Aggregated from `GET /v1/families/{id}/insights` | `F022`, `P05`, `P12`, `P13`, `F084` |
| Start ingestion action | `POST /v1/families/{family_id}/ingestions` | 6 parsers + `R1–R9` validators |
| Saved views persistence | User preference store (predicates only, zero PHI) | Companion client/profile preference key |

---

## 11. Anti-Patterns to Avoid

1. **NO indexing or searching patient PHI names in the directory**: Search labels (`F-042`) and non-PHI metadata only.
2. **NO rendering `display: none` on hover actions**: Breaks keyboard `Tab` discovery; use `:focus-within` reveal.
3. **NO hiding `Unknown` counts inside tooltips**: Every row visibly displays `● obs / ◑ inf / ◌ unk` counts and hatched strip segment.
4. **NO deleting `Blocked` families from default view**: Clinicians need to see and fix `R1–R9` integrity violations prominently.
5. **NO showing `RESEARCHER` `<5` suppression text inside Clinician mode**: Clinicians see exact authorized member counts for their assigned families.
6. **NO unthrottled client-side re-fetching on every search keystroke**: Filter already-fetched summaries locally or debounce server queries by `220ms`.
7. **NO storing saved view names containing patient identifiers**: Warn briefly if a user tries to name a view with phone/MRN-like digits.
8. **NO inconsistent sort icons**: Never render invisible chevrons on unsorted columns without clear subtle affordance on hover/focus.
9. **NO double-click required to open a family**: Single click opens Overview cleanly (`Ctrl/Cmd+Click` opens in a new tab).
10. **NO cramped cells without wrapping protection**: Enforce `white-space: nowrap` on pills, versions, and timestamps to keep row baselines optically aligned.

---

## 12. Card Grid View Wireframe (`[⊞]` Mode) & Responsive Rules

```text
+-------------------------------+  +-------------------------------+  +-------------------------------+
| [📌] F-042 · Cardiac     [v7] |  | F-019 · Metabolic        [v4] |  | F-018 · Neurology       [v11] |
|-------------------------------|  |-------------------------------|  |-------------------------------|
| 14 members                    |  | 9 members                     |  | 22 members                    |
| [████████████|▓▓▓|////////]   |  | [█████████|▓▓▓|////////]      |  | [█████████████████|▓▓▓|////]  |
| ● 8   ◑ 2   ◌ 4               |  | ● 4   ◑ 2   ◌ 3               |  | ● 16  ◑ 3   ◌ 3               |
|                               |  |                               |  |                               |
| ● Admissible   ◐ 1 conflict   |  | ◐ Needs data (2)              |  | ● Admissible   — No flags     |
| ◷ 4 stale insights · 14m ago  |  | ↻ consanguineous · 2h ago     |  | Last updated 1d ago           |
|-------------------------------|  |-------------------------------|  |-------------------------------|
| [Open]  [Pedigree]  [Ask]     |  | [Open]  [Pedigree]  [Ask]     |  | [Open]  [Pedigree]  [Ask]     |
+-------------------------------+  +-------------------------------+  +-------------------------------+
```

### 12.1 Sample `GET /v1/families` Response Shape

```json
{
  "items": [
    {
      "family_id": "fam_042",
      "label": "F-042",
      "domain_tag": "Cardiac",
      "current_version": 7,
      "member_counts": { "total": 14, "observed": 8, "inferred": 2, "unknown": 4, "ghost": 1 },
      "admissibility": { "status": "pass", "missing_count": 0 },
      "flags": {
        "open_conflicts": 1,
        "pending_ingestions": 1,
        "stale_insights": 4,
        "has_consanguinity": false,
        "awaiting_parent_test": true,
        "unresolved_hypotheses": true
      },
      "updated_at_iso": "2026-12-29T18:02:11Z"
    }
  ],
  "total": 18
}
```

### 12.2 Custom Saved View Modal Wireframe

```text
+-------------------------------------------------------+
| Save current filter view                         [×]  |
|-------------------------------------------------------|
| View name (max 28 chars, non-PHI only):               |
| [ Awaiting parent tests · Cardiac                 ]   |
|                                                       |
| Active predicates included:                           |
|  • Admissibility: Pass, Needs data                    |
|  • Flags: Awaiting parent test                        |
|  • Sort: Unknown ratio (highest first)                |
|                                                       |
| [x] Pin chip to front of Saved Views bar              |
|                                                       |
| [ Cancel ]                              [ Save view ] |
+-------------------------------------------------------+
```

### 12.3 Multi-Select & Ingestion Drawer Handoff
- Selecting a row checkbox is intentionally **omitted** in v1 Care to prevent accidental cross-family mutations (every clinical action operates strictly on one family at a time for patient-safety isolation).
- Clicking **`Ingest`** on any row pre-binds the Upload Drawer to that `family_id` and accepts `VCF`, `PED`, `CSV`, `TSV`, `JSON`, and `FHIR R4 Bundle` with instant client extension validation + SHA-256 server idempotency check.

### 12.4 URL State Serialization (Shareable Views)
Filter state mirrors cleanly into query parameters so bookmarking or sharing a clinic view works reliably without server sessions:
`/care/families?view=consanguineous&adm=needs_data&sort=unknown_ratio&dir=desc&mode=grid`

- Parameter values are strictly enum tokens / non-PHI labels (`query` string is cleared on `Copy shareable link` if it matches MRN/phone regex patterns).
- Back/forward browser navigation restores scroll position and selected row highlight cleanly.

### 12.5 Canonical i18n Keys & Density Matrix
| Density Mode | Table Row Height | Font Size | Mini Strip Size | Best For |
| :--- | :-: | :-: | :-: | :--- |
| `compact` *(default)* | `48px` | `13.5px` | `120×6px` | Widescreen desktop scanning `18–60` families |
| `comfortable` | `58px` | `14px` | `140×7px` | Clinic laptop & accessibility preference |

- `families.title`: `"Families"`
- `families.search_placeholder`: `"Filter by family label or ID (e.g. F-042)..."`
- `families.privacy_note`: `"Search matches non-PHI labels & IDs only."`
- `families.empty_filtered`: `"No families match the current filters."`
- `families.save_view`: `"+ Save current view"`
- `families.ingestion_cta`: `"+ Start ingestion"`

### 12.6 Production QA / Acceptance Checklist
- [ ] Verify typing an email or phone pattern with zero hits triggers the gentle non-PHI label reminder instead of a blank screen.
- [ ] Verify mini `CertaintyStrip` renders SVG diagonal hatch (`#7C92B0`) inside the `Unknown` portion—never plain white gap.
- [ ] Verify `Tab` focus enters row `Open / Ask / Ingest` buttons and reveals them smoothly (`opacity: 1`).
- [ ] Verify clicking column header updates `aria-sort` cleanly and preserves pinned rows at top of the list.
- [ ] Verify Grid ↔ Table toggle (`V`) preserves active filters, search query, and selected family highlight.
- [ ] Verify `Save current view` refuses empty names, truncates at `28ch`, and rejects MRN/phone-like patterns with calm validation copy.
- [ ] Verify `Blocked` rows display explicit rule code (e.g. `R4 age order`) alongside `#991B1B` label and `✕` glyph.
- [ ] Verify `200%` zoom on `1280px` viewport cleanly transitions to wrapped scroll container with zero clipped actions.

---

## 13. Filter Facet Dropdowns & Empty / Error Wireframes

### 13.1 Multi-Facet Filter Popover Anatomy

```text
+-----------------------------------+   +-----------------------------------+
| Completeness (F024)         [Clr] |   | Open Flags                  [Clr] |
|-----------------------------------|   |-----------------------------------|
| [x] ● Admissible (12)             |   | [x] ◐ True conflict (2)           |
| [x] ◐ Needs data (4)              |   | [ ] ◷ Pending review (4)          |
| [ ] ✕ Blocked / R1–R9 (2)         |   | [ ] ◷ Stale insights (3)          |
|-----------------------------------|   | [ ] ↻ Consanguineous (3)          |
| Counts reflect assigned scope.    |   | [ ] ◌ Awaiting parent test (6)    |
+-----------------------------------+   | [ ] ⬚ Ghost anecdotes (5)         |
                                        +-----------------------------------+
```

### 13.2 Zero-Results Recovery State

```text
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|                          No families match your current filters                                   |
|               Active: [Completeness: Blocked ×]  [Flags: Consanguineous ×]                        |
|                                                                                                   |
|                     [ Clear all filters ]       [ Open All families (18) ]                        |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

### 13.3 Safe Non-PHI Telemetry & Performance Targets
- Directory table virtualizes automatically (`@tanstack/react-virtual`) when assigned count exceeds `100` families; keeps `60fps` scroll at `500+` rows.
- Initial payload fetch target: `< 180ms` p95; client-side sort/filter target: `< 16ms` per frame.
- Safe telemetry events (zero labels/IDs): `care.families.viewed`, `care.families.view_switched` (`{ mode: 'table' | 'grid' }`), `care.families.saved_view_created`, `care.families.filter_applied` (`{ facet }`).


