# 16 — Reports Composer & Family Release Centre

```text
==============================================================================================================
 DOCUMENT : 16_reports_composer_and_family_release_centre.md
 PORTAL   : GenInherit Care (Clinician Mode — /care/families/:id/reports)
 IDEOLOGY : "The Case Room" — nothing reaches a family until a clinician composes, previews, and releases it.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : POST /v1/runs/{id}/exports (json|csv|fhir) | F104 export_fhir_report | F099 role_policy_filter
            F088 counselling_points_generator | F102 citation_attacher | F103 uncertainty_language_enforcer
            Note: Block-level release & revoke extend released_view (UX Plan §12 item #7)
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Design Stance

The **Reports Composer & Family Release Centre** solves two vital clinical duties inside **GenInherit Care**:

1. **Clinical Documentation & Interoperability (Reports Composer).** Clinicians assemble defensible, version-locked clinical summaries directly from verified workspace outputs — pedigree snapshots, Hypothesis Boards, bounded predictions (`ConfidenceBand`), recommended tests, assay limitations, and Decision Journal notes — using one-click **`Add to Report`** actions across the portal. Exports emit **FHIR R4 JSON Bundles (`F104`)**, **formula-neutralized CSV**, **canonical JSON**, or **print-ready PDF layouts**.
2. **Empathetic, Explicit Gatekeeping (Family Release Centre).** Nothing — **zero findings, zero pedigree labels, zero probabilities** — is ever visible in **Family mode** (Doc 18) until a clinician explicitly toggles a block **`Released`**, verifies it in the live **`Preview as Family`** pane (rendered with Family mode's large 16–18px warm plain-language theme), and signs off on release. Released blocks can be **revoked anytime**, with every action permanently recorded in the BLAKE2b audit chain (`F105`).

---

## 2. Route, Shell Integration & Split-Workspace Architecture

- **Primary Route:** `/care/families/:familyId/reports`
- **Tabs:** `Clinical Composer` | `Family Release Centre` | `Exports & Bundles` | `Release History`
- **Query Parameters:**
  - `tab=composer|release|exports|history`
  - `draftId=<id>`
  - `preview=family|print`
- **Autosave Guarantee:** Drafts autosave silently every `2.5s` (encrypted at rest via AES-256-GCM when persisted server-side), displaying calm micro-status: `Saved 14:22 · Ledger v7`.
- **Stale Version Guard:** If the family ledger advances from `v7` to `v8` while a draft report is open, an amber hairline banner flags every block derived from `v7`: **`2 blocks generated at v7 — ledger is now v8. [Review & Refresh Blocks]`**.

### 2.1 High-Fidelity ASCII Wireframe — Clinical Composer & Family Release Centre

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [FAM-042 Smith-Cohort v] [v7 · a91f0c]  [Released: 3 of 6 blocks] [SYNTHETIC DATA]   |
+------------+-----------------------------------------------------------------------+-----------------------+
| SIDEBAR    | REPORTS & FAMILY RELEASE CENTRE                                       | PREVIEW AS FAMILY     |
|            | --------------------------------------------------------------------- | [● Live Phone 390px]  |
| Family     | TABS: [ Clinical Composer ] [* Family Release Centre *] [Exports]     | ┌───────────────────┐ |
|  Overview  | --------------------------------------------------------------------- | │ Hi Sarah,         │ |
|  Pedigree  | +-- RELEASE SAFETY GATE --------------------------------------------+ | │ Here is what your │ |
|  Ledger    | | ℹ Family members see ONLY green-checked blocks below.             | | │ care team shared  │ |
|  Insights  | | Probabilities are HIDDEN by default unless explicitly enabled.    | | │ about your family │ |
|  Risk      | +-------------------------------------------------------------------+ | │                   │ |
|  Timeline  |                                                                       | │ ┌───────────────┐ │ |
| >Reports   | BLOCK LIST (drag handle ⋮⋮ to reorder · toggle family visibility):    | │ │ What we found │ │ |
|            |                                                                       | │ │ A change in   │ │ |
|            | [⋮⋮] #1 CARE TEAM MESSAGE (Plain intro · FK Grade: 5.8 ✓)             | │ │ the LMNA gene │ │ |
|            |      [● RELEASED]  [Edit Plain Copy]  [Revoke]                        | │ │ was found...  │ │ |
|            |                                                                       | │ └───────────────┘ │ |
|            | [⋮⋮] #2 SIMPLIFIED FAMILY TREE (Labels: Relationship-only v)          | │ ┌───────────────┐ │ |
|            |      [● RELEASED]  [Hide Ghosts: ON]  [Show "Not tested yet": ON]     | │ │ Not tested yet│ │ |
|            |                                                                       | │ │ Your aunt     │ │ |
|            | [⋮⋮] #3 WHAT WAS FOUND (LMNA finding · FK Grade: 6.4 ✓)               | │ └───────────────┘ │ |
|            |      [● RELEASED]  [Edit]  [View Source Claim v7]                     | │                   │ |
|            |                                                                       | │ No % risks shown  │ |
|            | [⋮⋮] #4 RECURRENCE RISK & PROBABILITIES (Technical · Contains %)      | │                   │ |
|            |      [○ CLINICAL ONLY — Hidden from family]  [☐ Allow % in Family]    | │ [Ask Care Team]   │ |
|            |                                                                       | └───────────────────┘ |
|            | [⋮⋮] #5 HYPOTHESIS LATTICE & FALSIFIERS (Clinician Technical)         | Reading level: Gr 6.2 |
|            |      [○ CLINICAL ONLY]  (Locked default for patient clarity)          | Plain check: ✓ PASS   |
|            |                                                                       |                       |
|            | [⋮⋮] #6 APPOINTMENTS & NEXT STEPS (Clinic visit + genetic counselor)  | [Release Selected (3)]|
|            |      [○ DRAFT — Ready to release]  [Toggle Release]                   | [Revoke All]          |
+------------+-----------------------------------------------------------------------+-----------------------+
```

### 2.2 High-Fidelity ASCII Wireframe — Exports & Bundles Tab

```text
+------------------------------------------------------------------------------------------------------------+
| EXPORT & INTEROPERABILITY — Run / Report Snapshot Bound to FAM-042 v7 (a91f0c)                             |
+------------------------------------------------------------------------------------------------------------+
| ┌─────────────────────────┐  ┌─────────────────────────┐  ┌─────────────────────────┐  ┌─────────────────┐ |
| │ FHIR R4 Bundle (F104)   │  │ Safe CSV Data Pack      │  │ Canonical JSON Bundle   │  │ Print / PDF     │ |
| │ • Patient / FamilyHist. │  │ • Formula-neutralized   │  │ • Full provenance       │  │ • Monochrome OK │ |
| │ • DiagnosticReport      │  │   (=,+,-,@,\t,\r safe)  │  │ • ConfidenceBounds      │  │ • Legend footer │ |
| │ • Observations (SNV)    │  │ • UTF-8 + header hash   │  │ • Plan hash + citations │  │ • Intended-use  │ |
| │ [Export FHIR JSON]      │  │ [Export CSV]            │  │ [Export JSON]           │  │ [Print Preview] │ |
| └─────────────────────────┘  └─────────────────────────┘  └─────────────────────────┘  └─────────────────┘ |
| Disclaimer embedded automatically: "Decision support for qualified professionals; not a diagnostic device."|
| Note: Every export appends an immutable BLAKE2b audit entry (F105) with user ID, timestamp, format & hash. |
+------------------------------------------------------------------------------------------------------------+
```

---

## 3. Reading-Level Gate & Epistemic Translation Rules

When composing blocks marked eligible for **Family Mode**, the composer enforces automatic linguistic safety checks (`flesch_kincaid_grade` in `app/orchestrator/narration.py` + `F103` uncertainty language enforcer):

| Check | Threshold / Rule | UI Indicator |
| :--- | :--- | :--- |
| **Flesch-Kincaid Grade** | Target **`≤ 7.0`** for Family blocks (`7.1–8.5` amber warning; `> 8.5` requires explicit override rationale) | Inline pill: `FK Grade: 6.2 ✓` |
| **Epistemic Translation** | `STRICT_UNKNOWN` auto-maps to **"not tested yet"**; `VERIFIED_ABSENT` maps to **"tested — change not found"**; never merges them | Automatic diff highlight inside editor |
| **Probability Gate** | Numbers/percentages (`%`, `odds`, `CI`) are **blocked by default** on Family blocks unless clinician toggles **`Allow percentages in Family view`** | Clear lock switch + warning tooltip |
| **Zero-Diagnosis Guard** | Flags overconfident words (*"guaranteed"*, *"definitely"*, *"diagnoses"*, *"prescription"*) powered by `F103` | Soft underline with one-click safer replacement |
| **Pedigree Naming Toggle** | Clinician selects **`Relationship labels only`** (*"your mother"*, default) vs **`Released first names`** per UX Plan §14 Q7 | Toggle inside Block #2 |
| **Ghost Node Exclusion** | `⬚ Ghost` anecdotal relatives hidden by default inside Family tree preview | Switch: `Hide unverified anecdotal relatives: ON` |

---

## 4. Exact CSS Tokens & Tailwind Specs

```css
/* Reports Composer & Family Release Centre */
.report-block-card {
  background: #FFFFFF;
  border: 1px solid #DCE5F1;
  border-radius: 10px;
  padding: 14px 16px;
  transition: border-color 140ms ease, box-shadow 140ms ease;
}

.report-block-card--released {
  border-color: rgba(13, 148, 136, 0.55);
  box-shadow: inset 4px 0 0 #0D9488;
}

.report-block-card--clinical-only {
  border-color: #DCE5F1;
  box-shadow: inset 4px 0 0 #1252B8;
  background: #FBFDFF;
}

.report-block-card--stale {
  border-color: rgba(217, 119, 6, 0.5);
  background: #FFFCF5;
}

.family-preview-frame {
  width: 100%;
  max-width: 390px;
  border: 8px solid #0F1B2D;
  border-radius: 28px;
  background: #F7FAFF;
  overflow: hidden;
  box-shadow: 0 18px 42px rgba(10, 42, 94, 0.16);
}

.family-preview-body {
  font-size: 16px;
  line-height: 1.55;
  color: #0F1B2D;
}

@media print {
  .no-print,
  .sidebar,
  .top-bar,
  .assistant-dock {
    display: none !important;
  }
  .print-report-sheet {
    border: none !important;
    box-shadow: none !important;
    padding: 0 !important;
    color: #000000 !important;
  }
  .print-footer-provenance {
    position: running(footer);
    font-size: 9pt;
    border-top: 1px solid #CBD5E1;
    padding-top: 6px;
  }
}
```

### 4.1 Tailwind Utility Recipes

| Component | Classes |
| :--- | :--- |
| Released Pill | `inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#CCFBF1] text-[#0F766E] text-[11.5px] font-semibold border border-[#0D9488]/30` |
| Clinical-Only Pill | `inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#EBF3FF] text-[#0A2A5E] text-[11.5px] font-semibold border border-[#C9DEFB]` |
| FK Reading Grade Badge | `font-mono text-[11px] px-2 py-0.5 rounded bg-[#F2F7FE] border border-[#DCE5F1] text-[#4A5A70] tabular-nums` |
| Drag Handle Button | `p-1 rounded text-[#7A8798] hover:text-[#0F1B2D] hover:bg-[#F2F7FE] cursor-grab active:cursor-grabbing` |
| Primary Release Button | `bg-[#0D9488] hover:bg-[#0F766E] text-white font-semibold px-4 py-2 rounded-[8px] transition-colors` |
| Revoke Ghost Button | `text-[#DC2626] hover:bg-[#FEF2F2] border border-[#DC2626]/30 px-2.5 py-1 rounded-[6px] text-[12px] font-medium` |

---

## 5. TypeScript Prop & Data Contracts

```ts
export type ReportBlockKind =
  | 'CARE_TEAM_MESSAGE'
  | 'SIMPLIFIED_PEDIGREE'
  | 'FINDINGS_SUMMARY'
  | 'HYPOTHESIS_BOARD'
  | 'PREDICTIONS_BANDS'
  | 'RECOMMENDED_TESTS'
  | 'ASSAY_LIMITATIONS'
  | 'DECISION_JOURNAL_NOTE'
  | 'NEXT_STEPS_APPOINTMENTS';

export type ReleaseState = 'CLINICAL_ONLY' | 'DRAFT_READY' | 'RELEASED' | 'REVOKED';

export interface ReportBlockDTO {
  block_id: string;
  order: number;
  kind: ReportBlockKind;
  title: string;
  clinical_markdown: string;
  family_plain_markdown: string | null;
  source_run_id: string | null;
  source_ledger_version: number;
  is_stale: boolean;
  citation_claim_ids: string[];
  release_state: ReleaseState;
  allow_probabilities_in_family: boolean;
  pedigree_naming_mode?: 'RELATIONSHIP_ONLY' | 'RELEASED_FIRST_NAMES';
  hide_ghost_nodes?: boolean;
  flesch_kincaid_grade: number | null;
  uncertainty_warnings: string[];
  released_at: string | null;
  released_by: string | null;
}

export interface ReportDraftDTO {
  report_id: string;
  family_id: string;
  ledger_version: number;
  latest_ledger_version: number;
  title: string;
  status: 'DRAFT' | 'PARTIALLY_RELEASED' | 'RELEASED';
  autosaved_at: string;
  blocks: ReportBlockDTO[];
}

export type ExportFormat = 'fhir' | 'csv' | 'json';

export interface ExportRunRequest {
  run_id: string;
  format: ExportFormat;
}

export interface ReleaseHistoryEntry {
  event_id: string;
  action: 'RELEASED' | 'UPDATED' | 'REVOKED' | 'EXPORTED';
  block_titles: string[];
  actor_id: string;
  ledger_version: number;
  timestamp: string;
  audit_hash_prefix: string;
}

export interface ReportsComposerProps {
  familyId: string;
  ledgerVersion: number;
  draft: ReportDraftDTO;
  onReorderBlocks: (orderedIds: string[]) => void;
  onToggleBlockRelease: (blockId: string, release: boolean) => void;
  onExport: (runId: string, format: ExportFormat) => Promise<void>;
  onRevokeAll: (reason: string) => Promise<void>;
  onRefreshStaleBlock: (blockId: string) => void;
}
```

---

## 6. Interaction Flows

### 6.1 One-Click "Add to Report" From Any Care Screen
1. Clinician clicks **`Add to Report`** on a Pedigree view, Hypothesis Board, Next Best Test, or Case Copilot answer (Doc 17).
2. A lightweight confirmation toast appears at bottom-left (`3.5s` duration): *"Added 'Hypothesis Board (v7)' as Clinical-Only block in Draft Report. [Open Composer]"*.
3. Newly added blocks **always default to `CLINICAL_ONLY`** — never auto-staged for family release.

### 6.2 Releasing Blocks to Family Mode (Explicit Confirmation Flow)
1. Clinician switches to **`Family Release Centre`**.
2. Toggles desired blocks to **`Ready to release`** and optionally edits `family_plain_markdown` (watching live **FK Grade** and **uncertainty-language linter** update).
3. Inspects the live **`Preview as Family`** phone frame (`390px` viewport mirror of Doc 18) — verifies large-type rendering, `"not tested yet"` wording, zero leaked percentages, and relationship labels.
4. Clicks **`Release Selected (N)`** → explicit confirmation modal summarizing exact blocks + naming rule + probability toggle + intended-use reminder.
5. Confirms → writes audit-chained release record (`F105`) and updates Family mode immediately.

### 6.3 Revoking a Released Block
- Clicking **`Revoke`** on any released block asks for a brief internal reason (logged in `Release History` + audit log), immediately flips visibility off in Family mode, and displays a calm neutral note to invited family members if they revisit (*"Your care team is updating this section."*).

### 6.4 Printing & FHIR R4 Export
- **`Export FHIR JSON`** invokes `POST /v1/runs/{run_id}/exports` (`{ format: "fhir" }`, backed by `F104`).
- **`Print Preview`** strips chrome/sidebar/dock via `@media print`, inserts monochrome-friendly legend footer, `SYNTHETIC DATA` banner when applicable, ledger version hash, and mandatory intended-use disclaimer.

---

## 7. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Empty Draft** | Calm blueprint card: *"No report blocks assembled yet."* Lists quick starter templates (`Clinical Summary`, `Family Plain Update`, `Referral Packet`). | **`Insert Starter Template`** |
| **Loading Preview** | Phone frame displays soft large-type shimmer lines mimicking Family mode cards. | Instant once draft loads. |
| **Stale Block Warning** | Individual block wears amber tint + `"Built from v7 (latest is v8)"` chip. Release button asks acknowledgement or refresh before sending stale text to a family. | **`Refresh from v8`** |
| **Error (Export / Policy)** | RFC 9457 error card with `E_POLICY` / `E_VALIDATION` / `E_INTERNAL` + `X-Request-ID`. Never downloads corrupt/partial FHIR bundle. | **`Retry Export`** |
| **Offline** | Draft edits buffer locally (encrypted session memory) with `Offline · Pending sync` chip; **`Release`** and **`Export`** strictly disabled while offline. | Auto-saves & unlocks online. |
| **Reduced Motion** | Instant drag-reorder settle (keyboard move buttons `Move Up`/`Move Down` always available), instant phone preview updates. | Honors `prefers-reduced-motion`. |

---

## 8. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `Alt+↑` / `Alt+↓` | Reorder focused report block up / down (accessible drag alternative) | Block focused |
| `Ctrl+P` | Open clean Print Preview layout | Reports page |
| `Ctrl+Shift+F` | Toggle **`Preview as Family`** pane visibility | Composer / Release |
| `Ctrl+S` | Force immediate autosave snapshot | Composer |
| `1` / `2` / `3` / `4` | Switch tabs (`Composer` / `Release` / `Exports` / `History`) | Outside inputs |
| `Escape` | Close confirmation modal or preview drawer | Global |

---

## 9. WCAG 2.2 AA Accessibility Rules

1. **Keyboard Block Reordering:** Every drag handle (`⋮⋮`) ships paired accessible `Move Up` / `Move Down` controls with `aria-live="polite"` announcement (*"Moved Findings Summary to position 2 of 6"*).
2. **Accessible Switch Semantics:** Release toggles use `role="switch"` + `aria-checked="true|false"` + explicit label (*"Release What was found to family"*).
3. **Preview Contrast Verification:** The embedded Family preview pane preserves full `16px+` typography and WCAG AA contrast (`#0F1B2D` on `#F7FAFF` = `16.1:1`) so clinicians visually verify real legibility.
4. **Print Accessibility:** Print stylesheets preserve heading hierarchy (`h1`–`h3`), tabular numbers, and explicit legend keys so printed packets stay intelligible in grayscale.
5. **Form Error Association:** Reading-level warnings and uncertainty-language suggestions bind directly via `aria-describedby`.

---

## 10. Backend API & Function Registry Mapping

| Feature | Endpoint / Function | Notes |
| :--- | :--- | :--- |
| Export JSON / CSV / FHIR R4 | `POST /v1/runs/{run_id}/exports` | `{ format: "json" \| "csv" \| "fhir" }`; CSV formula-neutralized |
| FHIR R4 Bundle Mapper | `F104` `export_fhir_report` + `app/fhir/mappers.py` | Clinical interoperability bundle |
| Counselling Points Draft | `F088` `counselling_points_generator` | Seeds discussion blocks |
| Citation Attachment | `F102` `citation_attacher` | Links every block claim to provenance |
| Uncertainty Wording Guard | `F103` `uncertainty_language_enforcer` | Flags overconfident phrasing |
| Reading-Level Checker | `flesch_kincaid_grade` (`app/orchestrator/narration.py`) | Powers Family block FK badge |
| Role-Filtered Family View | `F099` `role_policy_filter` + `released_view` | Ensures Family mode sees released blocks only |
| Audit Logging | `F105` `audit_logger` | Logs compose, release, revoke, export events |
| Block-Level Release Store | **Backend Extension per UX Plan §12 item #7** | Extends `released_view` to granular block flags & revoke history |

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **NEVER auto-release any AI-generated summary or Case Copilot answer to Family mode.** Every block starts `CLINICAL_ONLY`.
2. **NEVER display raw `ConfidenceBand` percentages or hypothesis lattice jargon inside Family mode blocks by default.**
3. **NEVER allow releasing stale `v7` blocks when the ledger is at `v8` without an explicit amber warning & clinician confirmation.**
4. **NEVER omit the mandatory intended-use disclaimer from PDF/Print/FHIR/JSON exports.**
5. **NEVER export un-sanitized CSV files** vulnerable to spreadsheet formula injection (`=`, `+`, `-`, `@`).
6. **NEVER hide `Revoke` behind nested admin menus** — clinicians must be able to pull back a released block in ≤ 2 clicks.
7. **NEVER allow `⬚ Ghost` anecdotal relatives to leak into the Family Tree preview without explicit clinician opt-in.**
8. **NEVER rely on mouse-only drag-and-drop for block ordering** — keyboard Move Up/Down must always exist.
9. **NEVER release blocks silently without appending an audit entry (`F105`).**
10. **NEVER omit the `SYNTHETIC DATA` pill on exported or printed preview sheets during synthetic/demo phases.**

---

## 12. FHIR R4 Resource Mapping (`F104`), CSV Safety & Release Modal

### 12.1 FHIR R4 Bundle Composition Preview (`app/fhir/mappers.py`)

When clinicians click **`Export FHIR JSON`** (`POST /v1/runs/{run_id}/exports`), the UI displays a collapsible schema preview drawer confirming exact clinical resources inside the exported bundle:

| FHIR R4 Resource | GenInherit Source Data | Privacy / Provenance Embedded |
| :--- | :--- | :--- |
| `Composition` / `DiagnosticReport` | Report header, `ledger_version`, `plan_hash`, intended-use text | `SYNTHETIC DATA` meta tag when applicable |
| `Patient` | Index / proband record (`F014`) | Scoped pseudonymous IDs (no leaked external PII) |
| `FamilyMemberHistory` | Pedigree DAG nodes & biological edges (`F025`) | `STRICT_UNKNOWN` encoded distinctly as `dataAbsentReason: unknown` |
| `Observation` *(Genomics)* | Verified variants (`F015`), zygosity, HGVS, assay scope (`F021`) | Excludes CNV/SV limitations in `note[]` |
| `Condition` | Documented HPO phenotypes + onset ages (`F016`) | Evidence tier (`T1`/`T2`/`T3`) in extension |
| `RiskAssessment` | Bounded recurrence probability (`F060`) + `ConfidenceBand` | Bounds preserved as `probabilityDecimal` + `qualitativeRisk` |

### 12.2 CSV Formula-Neutralization Contract
Every CSV exported from Reports or Ledger neutralizes spreadsheet formula-injection prefixes (`=`, `+`, `-`, `@`, `\t`, `\r`) — while preserving signed numeric values (e.g., `-0.14`, `+1.2`):

```text
Input Cell Value           Sanitized CSV Output        Reason
────────────────────────   ────────────────────        ─────────────────────────────
=CMD|' /C calc'!A0         '=CMD|' /C calc'!A0         Formula injection blocked
+SUM(A1:A5)                '+SUM(A1:A5)                Leading '+' formula neutralized
-0.14 (LOD/delta)          -0.14                       Valid signed number preserved
@family_note               '@family_note               Leading '@' neutralized
LMNA c.1521G>A             LMNA c.1521G>A              Safe clinical token unchanged
```

### 12.3 Explicit Release Confirmation Modal Wireframe

```text
+---------------------------------------------------------------------------------------------------+
|  Confirm Release to Family Mode                                                             [ X ] |
+---------------------------------------------------------------------------------------------------+
|  You are about to make 3 blocks visible to invited family member(s) for FAM-042 (v7):             |
|                                                                                                   |
|  [✓] #1 Care Team Message              · FK Grade 5.8 · No probabilities                          |
|  [✓] #2 Simplified Family Tree         · Relationship labels only · Ghosts HIDDEN                 |
|  [✓] #3 What Was Found                 · FK Grade 6.4 · "Not tested yet" mapped                   |
|                                                                                                   |
|  Hidden (remains CLINICAL ONLY): #4 Recurrence % · #5 Hypothesis Lattice · #6 Draft Next Steps    |
|                                                                                                   |
|  [x] I have verified the "Preview as Family" pane and confirmed wording is calm and accurate.     |
|  [ ] Send polite email notice ("A new update is ready in your family portal")                     |
|                                                                                                   |
|  Note: Action logged to BLAKE2b audit chain (F105). You can revoke any block anytime.             |
|                                                                                                   |
|                                                 [ Cancel ]     [ Release 3 Blocks to Family ]     |
+---------------------------------------------------------------------------------------------------+
```

### 12.4 Starter Report Templates (Empty-State Quick Picks)

| Template | Default Blocks Inserted | Initial Release State |
| :--- | :--- | :--- |
| **Clinical Case Summary** | Findings, Hypothesis Board, Predictions & Bounds, Next Best Test, Assay Limits | All `CLINICAL_ONLY` |
| **Plain Family Update** | Care Team Message, Simplified Tree, What Was Found, Next Steps | `DRAFT_READY` (manual check req.) |
| **Specialist Referral Packet** | Findings, Pedigree Snapshot, Conflicts/Homology, Decision Journal, FHIR JSON | All `CLINICAL_ONLY` |

### 12.5 Mobile / Tablet Adaptation (`<1024px`)
- Side-by-side **Block List + Phone Preview** collapses into a segmented **`Edit Blocks | Preview Family`** toggle so clinicians on tablets still inspect the exact `390px` Family phone frame unobstructed.

### 12.6 Clinical Print Header & Provenance Footer Wireframe (`@media print`)

```text
+---------------------------------------------------------------------------------------------------+
| GenInherit Care · Clinical Case Summary     [SYNTHETIC DATA]      FAM-042 · Ledger v7 (a91f0c)    |
| Generated: 2026-04-12 09:20 UTC             Clinician: Dr. A. Nair (Decision Support Only)        |
+---------------------------------------------------------------------------------------------------+
|  ... Monochrome-safe Pedigree SVG + Findings + ConfidenceBands + Falsifiers + Assay Limits ...    |
+---------------------------------------------------------------------------------------------------+
| Legend: ● Verified present  ○ Verified absent  ◌/// Unknown (not tested)  ◐ Conflict  ⬚ Ghost     |
| Intended use: Decision support for qualified professionals; not a diagnostic device.              |
| Audit hash: 7c3a90f2…e4b1  |  Plan hash: e9a21f40…  |  Page 1 of 2                                |
+---------------------------------------------------------------------------------------------------+
```

### 12.7 QA & Clinical Safety Acceptance Checklist
- [ ] Every block imported via **`Add to Report`** defaults to `CLINICAL_ONLY`.
- [ ] Probabilities (`%`, `CI`) trigger explicit warning/lock when toggled inside Family blocks.
- [ ] **`FK Grade`** badge updates live as clinician edits plain-language copy (`≤7.0` pass target).
- [ ] `STRICT_UNKNOWN` auto-maps to `"not tested yet"` inside Family Preview; ghosts stay hidden.
- [ ] Stale blocks (`source_ledger_version < latest_ledger_version`) display amber caution before release.
- [ ] `Revoke` immediately hides the block in Family mode and logs an audit entry (`F105`).
- [ ] Print stylesheet outputs crisp grayscale report with legend, version hash, `SYNTHETIC DATA` pill, and disclaimer.

### 12.8 Block State Transitions (Release Lifecycle)

```text
  [CLINICAL_ONLY] ──(mark ready)──► [DRAFT_READY] ──(Confirm Release Modal)──► [RELEASED]
         ▲                                                                         │
         └──────────────────────────(Revoke + Reason + F105 audit)─────────────────┘
```

### 12.9 Safe Export Audit Metadata Payload
```json
{
  "action": "EXPORT_FHIR",
  "family_id": "FAM-042",
  "ledger_version": 7,
  "format": "fhir",
  "bundle_hash_prefix": "a8c2f109",
  "includes_synthetic_tag": true,
  "contains_phi_in_audit": false
}
```

---

*Next specification: [17_case_copilot_chat_and_calculation_cards.md](./17_case_copilot_chat_and_calculation_cards.md)*
