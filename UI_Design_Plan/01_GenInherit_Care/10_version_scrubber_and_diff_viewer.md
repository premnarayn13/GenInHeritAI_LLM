# 10 — Version Scrubber & Diff Viewer (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode; timeline read-only history + immutable ingestion diff)
> **Routes**: Docked **Version Scrubber** (Pedigree Studio, Overview, Ledger, Top Bar `[v7]`) + full page `/care/families/:id/versions` + **Diff Viewer** inside Review Queue (`/care/review`)
> **Scope**: Interactive ledger time-travel slider re-rendering the entire active view `"as of vN"`, historical-mode warning banner, immutable version timeline (commits, authors, hashes, adapter versions), **answer freshness checker** (`"record has changed since"` + one-click re-run), structural **`DiffViewer`** (Added / Changed / Retired records + Notation-only vs True Conflict separation), and safe **Rollback** (creates new version `vN+1` with typed confirmation—never destructive rewrite!).
> **Ideology**: *"Clinical truth is append-only. You can always travel back to see exactly what we knew on the day a decision was made, and exactly what changed since."*
> **Backend anchor**: `GET /v1/families/{id}/versions`, `GET /v1/families/{id}/ledger?version=`, `GET /v1/families/{id}/pedigree?version=`, `GET /v1/ingestions/{id}`, `POST /v1/ingestions/{id}/commit` (`409 E_CONFLICT` optimistic lock!), `F022`, `F023` (`get_family_version_history`), `F105`.

---

## 1. Wireframes

### 1.1 Docked `VersionScrubber` (Time-Travel Bar)

```text
STATE A — AT LATEST HEAD (v7)
+---------------------------------------------------------------------------------------------------+
| [◷ Timeline]  v1 ───○───○───○───○───○───● v7 (Latest)   [29 Dec 2026 · +3 variants]  [Compare ▾]  |
|                     v2  v3  v4  v5  v6                                                            |
+---------------------------------------------------------------------------------------------------+

STATE B — TIME-TRAVELLING (v5 of 7 — UNMISTAKABLE AMBER HISTORICAL MODE!)
+---------------------------------------------------------------------------------------------------+
| [!] HISTORICAL VIEW · As of v5 of 7 (14 Nov 2026) — Read-only snapshot        [Jump to latest v7] |
+---------------------------------------------------------------------------------------------------+
| [◷ Timeline]  v1 ───○───○───○───●───○───○ v7            [v5 → v7 diff: +4 add · ~2 chg · -1 ret]  |
|               [◀ Prev]  [Play ▶]  [Next ▶]               [Compare v5 ↔ v7]     [Rollback to v5…]  |
+---------------------------------------------------------------------------------------------------+
```

- **Playback (`Play ▶`)**: Steps cleanly `v1 → v2 → ... → v7` at `1.2s` per version so a clinician in a case conference can watch a family's evidence evolve chronologically (disabled cleanly in `prefers-reduced-motion`).
- **Scrub notches**: Every version dot encodes commit magnitude via subtle vertical tick (`tall` = major variant/conflict change, `short` = metadata/phenotype add) + instant glassmorphic hover preview (`date`, `author`, `+3 / ~1 / -0`, `hash prefix`).

### 1.2 Timeline & Versions Full Page (`/care/families/:id/versions`)

```text
+---------------------------------------------------------------------------------------------------+
| Timeline & Versions · F-042                                 [Compare: v5 ▾ ↔ v7 ▾] [Export trail] |
| Append-only ledger history · 7 committed versions · BLAKE2b hash chain: ● Verified at 18:12 UTC   |
+---------------------------------------------------------------------------------------------------+
| VERSION LIST (left, 340px)             | DIFF VIEWER · v5 → v7 (right, flex-grow)                 |
|                                        |                                                          |
| ● v7  LATEST  · 29 Dec · Dr. M. Nair   | Summary:  +4 Added  ·  ~2 Changed  ·  -1 Retired         |
|   +3 variants, 1 conflict flagged      | Filter: [All (7)] [Added (4)] [Changed (2)] [Retired (1)]|
|   sha: 9a4f…c201   adapter: r152m-v3   |         [◐ True conflict (1)] [Notation-only (1)]        |
|   [Re-run 2 old answers at v7]         |----------------------------------------------------------|
|                                        | [+] ADDED — Variant · III-2                              |
| ○ v6  11 Dec · Dr. S. Patel            |   LMNA c.1621C>T   ● Verified present  Tier 1 · Lab B    |
|   +1 phenotype, notation normalized    |   Assay: Panel SNV/indel   (excludes exon del/CNV)       |
|   sha: 4e10…88af   [Compare to v7]     |                                                          |
|                                        | [~] CHANGED — Epistemic State · II-2                     |
| ◉ v5  SELECTED · 14 Nov · Dr. M. Nair  |   BEFORE (v5):  ◌ Unknown (untested, hatched)            |
|   -1 ghost node, +1 Sanger result      |   AFTER  (v7):  ◐ Conflicting (Lab A vs Lab B)           |
|   sha: 1b02…f73d   [Compare to v7]     |   [!] True biological conflict — NOT notation-only       |
|                                        |                                                          |
| ○ v4  02 Oct · Ingestion bot           | [✓] NOTATION-ONLY RESOLVED · III-1                       |
|   Initial pedigree commit (PED)        |   BEFORE (v5):  c.1521_1523delCTT (unnormalized)         |
|   sha: 7c88…01ae   [Compare to v7]     |   AFTER  (v7):  c.1521_1523del (MANE Select F035)        |
|                                        |                                                          |
| [View earlier: v3 · v2 · v1]           | [-] RETIRED — Ghost Node · II-4 (anecdote)               |
|                                        |   Superseded by Tier-1 clinic record (ref: ing_09a2)     |
|                                        |   Reason: "Confirmed maternal aunt never existed in chart"|
|                                        |----------------------------------------------------------|
|                                        | IMPACT ON ANSWERS & INSIGHTS                             |
|                                        | [!] 2 answers computed at v5 may be outdated:            |
|                                        |   • "How did III-1 inherit this?"  [Re-run at v7 ->]     |
|                                        |   • "Recurrence risk for II-2"     [Re-run at v7 ->]     |
+---------------------------------------------------------------------------------------------------+
```

### 1.3 Safe Rollback Modal (Creates New Version `v8` — Never Rewrites History!)

```text
+-------------------------------------------------------------------+
|  Rollback record state to v5 (creates NEW version v8)        [×]  |
|-------------------------------------------------------------------|
|  [i] Ledger history is immutable. Rolling back does NOT delete    |
|      v6 or v7. It commits a new version (v8) matching v5's state, |
|      preserves the full audit chain, and flags insights stale.    |
|                                                                   |
|  Impact preview:                                                  |
|   • 4 records added in v6–v7 will be marked retired in v8         |
|   • 1 retired ghost record from v5 will be restored               |
|   • 2-key approval policy: Required (second clinician sign-off)   |
|                                                                   |
|  Reason for rollback (logged in audit chain):                     |
|  +-------------------------------------------------------------+  |
|  | Lab B retracted II-3 result — sample swap confirmed.        |  |
|  +-------------------------------------------------------------+  |
|                                                                   |
|  Type  ROLLBACK F-042 TO V5  to confirm:                          |
|  +-------------------------------------------------------------+  |
|  |                                                             |  |
|  +-------------------------------------------------------------+  |
|                                                                   |
|  [ Cancel ]                  [ Commit rollback as v8 (disabled) ] |
+-------------------------------------------------------------------+
```

---

## 2. Structural `DiffViewer` Rules (Reused in Review Queue!)

The exact same `DiffViewer` component powers **two** workflows:
1. **Version compare** (`v5 ↔ v7` inside Timeline & Versions)
2. **Pre-commit ingestion review** (`HEAD v7 ↔ staged ingestion ing_09a2` inside Review Queue)

### 2.1 Four Visual Diff Categories (Never Color Alone!)

| Category | Prefix Glyph | Border / Rail | Soft Surface Tint | Meaning |
| :--- | :-: | :--- | :--- | :--- |
| **Added** | `[+]` | `3px solid #0D9488` | `rgba(13,148,136,0.06)` | New person, variant, phenotype, or evidence row |
| **Changed** | `[~]` | `3px solid #2F7BEA` | `#F2F7FE` | Field or epistemic state mutated (shows exact **Before → After** pair with epistemic glyphs!) |
| **Retired** | `[-]` | `3px solid #DC2626` | `rgba(220,38,38,0.05)` | Soft-retired record (preserved forever in prior versions; triggers **2-key warning** if policy enabled!) |
| **Notation-only** | `[✓]` | `3px solid #7C92B0` | `#F8FAFC` | Harmless HGVS normalization (`F035–F037`) separated cleanly from true biological conflicts |

### 2.2 Split vs Unified Diff Toggle
- **Unified** (default, best for compact screens & drawer): Stacked `BEFORE` / `AFTER` micro-rows.
- **Side-by-Side** (`xl >= 1280px`): Two locked synchronized columns (`v5` left, `v7` right) with hairline gutter highlighting exact changed epistemic badge.
- **Privacy guarantee in validation issues**: When showing ingestion `R1–R9` validation errors, displays **JSON path + rule code only** (e.g., `$.individuals[2].birth_year · R4_AGE_ORDER`), **never** echoing raw uploaded PHI values!

### 2.3 Optimistic Lock Conflict (`409 E_CONFLICT`) UX
If two clinicians open staged ingestion `ing_09a2` against `v7` and Clinician A commits `v8` first, Clinician B clicking Commit receives HTTP `409 E_CONFLICT`. The UI immediately displays a calm banner:
> *"Another update committed **v8** while you were reviewing this ingestion against **v7**. Review the refreshed diff against v8 before committing."* — **`[Refresh diff vs v8]`** (never silently overwrites!).

---

## 3. Exact CSS / Tailwind Specs

```css
.scrubber-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 14px;
  padding: 10px 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
}
.scrubber-bar[data-historical="true"] {
  background: #FFFBF0;
  border-bottom-color: #F5D08A;
}
.scrubber-historical-banner {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 7px 16px;
  background: var(--status-warn-soft);
  border-bottom: 1px solid #F5D08A;
  color: var(--status-warn-text);
  font-size: 12.5px;
  font-weight: 600;
}
.scrubber-track {
  position: relative;
  display: flex;
  align-items: center;
  flex: 1;
  min-width: 220px;
  height: 28px;
}
.scrubber-range {
  width: 100%;
  accent-color: var(--brand-700);
  cursor: pointer;
}
.scrubber-bar[data-historical="true"] .scrubber-range {
  accent-color: var(--status-warn);
}
.diff-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-ctrl);
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.diff-card[data-kind="added"]         { box-shadow: inset 3px 0 0 var(--status-ok); }
.diff-card[data-kind="changed"]       { box-shadow: inset 3px 0 0 var(--brand-500); }
.diff-card[data-kind="retired"]       { box-shadow: inset 3px 0 0 var(--status-danger); background: #FEFBFB; }
.diff-card[data-kind="notation_only"] { box-shadow: inset 3px 0 0 var(--epistemic-unknown); background: #F8FAFC; }
.diff-card[data-conflict="true"]      { border-color: var(--status-warn); background: #FFFDF7; }
.diff-glyph {
  display: inline-grid;
  place-items: center;
  width: 20px;
  height: 20px;
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
}
.version-stale-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 9px;
  border-radius: var(--radius-pill);
  background: var(--status-warn-soft);
  border: 1px solid var(--status-warn);
  color: var(--status-warn-text);
  font-size: 11.5px;
  font-weight: 600;
}
```

---

## 4. TypeScript Prop & Data Contracts

```ts
export interface LedgerVersionSummary {
  version: number;
  parent_version: number | null;
  version_hash: string;                // Immutable hash from backend
  committed_at_iso: string;
  committed_by_label: string;          // Clinician name or 'Ingestion bot'
  commit_note: string;
  source_ingestion_id?: string;
  adapter_version?: string;            // e.g. 'r152m-v3'
  delta_counts: {
    added: number;
    changed: number;
    retired: number;
    notation_only: number;
    true_conflicts: number;
  };
  linked_answer_count_at_version: number;
}

export type DiffEntryKind = 'added' | 'changed' | 'retired' | 'notation_only';

export interface DiffEntry {
  id: string;
  kind: DiffEntryKind;
  entity_type: 'individual' | 'variant' | 'phenotype' | 'evidence' | 'edge';
  entity_label: string;                // e.g. 'II-2' or 'LMNA c.1621C>T'
  is_true_conflict: boolean;
  summary: string;
  before?: {
    epistemic_state?: EpistemicState;
    text: string;
    assay_scope?: string;
  };
  after?: {
    epistemic_state?: EpistemicState;
    text: string;
    assay_scope?: string;
  };
  reason?: string;                     // Mandatory for retired records
  json_path?: string;                  // Safe non-PHI path e.g. '$.variants[0].hgvs'
}

export interface DiffViewerProps {
  mode: 'version_compare' | 'ingestion_review';
  fromLabel: string;                   // e.g. 'v5'
  toLabel: string;                     // e.g. 'v7' or 'Staged ing_09a2'
  entries: DiffEntry[];
  layout: 'unified' | 'side_by_side';
  activeFilter: 'all' | DiffEntryKind | 'true_conflict';
  optimisticConflict?: { headVersion: number; onRefreshDiff: () => void };
  onFilterChange: (f: 'all' | DiffEntryKind | 'true_conflict') => void;
  onLayoutChange: (l: 'unified' | 'side_by_side') => void;
  onOpenInLedger?: (entityLabel: string, version: number) => void;
}

export interface VersionScrubberProps {
  versions: LedgerVersionSummary[];
  viewingVersion: number;
  headVersion: number;
  isPlaying: boolean;
  onChangeVersion: (v: number) => void;
  onTogglePlay: () => void;
  onJumpToLatest: () => void;
  onOpenCompare: (fromV: number, toV: number) => void;
  onRequestRollback: (targetV: number) => void;
}

export interface AnswerFreshnessNotice {
  run_id: string;
  question_preview: string;
  computed_at_version: number;
  current_head_version: number;
  onRerunAtHead: (runId: string) => void;
}
```

---

## 5. Interaction Flows

### 5.1 Atomic Page Time-Travel
1. Clinician drags scrubber thumb (or clicks notch `v5`).
2. `viewingVersion` updates in URL query string (`?version=5` — shareable bookmarkable link to exact historical truth!).
3. Header badge shifts to amber `v5 · Historical`; amber banner drops cleanly below Top Bar.
4. Pedigree Studio, Ledger, Overview, and Insights re-fetch atomically with `?version=5`; any assistant answers computed at `v5` stay crisp while answers from `v7` note `"Computed after v5"`.
5. Clicking **`Jump to latest v7`** clears `?version` and restores normal Care blue chrome immediately.

### 5.2 Re-Running an Outdated Answer (`"Record has changed since"`)
- Any assistant answer card computed at `v5` when HEAD is `v7` automatically displays a subtle inline pill: **`Record changed (v5 → v7)` · `[Re-run at v7]`**.
- Clicking **`Re-run at v7`** launches a fresh streaming run anchored to `v7` (keeping the old `v5` answer intact in the thread for audit comparison!).

### 5.3 Typed Confirmation Rollback
- Submit button stays disabled until the clinician types **exact phrase** (`ROLLBACK F-042 TO V5`) *and* enters a non-empty reason (min `12` chars).
- On success, backend creates immutable version `v8` (never deletes `v6`/`v7`!), logs `F105 audit_logger`, and triggers `insight_recompute` queue job.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Behaviour |
| :--- | :--- |
| **Single Version (`v1` only)** | Scrubber hides playback & Compare controls gracefully; displays calm note: *"Initial version v1 — future approved ingestions will appear here."* |
| **Zero Diff Between Versions** | Inside DiffViewer: `"No structural record changes between v4 and v5 (metadata / hash check only)."` |
| **Loading Version Snapshot** | Keeps previous version softly dimmed (`opacity: 0.65`) with slim top `#2F7BEA` progress hairline while fetching `?version=N` (avoids jarring blank flicker!). |
| **`409 E_CONFLICT` Optimistic Lock** | Calm amber inline banner with `[Refresh diff vs v8]`; preserves reviewer notes so nothing typed is lost. |
| **Hash-Chain Warning** | If `GET /v1/admin/audit/verify` flags anomaly, renders red banner (`#991B1B`) instructing admin investigation (never hides!). |
| **Offline** | Disables `Play`, uncached historical fetches, and `Rollback`; already-visited versions scrub smoothly from memory. |
| **Reduced Motion** | Disables smooth scrubber thumb inertia, hides auto-play crossfade (jumps crisply per `1.2s` tick or manual step only). |

---

## 7. Keyboard Shortcuts

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| `←` / `→` | Focused `VersionScrubber` slider | Step back / forward 1 version |
| `Home` / `End` | Focused `VersionScrubber` slider | Jump to `v1` / latest `HEAD` |
| `Space` | Focused `VersionScrubber` | Toggle `Play ▶` / `Pause` playback |
| `D` | Timeline & Versions page | Toggle `Unified` ↔ `Side-by-Side` diff |
| `J` / `K` | DiffViewer | Jump to next / previous changed record |
| `Escape` | Historical banner / Modal | Close rollback modal (keeps `?version` safe) |

---

## 8. WCAG 2.2 AA Rules

- **Slider semantics**: Uses native `<input type="range" min={1} max={headVersion} aria-label="Ledger version timeline" aria-valuetext="Version 5 of 7, 14 November 2026, 1 Sanger result added">` for effortless AT scrubbing.
- **Diff announcements**: Each diff card includes explicit screen-reader prefix (`"Added:"`, `"Changed:"`, `"Retired:"`, `"Notation only resolved:"`) plus exact `Before` / `After` labels—never relying on green/red tint alone!
- **Rollback modal**: Proper `role="alertdialog" aria-modal="true"` with focus trapped and restored cleanly to trigger button on cancel.
- **Live stale announcement**: When scrubbing enters historical mode, emit one polite announcement: `"Viewing historical ledger version 5 of 7, read-only."`

---

## 9. Backend API & Function Mappings

| Feature | Exact Endpoint | F-Number / Contract |
| :--- | :--- | :--- |
| Version history list & hashes | `GET /v1/families/{id}/versions` | `F023` (`get_family_version_history`) |
| Historical ledger snapshot | `GET /v1/families/{id}/ledger?version={N}` | `F013`, `F020`, `F021`, `F022` |
| Historical pedigree snapshot | `GET /v1/families/{id}/pedigree?version={N}` | `F025`, `F030`, `F091` |
| Ingestion pre-commit diff & issues | `GET /v1/ingestions/{id}` | 6 parsers + `R1–R9` validators (JSON path only!) |
| Optimistic-locked commit | `POST /v1/ingestions/{id}/commit` (`{expected_parent_version}`) | Returns `vN+1` or `409 E_CONFLICT`; enqueues `insight_recompute` |
| Audit chain verification badge | `GET /v1/admin/audit/verify` | BLAKE2b hash-chain check (`F105`) |
| **Companion Phase-3+ gap** | Dedicated `POST /v1/families/{id}/rollback` | Creates compensating `vN+1` commit + optional 2-key approval workflow |

---

## 10. Anti-Patterns to Avoid

1. **NO destructive history rewriting ("Delete v7")**: Rollback *always* commits a compensating new version `vN+1`.
2. **NO silent historical browsing**: Never let a clinician look at `v5` without the unmistakable amber `HISTORICAL VIEW` strip + top bar pill!
3. **NO echoing raw PHI values in ingestion validation diffs**: Display JSON paths (`$.individuals[2].birth_year`) and rule codes (`R4`) only.
4. **NO burying `409 E_CONFLICT` behind a generic toast**: Force explicit diff refresh against the new `HEAD` version before committing.
5. **NO mixing `Notation-only` formatting changes with `True conflicts`**: Visually separate resolved HGVS normalization (`[✓]`, slate) from biological disagreement (`[◐]`, amber).
6. **NO skipping typed confirmation on Rollback**: Prevent accidental clicks from retiring committed clinical evidence.
7. **NO losing the `?version=N` link on copy/share**: Keep the viewed version serialized in URL state for reproducible case conferences.
8. **NO unlabelled red/green diff lines**: Always pair `[+] / [~] / [-] / [✓]` glyphs, left border rails, and text prefixes.
9. **NO deleting old `v5` answers when re-running at `v7`**: Append the refreshed `v7` answer below so the audit trail shows how conclusions evolved.
10. **NO flashing blank canvases while scrubbing**: Dim the existing view softly during the fetch and swap cleanly once ready.

---

## 11. Side-by-Side Diff Wireframe & Real REST Payloads

### 11.1 Side-by-Side Desktop Layout (`xl >= 1280px`, `[Unified | Side-by-Side]`)

```text
+--------------------------------------------------+--------------------------------------------------+
| BEFORE · v5 (14 Nov 2026)                        | AFTER · v7 (29 Dec 2026)                         |
|--------------------------------------------------|--------------------------------------------------|
| [~] II-2 · LMNA c.1621C>T                        | [~] II-2 · LMNA c.1621C>T      [◐ TRUE CONFLICT] |
|     ◌ Unknown (untested, hatched)                |     ◐ Conflicting (Lab A het vs Lab B WT)        |
|     No assay on file                             |     Lab A Panel (T1) vs Lab B Sanger (T1)        |
|--------------------------------------------------|--------------------------------------------------|
| [✓] III-1 · Notation                             | [✓] III-1 · Notation (resolved, F035)            |
|     c.1521_1523delCTT (raw upload)               |     c.1521_1523del (MANE Select NM_000492.4)     |
|--------------------------------------------------|--------------------------------------------------|
| [—] III-2 · Variant                              | [+] III-2 · Variant                              |
|     (not present in v5)                          |     LMNA c.1621C>T  ● Verified present (Tier 1)  |
|--------------------------------------------------|--------------------------------------------------|
| [-] II-4 · Ghost Node (anecdote)                 | [—] II-4 · Retired in v7                         |
|     ⬚ Family anecdote ("possible fainting")      |     Superseded by clinic chart (ing_09a2)        |
+--------------------------------------------------+--------------------------------------------------+
```

### 11.2 Sample `POST /v1/ingestions/{id}/commit` & `409 E_CONFLICT` Payloads

```json
// Request
{ "expected_parent_version": 7 }

// 409 Conflict (RFC 9457 — concurrent clinician committed v8!)
{
  "type": "https://geninherit.local/errors/E_CONFLICT",
  "title": "Family ledger advanced since review began",
  "status": 409,
  "detail": "Expected parent version 7, but current HEAD is version 8. Refresh diff before committing.",
  "code": "E_CONFLICT",
  "request_id": "req_01JZ04CC9812AA"
}
```

### 11.3 Sample `GET /v1/families/{id}/versions` Response Item

```json
{
  "version": 7,
  "parent_version": 6,
  "version_hash": "9a4f8b21c90e4a12dd81c20177a9e10b",
  "committed_at_iso": "2026-12-29T17:48:02Z",
  "committed_by_label": "Dr. M. Nair",
  "commit_note": "Lab B targeted panel ingested; true conflict flagged on II-2.",
  "source_ingestion_id": "ing_09a2",
  "adapter_version": "r152m-v3",
  "delta_counts": {
    "added": 3,
    "changed": 1,
    "retired": 1,
    "notation_only": 1,
    "true_conflicts": 1
  },
  "linked_answer_count_at_version": 2
}
```

---

## 12. Answer Freshness Banner & Production QA Checklist

### 12.1 Inline Answer Stale Banner (Shown Inside Older Chat Answers)

```text
+---------------------------------------------------------------------------------------------------+
| [!] Record has changed since this answer (computed at v5 · HEAD is v7)              [Re-run at v7]|
+---------------------------------------------------------------------------------------------------+
```

Clicking **`Re-run at v7`** keeps the original `v5` message frozen verbatim above for audit traceability and appends a fresh live streaming run (`PonderingPanel`) anchored to `v7`.

### 12.2 Production QA / Acceptance Checklist
- [ ] Verify scrubbing to `v5` updates URL (`?version=5`), Top Bar pill (`v5 · Historical` amber), Overview, Pedigree, and Ledger atomically.
- [ ] Verify `Home` / `End` / `←` / `→` keys navigate scrubber thumb with complete `aria-valuetext` description.
- [ ] Verify `DiffViewer` separates `[✓] Notation-only` from `[◐] True conflict` into distinct filter pills.
- [ ] Verify ingestion `R1–R9` validation errors display JSON paths (`$.individuals[2].birth_year`) and never echo uploaded PHI values.
- [ ] Verify `409 E_CONFLICT` preserves reviewer comments and provides one-click `[Refresh diff vs v8]`.
- [ ] Verify Rollback modal refuses submit until **both** exact typed phrase (`ROLLBACK F-042 TO V5`) **and** non-empty reason (`>= 12` chars) are provided, and clearly explains it commits **new version `v8`**.
- [ ] Verify `Play ▶` playback stops automatically at `HEAD`, pauses on `Space`, and respects `prefers-reduced-motion: reduce`.
- [ ] Verify audit chain badge turns red with explicit warning copy if `GET /v1/admin/audit/verify` reports integrity mismatch.
- [ ] Verify Side-by-Side diff gracefully falls back to `Unified` stacked mode below `1280px` with zero horizontal clipping.

