# 06 — Today (Home) & Clinician Worklist (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode)
> **Route**: `/care/today` (default post-login landing page for clinicians)
> **Scope**: Personal morning case-room dashboard rendered as a calm 12-column bento grid with 6 deterministic priority worklist cards, quick KPI ribbon, `"Why these?"` transparent ordering popover, inline snooze/filter controls, recent Case Copilot threads, and keyboard-first triage.
> **Ideology**: *"Start the clinic morning knowing exactly which families need human judgement—ranked by transparent deterministic rules, never a black box."*
> **Backend anchor**: `GET /v1/families`, `GET /v1/families/{id}/insights`, `GET /v1/ingestions/{id}`, `GET /v1/conversations`, `GET /v1/admin/jobs`, `F018`, `F022`, `F024`, `F084`, `F085`, `P01–P16` detectors.

---

## 1. Layout & ASCII Wireframe (`xl >= 1440px`)

```text
+---------------------------------------------------------------------------------------------------+
| Good morning, Dr. Nair                                      [Filter: All my families ▾] [Why these?]|
| Monday · 29 Dec 2026   ·   4 urgent reviews   ·   2 new lab results   ·   3 stale insight sets    |
+---------------------------------------------------------------------------------------------------+
| [KPI RIBBON — 4 compact single-line bento metrics, tabular numerals, zero shadow]                 |
| +--------------------+ +--------------------+ +--------------------+ +--------------------+       |
| | NEEDS REVIEW     4 | | NEW RESULTS      2 | | STALE INSIGHTS   3 | | FAMILY QUESTIONS 1 |       |
| | 2 retiring records | | since yesterday    | | ledger advanced    | | waiting > 4h       |       |
| +--------------------+ +--------------------+ +--------------------+ +--------------------+       |
+---------------------------------------------------------------------------------------------------+
| 12-COL BENTO WORKLIST GRID (gap: 12px)                                                            |
| +---------------------------------------------------------+ +-----------------------------------+ |
| | NEEDS YOUR REVIEW (4)                   [Open queue ->] | | NEW RESULTS SINCE LAST VISIT (2)  | |
| |---------------------------------------------------------| |-----------------------------------| |
| | ▸ F-042 · Lab B VCF (+3 variants, 1 conflict)  [Review] | | ● F-018 · II-2 Sanger result  2h  | |
| |   diff: +3 add · ~1 chg · -0 ret    ◐ needs_review      | |   Verified absent · c.884G>A [Open] | |
| |   F-091 · Clinic PED (-2 ghost, +1 proband)    [Review] | | ● F-054 · III-1 Panel v2      6h  | |
| |   diff: +1 add · ~2 chg · -2 ret    [2-key required]    | |   2 new Tier-1 records       [Open] | |
| |   F-033 · CSV Phenotype sheet (+5 HPO rows)    [Review] | |                                   | |
| |   diff: +5 add · ~0 chg · -0 ret    ● ready to commit   | | [View all activity ->]            | |
| +---------------------------------------------------------+ +-----------------------------------+ |
| +-----------------------------------+ +---------------------------------------------------------+ |
| | STALE INSIGHTS (3)                | | TESTING GAPS · HIGHEST VALUE (F084 / F085)              | |
| |-----------------------------------| |---------------------------------------------------------| |
| | ◐ F-042   v6 → v7   4 stale       | | ▸ F-042  Test II-2 (mother) · Panel SNV+del  [Ask ->]   | |
| |   P02 skipped gen, P13 conflict   | |   Separates XL recessive vs de novo  · info gain: High  | |
| |   [Recompute] [Open]              | |   F-027  Test I-1 (father) · Targeted site   [Ask ->]   | |
| | ◐ F-019   v3 → v4   2 stale       | |   Rules out obligate carrier path    · info gain: High  | |
| |   [Recompute] [Open]              | |   F-061  Verify II-4 phenotype (unknown)     [Ask ->]   | |
| +-----------------------------------+ +---------------------------------------------------------+ |
| +-----------------------------------+ +-----------------------------------+ +-------------------+ |
| | FAMILY QUESTIONS WAITING (1)      | | DRAFTS & UNRELEASED REPORTS (2)   | | CONTINUE CHATS    | |
| |-----------------------------------| |-----------------------------------| |-------------------| |
| | F-042 · "What does carrier mean   | | F-018 · Clinical summary draft    | | F-042 · Deduce    | |
| | for my sister?"  · 5h ago [Reply] | |   Not released · Preview ready    | |   v7 · 38m ago    | |
| |                                   | | F-042 · Family release bundle     | | F-019 · Risk calc | |
| | [All family messages ->]          | |   2 blocks pending release        | |   v4 · yesterday  | |
| +-----------------------------------+ +-----------------------------------+ +-------------------+ |
+---------------------------------------------------------------------------------------------------+
```

### 1.1 Bento Grid Span Map

| Card | Desktop (`xl`, 12 cols) | Tablet (`md`, 6 cols) | Mobile (`sm`, 1 col) | Default Row Cap |
| :--- | :-: | :-: | :-: | :-: |
| KPI Ribbon (4 tiles) | `4 × col-span-3` | `2 × 2` | `2 × 2` | 1 value each |
| **Needs your review** | `col-span-7` | `col-span-6` | `col-span-1` | 4 rows |
| **New results since last visit** | `col-span-5` | `col-span-6` | `col-span-1` | 4 rows |
| **Stale insights** | `col-span-5` | `col-span-6` | `col-span-1` | 3 rows |
| **Testing gaps (highest value)** | `col-span-7` | `col-span-6` | `col-span-1` | 4 rows |
| **Family questions waiting** | `col-span-4` | `col-span-3` | `col-span-1` | 3 rows |
| **Drafts & unreleased reports** | `col-span-4` | `col-span-3` | `col-span-1` | 3 rows |
| **Continue recent chats** | `col-span-4` | `col-span-6` | `col-span-1` | 3 rows |

---

## 2. The 6 Worklist Cards (Detailed Functional Spec)

### 2.1 Card 1 — *Needs your review* (Staged Ingestions)
Shows staged ingestion batches (`POST /v1/families/{id}/ingestions`) awaiting clinician approval or resolution.
- Displays: non-PHI family label (`F-042`), source format badge (`VCF`, `PED`, `CSV`, `JSON`, `FHIR`), compact diff summary (`+3 add · ~1 chg · -0 ret`), conflict epistemic mark (`◐` if true conflict, `●` if clean), validation status (`needs_review` / `needs_data`), and optional `2-key required` tag when `ret > 0`.
- One-click **`Review`** opens `/care/review?ingestion={id}` directly at the Diff & Conflict step.
- **Zero PHI rule**: Never displays patient full name, DOB, or raw variant strings inside the worklist preview—only labels and structural counts.

### 2.2 Card 2 — *New results since last visit*
Items committed since `user.last_today_visit_at` (with a calm `"Mark caught up"` micro-link when unread > 0).
- Displays `EpistemicBadge` dot (`●` verified present / `○` verified absent / `◐` conflicting), family label, member code (`II-2`), assay type (`Sanger` / `Panel v2`), and relative timestamp (`2h`).
- Clicking **`Open`** navigates to `/care/families/:id/ledger?highlight={version}`.

### 2.3 Card 3 — *Stale insights*
Surfaces families where the ledger version advanced (`v6 -> v7`) and background `insight_recompute` jobs haven't refreshed or need review.
- Shows version jump chip (`v6 → v7`), count of stale `P01–P16` findings, and up to 2 named pattern tags (`P02 skipped gen`, `P13 conflict`).
- **`Recompute`** triggers manual refresh / checks `GET /v1/admin/jobs` status and shows inline teal check once completed.

### 2.4 Card 4 — *Testing gaps with highest value*
Ranked by deterministic information gain from `F084` (`minimal_discriminating_test`) and `F085` (`test_gap_report`)—**never** LLM opinion!
- Each row shows: family label, recommended target (`II-2 mother`), suggested assay scope (`Panel SNV+del`), which hypotheses it separates (`XL recessive vs de novo`), and info-gain tier pill (`High` / `Medium`).
- Clicking **`Ask ->`** opens `/care/families/:id/chat` pre-loaded with `/plan What test separates the top hypotheses for @II-2?` (ready to submit, does not auto-fire).

### 2.5 Card 5 — *Family questions waiting*
Questions escalated by **Family Guide** from invited `PATIENT_MEDIATED` members because the question went beyond released content.
- Shows family label, truncated question text (sanitized), wait duration (`5h ago` — amber text `#92400E` if `> 24h`).
- Clicking **`Reply`** opens the Release Centre composer in draft mode; nothing is sent automatically without explicit release.

### 2.6 Card 6 — *Drafts & unreleased reports*
Saved report drafts or pending family release bundles.
- Clearly badges status: `Draft` (not shared) vs `Preview ready` (checked reading level).
- One-click opens `/care/families/:id/reports` with `Preview as family` one toggle away.

### 2.7 Transparent *"Why these?"* Ordering Popover
Clicking **`Why these?`** in the header opens a crisp glassmorphic popover explaining the exact deterministic ranking—no black-box AI scoring:

```text
+-------------------------------------------------------------------+
| Worklist ordering rules (deterministic)                      [×]  |
|-------------------------------------------------------------------|
| 1. Safety & Conflicts  — Pending ingestions with true conflicts   |
|    or retiring records (2-key) always rank first.                 |
| 2. Escalated Families  — Waiting family questions sorted oldest   |
|    first (> 24h highlighted amber).                               |
| 3. Ledger Freshness    — Families with new Tier-1 results since   |
|    your last visit (2026-12-28 17:40 UTC).                        |
| 4. Stale Detectors     — P01–P16 outputs computed at an older     |
|    ledger version than HEAD.                                      |
| 5. Information Gain    — Testing gaps ordered by F084 hypothesis- |
|    separation score (deterministic lattice entropy drop).         |
+-------------------------------------------------------------------+
```

---

## 3. Exact CSS / Tailwind Specs

```css
.today-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: var(--bento-gap);
  max-width: 1480px;
  margin-inline: auto;
  padding: 20px 24px 32px;
}
.kpi-tile {
  display: flex;
  flex-direction: column;
  gap: 4px;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  padding: 14px 16px;
  cursor: pointer;
  transition: border-color var(--dur-fast) var(--ease-clinical);
}
.kpi-tile:hover {
  border-color: var(--brand-200);
}
.kpi-tile[data-active="true"] {
  border-color: var(--brand-700);
  background: var(--portal-soft);
}
.kpi-tile__value {
  font-size: 26px;
  font-weight: 600;
  line-height: 1.1;
  color: var(--brand-900);
  font-variant-numeric: tabular-nums lining-nums;
}
.worklist-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}
.worklist-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 13px 16px;
  border-bottom: 1px solid var(--line);
}
.worklist-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  min-height: 52px;
  padding: 10px 16px;
  border-bottom: 1px solid #EEF3F9;
  transition: background-color var(--dur-fast) var(--ease-clinical);
}
.worklist-row:last-child { border-bottom: none; }
.worklist-row:hover { background: var(--brand-50); }
.worklist-row[data-selected="true"] {
  background: var(--portal-soft);
  box-shadow: inset 3px 0 0 var(--portal-accent);
}
.diff-micro {
  font-family: var(--font-mono);
  font-size: 11.5px;
  font-variant-numeric: tabular-nums;
  color: var(--ink-600);
}
.diff-micro .add { color: #0F766E; }
.diff-micro .chg { color: #92400E; }
.diff-micro .ret { color: #991B1B; }
```

---

## 4. TypeScript Prop & Data Contracts

```ts
export type WorklistCardKey =
  | 'review'
  | 'new_results'
  | 'stale_insights'
  | 'testing_gaps'
  | 'family_questions'
  | 'drafts';

export interface ReviewWorklistItem {
  ingestion_id: string;
  family_id: string;
  family_label: string;                // e.g. 'F-042' (never PHI name)
  format: 'vcf' | 'ped' | 'csv' | 'json' | 'fhir' | 'tsv';
  status: 'uploaded' | 'needs_review' | 'needs_data';
  added: number;
  changed: number;
  retired: number;
  has_true_conflict: boolean;
  requires_two_key: boolean;
  created_at_iso: string;
}

export interface NewResultItem {
  family_id: string;
  family_label: string;
  member_label: string;                // e.g. 'II-2'
  assay_label: string;                 // e.g. 'Sanger' | 'Panel v2'
  epistemic_state: EpistemicState;
  ledger_version: number;
  committed_at_iso: string;
}

export interface StaleInsightItem {
  family_id: string;
  family_label: string;
  computed_at_version: number;
  head_version: number;
  stale_count: number;
  sample_patterns: string[];           // e.g. ['P02 skipped gen', 'P13 conflict']
  job_status?: 'idle' | 'queued' | 'running' | 'completed';
}

export interface TestingGapItem {
  family_id: string;
  family_label: string;
  target_member_label: string;         // e.g. 'II-2'
  recommended_assay: string;           // e.g. 'Panel SNV+del'
  separates_label: string;             // e.g. 'XL recessive vs de novo'
  info_gain: 'high' | 'medium';
  function_source: 'F084' | 'F085';
}

export interface FamilyQuestionItem {
  thread_id: string;
  family_id: string;
  family_label: string;
  preview_text: string;                // Sanitized plain-language snippet
  waiting_since_iso: string;
  is_overdue: boolean;                 // > 24h
}

export interface DraftReportItem {
  report_id: string;
  family_id: string;
  family_label: string;
  title: string;
  kind: 'clinical_summary' | 'family_release';
  pending_block_count: number;
  updated_at_iso: string;
}

export interface TodayDashboardData {
  clinician_first_name: string;
  last_visit_iso: string;
  scope_filter: 'mine' | 'clinic' | 'flagged';
  reviews: ReviewWorklistItem[];
  new_results: NewResultItem[];
  stale_insights: StaleInsightItem[];
  testing_gaps: TestingGapItem[];
  family_questions: FamilyQuestionItem[];
  drafts: DraftReportItem[];
  recent_chats: Array<{ conversation_id: string; family_id: string; family_label: string; intent: string; ledger_version: number; updated_at_iso: string }>;
}
```

---

## 5. Interaction Flows

### 5.1 Triage-by-KPI Cross-Filtering
- Clicking the top **`NEEDS REVIEW (4)`** KPI tile activates `data-active="true"`, smoothly dims non-review cards to focus attention (or scrolls directly to the expanded Review card), and offers **`Show all cards`** reset chip.

### 5.2 Quick Keyboard Triage
- Pressing `J` / `K` steps highlight across visible worklist rows (`box-shadow: inset 3px 0 0 #1252B8`).
- Pressing `Enter` opens the highlighted row's primary target (Review / Ledger / Pedigree / Chat).
- Pressing `S` snoozes non-urgent Testing Gap reminders locally for the session (never suppresses critical conflicts or family questions!).

### 5.3 Inline Insight Recompute
- Clicking **`Recompute`** on a Stale Insights row disables that button, swaps label to `Queued...` with inline arc dot, tracks background job state via `GET /v1/admin/jobs`, and updates badge to teal `✓ Current at v7` once complete (or calm retry state on failure).

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Representation |
| :--- | :--- |
| **All Caught Up (Zero items)** | Calm centered white card with teal `●` checkmark emblem: *"Your worklist is clear — no pending ingestions, conflicts, or waiting family questions."* Secondary actions: `[Browse families]` `[Start an ingestion]`. |
| **Per-Card Empty** | Compact `68px` well inside the individual card (`"No new results since yesterday 17:40"`) — keeps grid geometry symmetrical. |
| **Initial Loading** | Exact-dimension shimmer skeleton mirroring the 4 KPI tiles + 6 bento cards (`CLS < 0.01`). |
| **Partial Card Error** | If one source fails (e.g., `insights` returns `502 E_TIER1`), **only that card** renders an inline amber error box with `Retry` + `request_id`; the other 5 cards stay fully usable! |
| **Offline** | Displays cached last-fetched worklist snapshot with muted `Cached at HH:MM` badge; disables `Recompute` and `Mark caught up`. |
| **Reduced Motion** | KPI hover border swaps immediately; row highlight rail snaps without slide; skeletons render static `#EEF4FC`. |

---

## 7. Keyboard Shortcuts

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| `J` / `K` | Today canvas | Move focus/selection down / up across worklist rows |
| `Enter` | Selected row | Open primary action route |
| `R` | Today canvas | Refresh worklist data |
| `W` | Today canvas | Open `"Why these?"` deterministic ordering popover |
| `1`–`4` | Today canvas | Jump/filter KPI ribbon buckets |
| `G` then `Q` | Global | Open full Review Queue |

---

## 8. WCAG 2.2 AA Rules

- **Semantic hierarchy**: Single `<h1>` (`Good morning, Dr. Nair`), each bento card uses `<h2>`, rows use semantic `<ul>`/`<li>` or clean button-inside-article layout (never nested `<button>` inside `<a>`!).
- **KPI tiles**: Rendered as real `<button aria-pressed={isActive}>` with complete screen-reader labels (`"Needs your review: 4 pending ingestions"`).
- **Status cues**: Overdue family questions combine amber color (`#92400E`) + clock icon + `"overdue"` text.
- **Responsive reflow**: At `320px` width (400% zoom), bento stacks to a crisp single column with zero horizontal scroll or clipped action buttons.

---

## 9. Backend API & Function Mappings

| Worklist Card / Control | Exact Backend Endpoint | F-Number / Source |
| :--- | :--- | :--- |
| Family scope list & counts | `GET /v1/families` | `F005`, `F024` (`verify_mvc_admissibility`) |
| Pending ingestions & diffs | `GET /v1/ingestions/{id}` | 6 parsers + `R1–R9` validators (staged diff summary) |
| Stale insights & detector tags | `GET /v1/families/{id}/insights?status=stale` | `P01–P16` detectors |
| Recompute job monitoring | `GET /v1/admin/jobs` | Background queue `insight_recompute` |
| Testing gaps ranking | Derived from `F084`, `F085` insight/run outputs | `F084` (`minimal_discriminating_test`), `F085` (`test_gap_report`) |
| Continue recent chats | `GET /v1/conversations?limit=5` | Encrypted owner-scoped conversation list |
| Family questions / drafts | **Companion Phase-3+ endpoints** (`/v1/family-questions`, `/v1/reports?status=draft`) | Gracefully shows empty/stub state if backend flags disabled |

---

## 10. Anti-Patterns to Avoid

1. **NO opaque "AI priority score 92/100"**: Worklist ordering must always be explainable via deterministic rules in `"Why these?"`.
2. **NO PHI leakage in worklist snippets**: Display family labels (`F-042`), member codes (`II-2`), and counts—never patient names or unredacted notes on a shared clinic screen.
3. **NO auto-firing Case Copilot runs from a worklist click**: Pre-fill the composer and let the clinician confirm sending.
4. **NO full-page failure when one widget fails**: Isolate errors per bento card so a slow insights endpoint never blocks pending ingestion reviews.
5. **NO snoozing true conflicts or 2-key retire approvals**: Safety-critical review items cannot be hidden by personal snooze controls.
6. **NO burying the `Mark caught up` action behind modals**: Single quiet inline click with Undo toast (`5s`).
7. **NO gamification or streak badges on a clinical dashboard**: Care is calm and professional—save streaks for GenInherit Learn!
8. **NO decorative charts with fake trend lines**: Show real tabular counts and diffs; never fabricate sparklines if historical metrics aren't computed.
9. **NO inconsistent row heights causing bouncy reflow**: Lock row min-height (`52px`) and cap rows per card with `"View all ->"`.
10. **NO mixing `RESEARCHER` aggregate metrics into a clinician's Today page**: Strictly scoped to assigned clinical families (`F002`, `F099`).

---

## 11. Deterministic Priority Ranking Rules & Sample Ordering Table

The `"Why these?"` popover reflects this exact deterministic comparator—reproducible across every page refresh:

```ts
export function compareWorklistUrgency(a: WorklistEntry, b: WorklistEntry): number {
  const rank = (e: WorklistEntry): number => {
    if (e.kind === 'review' && (e.has_true_conflict || e.requires_two_key)) return 1;
    if (e.kind === 'review' && e.status === 'needs_review') return 2;
    if (e.kind === 'family_question' && e.is_overdue) return 3;
    if (e.kind === 'new_result') return 4;
    if (e.kind === 'stale_insight') return 5;
    if (e.kind === 'testing_gap' && e.info_gain === 'high') return 6;
    if (e.kind === 'draft') return 7;
    return 8;
  };
  const diff = rank(a) - rank(b);
  if (diff !== 0) return diff;
  return new Date(a.timestamp_iso).getTime() - new Date(b.timestamp_iso).getTime(); // oldest first
}
```

### 11.1 Morning Clinic Scenario Walkthrough (Clinician Handoff)

| Time | Clinician Action on `/care/today` | Exact System Outcome |
| :-: | :--- | :--- |
| `08:30` | Opens Care -> lands on `/care/today` | Sees 4 KPI tiles (`4` reviews, `2` new results, `3` stale, `1` family question). |
| `08:31` | Presses `W` to inspect `"Why these?"` | Verifies `F-042` conflict review ranked #1 deterministically. |
| `08:32` | Presses `J` -> `Enter` on `F-042` review | Opens `/care/review?ingestion=ing_09a2` straight at Diff & Conflict panel. |
| `08:35` | Clicks `Recompute` on `F-019` stale card | Tracks `insight_recompute` background job via `/v1/admin/jobs`; flips teal when done. |
| `08:36` | Clicks `Ask ->` on `F-042` Testing Gap | Opens Case Copilot pre-filled with `@II-2` question; waits for clinician submit. |
| `08:38` | Clicks `Mark caught up` on New Results | Updates `last_today_visit_at` with 5s Undo toast; zero lost items. |

---

## 12. Mobile Reflow Wireframe (`< 768px`) & QA Checklist

```text
+-----------------------------------+
| Good morning, Dr. Nair  [Why?]    |
| Mon 29 Dec · 4 reviews · 2 new    |
+-----------------------------------+
| [NEEDS REVIEW 4] [NEW RESULTS 2]  |
| [STALE INS.   3] [FAMILY Qs   1]  |
+-----------------------------------+
| NEEDS YOUR REVIEW (4)             |
| F-042 · Lab B VCF      [Review ->]|
| +3 add · ~1 chg · ◐ conflict      |
|-----------------------------------|
| F-091 · Clinic PED     [Review ->]|
| +1 add · -2 ret · 2-key required  |
+-----------------------------------+
| NEW RESULTS (2)                   |
| ● F-018 · II-2 Sanger      2h ago |
+-----------------------------------+
```

### 12.1 Production QA / Acceptance Checklist
- [ ] Verify partial backend failure (`502` on `/insights`) isolates the error strictly inside the **Stale Insights** card while the other 5 cards render normally.
- [ ] Verify KPI ribbon filtering works with both click and keyboard `1`–`4` shortcuts (`aria-pressed="true"`).
- [ ] Verify overdue family questions (`> 24h`) display darkened amber text (`#92400E` `7.01:1` contrast) + clock icon + `"overdue"` word.
- [ ] Verify zero patient names, DOBs, or MRNs appear anywhere in DOM text on `/care/today`.
- [ ] Verify empty-state illustration uses pure crisp monochrome Care vector geometry—no decorative clutter.
- [ ] Verify `tabular-nums` prevents horizontal shift when `Stale insights` count drops `3 -> 2` after recompute.
- [ ] Verify responsive reflow down to `320px` displays single-column cards with zero horizontal scrolling.
- [ ] Verify `Mark caught up` Undo toast remains clickable for `5s` and properly restores the previous unread list on click.
- [ ] Verify `Continue recent chats` shows `vN` badge and marks older versions with subtle amber `outdated` micro-dot if ledger HEAD moved forward.

---

## 13. Canonical i18n Keys & Telemetry Events (Non-PHI Only)

| Key | English Copy (`en`) | Surface |
| :--- | :--- | :--- |
| `today.greeting` | `Good morning, {name}` | Header H1 (time-aware: afternoon/evening) |
| `today.why_these` | `Why these?` | Transparent ordering popover trigger |
| `today.caught_up` | `Your worklist is clear` | Global empty state |
| `today.card.review` | `Needs your review` | Card 1 header |
| `today.card.results` | `New results since last visit` | Card 2 header |
| `today.card.stale` | `Stale insights` | Card 3 header |
| `today.card.gaps` | `Testing gaps · highest value` | Card 4 header |
| `today.card.family_q` | `Family questions waiting` | Card 5 header |
| `today.card.drafts` | `Drafts & unreleased reports` | Card 6 header |

### 13.1 Safe Client Telemetry Events (No Family IDs or Text!)
- `care.today.viewed` (`{ scope_filter, card_count_nonzero }`)
- `care.today.kpi_filtered` (`{ bucket: 'review' | 'new_results' | 'stale' | 'family_q' }`)
- `care.today.why_popover_opened` (`{}`)
- `care.today.recompute_clicked` (`{ outcome: 'queued' | 'error' }`)
- `care.today.mark_caught_up` (`{ undone: boolean }`)

### 13.2 Snooze Guardrails Table
| Item Category | Snoozable? | Max Duration | Reason |
| :--- | :-: | :-: | :--- |
| Pending ingestion (`true_conflict` or `2-key`) | **No** | — | Patient-safety & audit integrity gate |
| Family question waiting (`> 24h` overdue) | **No** | — | Communication SLA |
| Stale insight (`P01–P16`) | Yes | End of day | Non-blocking until recompute |
| Testing gap suggestion (`F084`/`F085`) | Yes | 7 days | Optional next-visit planning |
| Draft report reminder | Yes | 24 hours | Clinician pacing control |


