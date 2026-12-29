# 19 — Notebook, Saved Explanations & Export (`/learn/notebook`)

```text
====================================================================================================
 DOCUMENT  : 19_notebook_saved_explanations_and_export.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/notebook  |  /learn/notebook/:entryId  |  /learn/notebook/bookmarks
 DATA MODE : SYNTHETIC DATA ONLY — personal study archive, provenance-preserved exports
 DENSITY   : Comfortable (16px prose, max 72ch reading view, JetBrains Mono for IDs/hashes/code)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose & Role in the Learn Ecosystem

**Notebook** (`/learn/notebook`) is the learner's permanent, searchable **knowledge vault** — unifying everything worth keeping across the portal into one clean, tagged archive:
- **Saved Tutor Explanations** (full structured answers with `CertaintyStrip`, `EvidenceChips`, and `"What would change this"`).
- **What-If Lab Snapshots** (before/after hypothesis diffs + embedded Sensitivity Ribbon SVG).
- **Case Studio Replays** (student's worksheet alongside the engine's falsification proof).
- **Code Lab Figures & Cells** (saved Matplotlib outputs + parity check badges + code snippet).
- **Pedigree Builder Designs** (synthetic JSON/SVG snapshots with `R1–R9` pass badge).
- **Concept Bookmarks & Quiz Misconception Cards** (quick jump back to weak rules).

Every entry retains **immutable source provenance** (`syntheticFamilyId`, `ledgerVersion`, `engineFunctions`, `createdAtIso`), supports learner-authored **personal reflection notes**, and exports cleanly as **Markdown, printable PDF study sheet, or reproducible JSON bundle** — always watermarked `SYNTHETIC DATA ONLY`.

---

## 2. Locked Visual Design Tokens (Learn Sky-Cyan Accent Shift)

```css
/* Core Brand & Neutrals */
--brand-900: #0A2A5E;
--brand-700: #1252B8;
--brand-500: #2F7BEA;
--brand-200: #C9DEFB;
--brand-50:  #F2F7FE;
--surface:   #FFFFFF;
--ink-900:   #0F1B2D;
--ink-600:   #4A5A70;
--ink-400:   #7A8798;
--line:      #DCE5F1;

/* Semantic Status */
--status-ok:     #0D9488;
--status-warn:   #D97706;
--status-danger: #DC2626;

/* Learn Accent Shift */
--portal-accent:        #0B6B9E;
--portal-accent-bright: #0EA5E9;
--portal-soft:          #E8F6FD;

/* Notebook Type Badge Tokens */
--nb-badge-tutor-bg:   #E8F6FD; --nb-badge-tutor-fg:   #0B6B9E;
--nb-badge-whatif-bg:  #F2F7FE; --nb-badge-whatif-fg:  #1252B8;
--nb-badge-code-bg:    #ECFDF5; --nb-badge-code-fg:    #0F766E;
--nb-badge-builder-bg: #FFFBEB; --nb-badge-builder-fg: #92400E;
--nb-badge-concept-bg: #F1F5F9; --nb-badge-concept-fg: #334155;
```

### 2.1 Epistemic Preservation on Saved Entries

Saved snapshots **freeze** the epistemic glyphs (`●`, `○`, `◌`, `◐`, inferred, `⬚`) and `CertaintyStrip` at save time so learners can review an exact past reasoning moment even if a synthetic case later updates to a newer version (showing a calm amber note: `"Saved at case v2 · current version is v3 [Compare]"`).

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Notebook Library & Filter Workspace (`/learn/notebook`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit Learn] [Notebook] [Search notes, #tags, SYN-FAM...  Ctrl+K] [Export All v]  |
+----------+-------------------------------------------------------+-------------------------------+
| SIDEBAR  |  MY NOTEBOOK  (28 entries · 3 pinned to Portfolio)    | ENTRY PREVIEW & NOTES         |
|          |  Tabs: [All (28)] [Explanations] [What-If] [Code]     | (selected row below)          |
| Learn    |        [Pedigrees] [Bookmarks]                        +-------------------------------+
|  Home    |                                                       | [WHAT-IF]  ★ Portfolio Pinned |
|  Path    |  Filter tags: [#ERR_UNK_NEG] [#XLR] [#penetrance] [+] | SYN-FAM-118: Flip II-3 ○->◌   |
| Practise |  Sort: [Newest v]        Select mode: [ ] Bulk export | Saved 2026-12-28 · v3 · SYNTH |
|  Cases   |                                                       +-------------------------------+
|  Gym     |  +-------------------------------------------------+  | CertaintyStrip:               |
|  What-if |  | ★ [WHAT-IF]  Flip II-3 ○ -> ◌  (tipping 0.54)   |  |  Base: [Obs 5 | Inf 2 | Unk 0]|
|  Builder |  | SYN-FAM-118 · #ERR_UNK_NEG #penetrance · Dec 28 |  |  Now : [Obs 4 | Inf 2 | Unk 1]|
|  Quiz    |  +-------------------------------------------------+  |                               |
| Build    |  | [TUTOR] Why male-to-male falsifies XLR          |  | [Embedded Ribbon SVG preview] |
|  Code    |  | SYN-GYM-0412 · #XLR #falsifier · Dec 27         |  |                               |
| Ref      |  +-------------------------------------------------+  | MY REFLECTION NOTE (editable) |
|  Concepts|  | [CODE] Age-adjusted Bayes posterior (0.2857)    |  | "I keep confusing ◌ with ○!   |
| Me       |  | SYN-FAM-104 · #bayes #F051 · Dec 26 · ● Match   |  |  Check assay note first."     |
|  Progress|  +-------------------------------------------------+  | [Saved ✓]                     |
| >Notebook|  | [BUILDER] My maternal uncle puzzle (9/9 Pass)   |  |                               |
|          |  | Draft bld_7a91c0 · #x_non_par · Dec 25          |  | Source: F089, F050, F060      |
|          |  +-------------------------------------------------+  | [Open Original Lab]           |
|          |  | [CONCEPT] Bookmark: Epistemic States (R6)       |  | [Export MD] [Print] [Delete]  |
|          |  +-------------------------------------------------+  +-------------------------------+
```

### 3.2 Full Reading & Reflection View (`/learn/notebook/:entryId`)

```text
+--------------------------------------------------------------------------------------------------+
| <- Notebook   [TUTOR EXPLANATION]  Why male-to-male falsifies XLR           [★ Pinned] [Export]  |
| Provenance: SYN-GYM-0412 v2 · Run run_88ab · Engine: F050, F051 · SYNTHETIC DATA ONLY            |
+--------------------------------------------------------------------------------------------------+
| SAVED SNAPSHOT (read-only immutable record)                                                      |
|  CertaintyStrip: [ ● Observed 4 | ◑ Inferred 1 | ◌ Unknown 1 ]                                   |
|  Headline: Father I-1 (●) passed Y (not X) to affected son II-2 (●), eliminating XLR.            |
|  [Embedded Mini Pedigree SVG with green falsifier edge + hatched II-3]                           |
|  What would change this: Non-paternity or unverified anecdotal report on I-1 (⬚).                |
|  [Data Table Toggle]   [Open in Case Studio]   [Open in What-If Lab]                             |
+--------------------------------------------------------------------------------------------------+
| MY PERSONAL NOTES & TAGS (editable autosave)                                                     |
|  Tags:  [ #XLR (x) ]  [ #falsifier (x) ]  [ + Add tag ]                                          |
|  +--------------------------------------------------------------------------------------------+  |
|  | Note: Remember to verify BOTH father and son are ● (not ◌) before applying male-to-male!   |  |
|  +--------------------------------------------------------------------------------------------+  |
|  Quick actions:  [Create Quiz Flashcard from this Note]   [Ask Socratic Tutor to quiz me]        |
+--------------------------------------------------------------------------------------------------+
```

### 3.3 Bulk Export Dialog (`Markdown` / `Study Sheet PDF` / `JSON Bundle`)

```text
+----------------------------------------------------------------------+
| EXPORT NOTEBOOK BUNDLE  (4 selected items)                     [ x ] |
+----------------------------------------------------------------------+
| Export format:                                                       |
|  (o) Markdown (.md)          — Obsidian / Notion / GitHub friendly   |
|  ( ) Print-Safe Study PDF    — Clean blue-white sheets w/ pedigrees  |
|  ( ) JSON Archive (.json)    — Full provenance, hashes & snapshots   |
|                                                                      |
| Include:                                                             |
|  [x] Saved explanations & engine rationales                          |
|  [x] Personal reflection notes & tags                                |
|  [x] SVG diagrams / Sensitivity Ribbons                              |
|  [x] Provenance footer (SYNTHETIC DATA ONLY + function IDs)          |
|                                                                      |
| [Cancel]                                   [Download Bundle (148 KB)]|
+----------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Split List + Preview Layout */
.notebook-shell {
  @apply grid h-[calc(100vh-56px)] grid-cols-1 lg:grid-cols-[minmax(360px,460px)_1fr]
         overflow-hidden bg-[var(--surface)];
}

.notebook-list-pane {
  @apply flex flex-col border-e border-[var(--line)] overflow-y-auto bg-[var(--brand-50)]/40;
}

.notebook-entry-row {
  @apply w-full text-start p-4 border-b border-[var(--line)] bg-[var(--surface)]
         hover:bg-[var(--brand-50)] transition-colors duration-150
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset
         focus-visible:ring-[var(--brand-500)];
}
.notebook-entry-row[data-selected="true"] {
  @apply bg-[var(--portal-soft)] border-s-4 border-s-[var(--portal-accent)];
}

/* Type Pill Badges */
.nb-type-pill {
  @apply inline-flex items-center px-2 py-0.5 rounded-[6px]
         text-[11px] font-semibold uppercase tracking-wider;
}
.nb-type-pill[data-kind="tutor"]   { @apply bg-[var(--nb-badge-tutor-bg)] text-[var(--nb-badge-tutor-fg)]; }
.nb-type-pill[data-kind="whatif"]  { @apply bg-[var(--nb-badge-whatif-bg)] text-[var(--nb-badge-whatif-fg)]; }
.nb-type-pill[data-kind="code"]    { @apply bg-[var(--nb-badge-code-bg)] text-[var(--nb-badge-code-fg)]; }
.nb-type-pill[data-kind="builder"] { @apply bg-[var(--nb-badge-builder-bg)] text-[var(--nb-badge-builder-fg)]; }
.nb-type-pill[data-kind="concept"] { @apply bg-[var(--nb-badge-concept-bg)] text-[var(--nb-badge-concept-fg)]; }

/* Immutable Snapshot Frame vs Editable Note Frame */
.nb-snapshot-box {
  @apply rounded-[10px] border border-[var(--line)] bg-[var(--brand-50)] p-5;
}
.nb-reflection-textarea {
  @apply w-full min-h-[120px] rounded-[8px] border border-[var(--line)]
         bg-[var(--surface)] p-3 text-[16px] leading-relaxed text-[var(--ink-900)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}
```

### 4.1 Pondering Words (Export / Sync)

- `"Mapping your step"` — packaging selected entries & provenance hashes into export archive
- `"Verifying against engine"` — validating version mismatch badges when clicking `[Compare]`

---

## 5. TypeScript Prop & Data Contracts

```ts
export type NotebookEntryKind =
  | 'tutor_explanation'
  | 'whatif_snapshot'
  | 'case_replay'
  | 'code_snippet'
  | 'builder_design'
  | 'concept_bookmark'
  | 'quiz_takeaway';

export interface NotebookProvenance {
  syntheticFamilyId?: string;
  caseVersion?: number;
  currentCaseVersion?: number;    // if > caseVersion -> show "Record updated" banner
  sourceRunId?: string;
  engineFunctions: string[];      // e.g. ["F050", "F089"]
  errorCodes: string[];           // e.g. ["ERR_UNK_NEG"]
  savedAtIso: string;
}

export interface NotebookEntry {
  entryId: string;
  kind: NotebookEntryKind;
  title: string;
  summaryText: string;
  tags: string[];                 // user-editable lowercase tags
  pinnedToPortfolio: boolean;     // surfaces on /learn/progress export
  personalNote: string;           // editable markdown reflection
  provenance: NotebookProvenance;
  certaintyCounts?: { observed: number; inferred: number; unknown: number };
  embeddedSvg?: string;           // sanitized SVG snapshot (pedigree / ribbon / plot)
  codeCellSource?: string;        // when kind === 'code_snippet'
  parityStatus?: 'exact_match' | 'close_gap' | 'mismatch';
  dataBadge: 'SYNTHETIC_DATA';
}

export interface NotebookExportRequest {
  entryIds: string[];
  format: 'markdown' | 'pdf_print' | 'json_bundle';
  includePersonalNotes: boolean;
  includeSvgVisuals: boolean;
  includeProvenanceFooter: true;  // locked ON — always embeds SYNTHETIC DATA notice
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Save-from-Anywhere One-Click Contract

Every Learn screen (`Gym`, `What-If`, `Builder`, `Quiz`, `Code Lab`, `Concepts`, `Socratic Tutor`) shares a single `<SaveToNotebookButton payload={...} />`. Clicking saves via `POST /v1/learn/notebook/entries` and shows a non-blocking sky-cyan toast with `[Add Note]` and `[Open in Notebook]`.

### 6.2 Destructive Delete Confirmation (Typed / Undo)

Deleting a single entry uses a calm confirmation modal (`"Delete 'Flip II-3'? This cannot be undone."`) — bulk deletes (`>= 3` items) require typing `DELETE` (matching shared UX Plan §2.2 destructive-action rule).

### 6.3 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty notebook** | Friendly welcome card showing the 4 sources you can save from (`"Click 'Save to Notebook' on any Tutor hint, What-If flip, or Code Lab chart"`) + `[Explore Case Library]`. |
| **Empty filter / search** | `"No entries match '#imprinting'"` + `[Clear Filters]` button. |
| **Loading** | Skeleton list rows (6) + right preview card skeleton (`CLS = 0`). |
| **Version drift** | Saved entry from `v2` when case is now `v3` displays subtle amber chip `"Saved at v2 · v3 available [Open Current]"`. |
| **Offline** | Recently opened/pinned entries remain readable and searchable from IndexedDB cache; reflection note edits queue offline (`"Saved locally — will sync"`). |
| **Error (export/delete)** | Inline alert with `request_id` + `[Retry]`; never loses unsaved reflection textarea input. |
| **Reduced motion** | Instant row switches and toast fade-free appearance. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `J` / `K` or `↑` / `↓` | Entry list | Move selection down / up across saved items |
| `Enter` | Entry list | Open selected entry in full reading view |
| `P` | Selected entry | Toggle `★ Portfolio Pin` |
| `E` | Reading / Preview | Focus personal reflection textarea |
| `Ctrl+S` | Reflection note | Flush immediate save |
| `X` | List (Bulk mode) | Toggle checkbox on focused entry |
| `Ctrl+Shift+E` | Notebook | Open Bulk Export dialog |
| `/` | Notebook | Focus search bar (supports `#tag`, `kind:whatif`, `SYN-FAM-*`) |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Sanitized SVG descriptions:** Every embedded SVG snapshot (pedigree, sensitivity ribbon, plot) wraps in `role="img"` with preserved `aria-label` description generated at save time AND an inline Data Table Toggle where numeric data exists.
2. **Clear visual separation:** Read-only saved engine snapshots sit on soft `#F2F7FE` tint with `"Immutable Snapshot"` label, distinct from editable white reflection boxes.
3. **Focus & landmark structure:** List pane uses `role="listbox"` / `<nav aria-label="Saved entries">`; preview pane uses `<article aria-live="polite">` announcement on selection change.
4. **Type badges readable non-visually:** Colored pills always carry uppercase text (`WHAT-IF`, `TUTOR`, `CODE`) achieving `>= 4.5:1` contrast.
5. **Print export standards:** PDF print stylesheet enforces page-break hygiene (`break-inside: avoid`), crisp `#0F1B2D` ink, preserved legends, and `SYNTHETIC DATA ONLY` header on every printed page.

---

## 9. Backend API & Learning-Service Mappings

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/learn/notebook/entries?q=&kind=&tag=` | Full-text & tag search across learner's saved archive | Paginated cursor |
| `POST /v1/learn/notebook/entries` | Creates new immutable snapshot + optional reflection | Sanitizes SVG server-side (`DOMPurify`/allowlist) |
| `PATCH /v1/learn/notebook/entries/{id}` | Updates `personalNote`, `tags`, or `pinnedToPortfolio` | Never alters saved snapshot provenance |
| `DELETE /v1/learn/notebook/entries/{id}` | Permanently deletes entry | Audited; bulk requires confirmation |
| `POST /v1/learn/notebook/export` | Compiles Markdown, Print-PDF HTML, or JSON bundle | Always injects `SYNTHETIC DATA ONLY` notice |
| `POST /v1/learn/srs/cards-from-note` | Optional action converting personal takeaway into an SRS card | Feeds `/learn/quiz` queue |

---

## 10. Anti-Patterns to Reject

- **Do NOT** allow editing saved engine snapshot text — learners should annotate inside `My Personal Notes`, never rewrite what the engine verified.
- **Do NOT** render unsanitized user-uploaded SVGs inline (XSS risk); always sanitize SVGs through an allowlist on save.
- **Do NOT** strip provenance (`syntheticFamilyId`, `engineFunctions`, `caseVersion`) during Markdown/JSON/PDF export.
- **Do NOT** omit the `SYNTHETIC DATA ONLY` watermark from exported study PDFs or Markdown headers.
- **Do NOT** allow bulk delete with one accidental click; enforce typed `DELETE` confirmation for `>= 3` items.
- **Do NOT** force learners into rigid folders that duplicate topics — lightweight `#tags` + kind tabs beat nested folder trees.

---

## 11. Sample Markdown Export Output Format

```markdown
---
source: GenInherit Learn Notebook
data_mode: SYNTHETIC DATA ONLY
entry_id: nbe_4a12ef
kind: whatif_snapshot
synthetic_family: SYN-FAM-118 (v3)
engine_functions: [F089, F050, F051, F060]
tags: [ERR_UNK_NEG, penetrance]
saved_at: 2026-12-28T16:40:00Z
---

# Flip II-3 ○ → ◌ (Tipping Point p = 0.54)

> **Certainty:** Baseline `[Obs 5 | Inf 2 | Unk 0]` → Simulated `[Obs 4 | Inf 2 | Unk 1]`

**Why it changed:** Switching II-3 from verified negative (`○`) to untested (`◌`) removes the
obligation against AR and un-falsifies XLR. Margin collapses from 0.44 to 0.05 (`UNRESOLVED`).

## My Reflection Note
I keep confusing `◌` (unknown) with `○` (absent)! Check the assay note first.

---
*Exported from GenInherit Learn — SYNTHETIC DATA ONLY. Not for clinical use.*
```

### 11.1 Responsive Breakpoints

| Breakpoint | Width | Layout Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | Split-pane list (`460px`) + sticky Preview/Reflection pane |
| **Tablet** | `768px–1279px` | Narrow list (`340px`) + expandable Preview sheet |
| **Mobile** | `< 768px` | Master-detail navigation (`/learn/notebook` → taps open `/learn/notebook/:id` full screen with back arrow) |

---

## 12. Component Acceptance Checklist (QA / E2E)

- [ ] `<SaveToNotebookButton />` works identically from Gym, What-If, Builder, Quiz, Code Lab, Concepts, and Tutor.
- [ ] Saved SVG snapshots pass XSS sanitization tests (`<script>`, `onload` stripped cleanly).
- [ ] Editing `personalNote` autosaves cleanly and leaves saved engine snapshot read-only.
- [ ] Version-drift amber chip triggers accurately when case version advances past saved `caseVersion`.
- [ ] Bulk delete (`>= 3` items) requires typing `DELETE` before button activates.
- [ ] Markdown, Print-PDF, and JSON exports ALL preserve `SYNTHETIC DATA ONLY` header and provenance metadata.
- [ ] Pinning/unpinning `★ Portfolio` immediately reflects inside `/learn/progress`.

---

## 13. JSON Bundle Export Schema (`format: "json_bundle"`)

```json
{
  "bundleVersion": "learn_notebook_export.v1",
  "dataMode": "SYNTHETIC_DATA_ONLY",
  "disclaimer": "Educational synthetic pedigrees only. Not for clinical diagnosis or care.",
  "exportedAtIso": "2026-12-29T18:10:00Z",
  "entryCount": 2,
  "sha256": "c2a81f0b9e33...7d41",
  "entries": [
    {
      "entryId": "nbe_4a12ef",
      "kind": "whatif_snapshot",
      "title": "Flip II-3 ○ -> ◌ (Tipping Point p = 0.54)",
      "provenance": {
        "syntheticFamilyId": "SYN-FAM-118",
        "caseVersion": 3,
        "engineFunctions": ["F089", "F050", "F051", "F060"],
        "errorCodes": ["ERR_UNK_NEG"],
        "savedAtIso": "2026-12-28T16:40:00Z"
      },
      "certaintyCounts": { "observed": 4, "inferred": 2, "unknown": 1 },
      "tags": ["err_unk_neg", "penetrance"],
      "pinnedToPortfolio": true,
      "personalNote": "I keep confusing ◌ (unknown) with ○ (absent)! Check the assay note first."
    }
  ]
}
```

---

## 14. SVG Sanitization & Storage Quotas

Because Notebook stores embedded visual snapshots (pedigrees, Sensitivity Ribbons, Matplotlib plots), strict client + server hygiene prevents XSS and storage bloat:

| Guardrail | Limit / Rule | Enforcement |
| :--- | :--- | :--- |
| **SVG Allow-list** | Only `<svg>`, `<g>`, `<path>`, `<circle>`, `<rect>`, `<line>`, `<polyline>`, `<polygon>`, `<text>`, `<defs>`, `<pattern>`, `<title>`, `<desc>` | Stripped via DOMPurify / server XML allow-list |
| **Forbidden attrs** | All `on*` handlers, `<script>`, `<foreignObject>`, external `href`/`xlink:href` (`http://`, `data:`) | Hard-rejected on `POST` (`HTTP 422`) |
| **Per-entry size** | `<= 256 KB` SVG/PNG snapshot · `<= 16 KB` personal reflection markdown | Inline toast if exceeded |
| **Total quota** | `500` entries or `50 MB` per student account | Soft warning at `80%` with bulk-export prompt |
| **Tag hygiene** | Max `8` tags/entry, lowercase alphanumeric + `_`/`-`, max `32` chars | Normalized automatically |

---

## 15. Search Query Grammar (`/` Search Bar)

The Notebook search bar supports plain full-text matching *plus* structured prefix tokens computed cleanly client-side (offline cache) and server-side (PostgreSQL `tsvector` / GIN index):

| Query Example | Matches |
| :--- | :--- |
| `male-to-male` | Full-text across title, saved snapshot headline, and personal notes |
| `#err_unk_neg` | Entries tagged with `err_unk_neg` OR provenance containing `ERR_UNK_NEG` |
| `kind:whatif` | Filters to `whatif_snapshot` entries (`tutor`, `code`, `builder`, `concept`, `quiz`) |
| `family:SYN-FAM-118` | All saved artifacts linked to synthetic case `SYN-FAM-118` |
| `pinned:true` | Portfolio-pinned entries surfaced on `/learn/progress` |
| `drifted:true` | Snapshots whose `caseVersion < currentCaseVersion` |

---

## 16. Print-Safe Study Sheet CSS (`@media print`)

```css
@media print {
  @page { size: A4 portrait; margin: 16mm; }

  .sidebar, .top-bar, .notebook-list-pane, .no-print { display: none !important; }

  .nb-print-watermark {
    display: block !important;
    font-family: "JetBrains Mono", monospace;
    font-size: 9pt;
    letter-spacing: 0.08em;
    color: #0B6B9E;
    border-bottom: 1px solid #C9DEFB;
    padding-bottom: 4pt;
    margin-bottom: 12pt;
  }

  .nb-snapshot-box, .nb-print-entry {
    break-inside: avoid;
    page-break-inside: avoid;
    border: 1px solid #DCE5F1 !important;
    background: #FFFFFF !important;
    color: #0F1B2D !important;
  }

  .nb-print-footer {
    display: flex !important;
    justify-content: space-between;
    font-size: 8pt;
    color: #4A5A70;
    border-top: 1px solid #DCE5F1;
    padding-top: 6pt;
    margin-top: 10pt;
  }
}
```

---

## 17. Convert-Note-to-Flashcard Flow (`POST /v1/learn/srs/cards-from-note`)

```text
  Learner finishes typing a reflection note ("Verify BOTH father & son are ● for M2M!")
     --> Clicks [Create Quiz Flashcard from this Note]
     --> Inline compact modal pre-fills:
           Front prompt : "What must you verify on father and son before applying male-to-male?"
           Back answer  : <copied from reflection note>
           Linked tag   : #XLR  (optional ERR_* code)
     --> [Add to Due Queue]
     --> Inserts card into FSRS queue (`Learning`, due tomorrow) with back-link to Notebook entry
```

### 17.1 Empty-Note Guard & Telemetry

- Empty or `< 10` char notes disable `[Create Quiz Flashcard]` with calm helper text (`"Write a short takeaway first"`).
- Non-PII events:
  - `learn.notebook.entry_saved` `{ kind, sourceRoute }`
  - `learn.notebook.note_edited` `{ charCount, offlineQueued }`
  - `learn.notebook.exported` `{ format, count }`
  - `learn.notebook.flashcard_created` `{ hasErrorTag }`

---

*Cross-references:* [12_what_if_lab_and_sensitivity_ribbon.md](./12_what_if_lab_and_sensitivity_ribbon.md) · [15_code_lab_wasm_python_notebooks.md](./15_code_lab_wasm_python_notebooks.md) · [17_socratic_tutor_chat_and_hint_ladder.md](./17_socratic_tutor_chat_and_hint_ladder.md) · [18_my_progress_misconception_radar_and_calibration.md](./18_my_progress_misconception_radar_and_calibration.md)
