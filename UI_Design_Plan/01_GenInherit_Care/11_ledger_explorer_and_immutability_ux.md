# 11 — Ledger Explorer & Immutability UX

```text
==============================================================================================================
 DOCUMENT : 11_ledger_explorer_and_immutability_ux.md
 PORTAL   : GenInherit Care (Clinician Mode — /care/families/:id/ledger)
 IDEOLOGY : "The Case Room" — every fact carries its assay scope, tier, source, and epistemic state.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : GET /v1/families/{id}/ledger?version=, GET /v1/families/{id}/versions, F013–F024, F038, F043
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Design Stance

The **Ledger Explorer** is the authoritative, read-only record room of a family inside **GenInherit Care**. Whereas the Pedigree Studio answers *"who is connected to whom and how does the trait travel?"*, the Ledger answers *"exact record by exact record, what did we actually verify, what was never tested, what conflicts, and under what laboratory assay scope does each statement hold?"*

Clinicians must trust that no stray click can mutate clinical evidence. Therefore, **immutability is a first-class visual affordance**, not a footnote:

1. **No Edit-in-Place, Ever.** Every table row, detail drawer, and cell carries zero inline `<input>` or edit pencil affordances. A subtle hairline lock glyph (`Lock`) sits in the ledger toolbar paired with the explicit action pill **`+ Propose changes via Ingestion`** (linking to Doc 15).
2. **Epistemic Precision.** Every record row renders its exact epistemic badge:
   - `●` **Verified present** (`#1252B8` solid circle) — confirmed by assay or verified clinical observation.
   - `○` **Verified absent** (`#FFFFFF` fill, `1.5px #1252B8` ring) — assayed and negative within documented `assay_scope`.
   - `◌` **Unknown** (`STRICT_UNKNOWN`, dotted ring + `45°` grey-blue diagonal hatch `#DCE5F1`/`#7A8798`) — **never** rendered as hollow ring or blank cell. Subtype badge clarifies *never tested*, *uninformative*, *declined*, or *pending*.
   - `◐` **Conflicting** (`#D97706` amber zigzag split ring) — two records disagree (true conflict vs notation-only conflict surfaced distinctly).
   - **Inferred** (half-filled blue-white gradient + micro probability bar) — never stored inside the verified ledger itself; only shown as a ghosted reference chip linking out to *Risk & Tests* (Doc 13).
   - `⬚` **Ghost** (dashed `#7A8798` ring, `60%` opacity) — unverified anecdote; segregated to an explicit filter chip and visually dimmed.
3. **Assay-Scope Honesty.** A `○` Verified absent variant row from a targeted SNV panel **must** surface its limitation inline (e.g., `SNV/indel only · excludes exon CNV`) so clinicians never mistake a negative panel for whole-locus exclusion.
4. **Version-Locked Snapshot.** The entire Ledger Explorer is strictly bound to one immutable integer version (`vN`) and its BLAKE2b hash prefix, controlled through the header **Version Scrubber** and reflected in the URL (`?version=7`).

---

## 2. Route, Shell Integration & Layout Architecture

- **Primary Route:** `/care/families/:familyId/ledger`
- **Query Parameters (canonical, shareable, deep-linkable):**
  - `tab=people|variants|phenotypes|evidence` (default: `people`)
  - `version=<int>` (defaults to latest committed version)
  - `state=ALL|VERIFIED_PRESENT|VERIFIED_ABSENT|STRICT_UNKNOWN|CONFLICTING|GHOST`
  - `tier=ALL|T1|T2|T3`
  - `q=<label_or_token>` (never free-text PHI in global search)
  - `selected=<record_id>` (opens the spring Provenance Context Drawer)
  - `sort=<col>:<asc|desc>`
- **Density Mode:** Care Compact (`14px` body, `36px` dense row height, `tabular-nums` on every numeric/year/version/hash column).
- **Header Pill:** Persistent `SYNTHETIC DATA` pill (`#EBF3FF` bg, `1px solid #C9DEFB`, `#0A2A5E` ink) until real deployment flag disables it.

### 2.1 High-Fidelity ASCII Wireframe — Desktop (1440px)

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [FAM-042 Smith-Cohort v] [v7 · a91f0c ▾] [Admissibility: PASS]  [Ctrl+K] [SYNTHETIC] |
+------------+-----------------------------------------------------------------------+-----------------------+
| SIDEBAR    | LEDGER EXPLORER — Family Ledger (Immutable Record)                    | CONTEXT DRAWER (380px)|
|            | --------------------------------------------------------------------- | [X] Close             |
| Work       | [ 🔒 Read-only snapshot v7 (committed 2026-04-12 09:14 UTC) ]         |                       |
|  Today     | [ Version Scrubber: v1 ●───●───●───●───●───●───◉ v7  Compare v ]     | PROVENANCE CHAIN      |
|  Families  |                                     [+ New Version via Ingestion ->]  | VAR-III-1-LMNA-001    |
|  Case chat |                                                                       | --------------------- |
|  Review q. | +-- BENTO SUMMARY STRIP (4 cards, 1px #DCE5F1, radius 10px) --------+ | ● VERIFIED PRESENT    |
|            | | People: 14          | Variants: 22      | Unknowns: 9   | Conf: 1 | | Tier: T1 · Clinical   |
| Family     | | ● 6  ○ 4  ◌ 3  ⬚ 1 | ● 11  ○ 7  ◌ 4   | 40.9% of loci | 1 true  | | Assay: NGS Panel v4   |
|  Overview  | +-------------------------------------------------------------------+ | Scope: SNV/indel only |
|  Pedigree  |                                                                       | ! Excludes CNV/del    |
| >Ledger    | TABS: [ People (14) ] [* Variants (22) *] [ Phenotypes (31) ] [Ev(9)] |                       |
|  Insights  | --------------------------------------------------------------------- | RECORD LINEAGE        |
|  Risk      | FILTER BAR:                                                           | ▸ Ingestion: ING-204  |
|  Timeline  | [Search ID / HGVS / HPO...] [State: All v] [Tier: All v] [Assay v]    | ▸ Lab: AcmeDx (CLIA)  |
|  Reports   | Quick chips: [◌ Unknowns only (4)] [◐ Conflicts (1)] [⬚ Ghosts]       | ▸ Build: GRCh38       |
|            | [Export CSV (safe)] [Toggle Columns] [ Density: Compact v ]           | ▸ MANE: NM_170707.4   |
| Admin      | --------------------------------------------------------------------- | ▸ Hash: 8b2e...41fd   |
|  Audit     | ☐ | State     | Person | Gene/HGVS       | Zyg  | Tier | Assay Scope  |                       |
|  Settings  | --+-----------+--------+-----------------+------+------+--------------| ASSAY LIMITATIONS     |
|            | ☐ | ● Present | III-1  | LMNA c.1521G>A  | HET  | T1   | SNV/indel*   | • Does not detect     |
|            | ☐ | ○ Absent  | II-2   | LMNA c.1521G>A  | WT   | T1   | SNV/indel*   |   deep intronic SV    |
|            | ☐ | ◌/// Unk  | II-3   | LMNA (not test) | UNK  | —    | Not assayed  | • Homology: SAFE      |
|            | ☐ | ◐ Confl.  | II-1   | LMNA c.1521G>A  | HET? | T1/2 | Exome vs PCR |                       |
|            | ☐ | ● Present | I-1    | LMNA c.1521G>A  | HET  | T2   | Sanger       | VERSION ORIGIN        |
|            | ☐ | ◌/// Unk  | III-2  | [Ghost: unv.]   | UNK  | —    | Anecdotal    | Added in v3 (2026-01) |
|            | --------------------------------------------------------------------- | [Open on Pedigree]    |
|            | Showing 1–22 of 22 · Row click = provenance · 0 inline edits allowed  | [Ask Case Copilot]    |
+------------+-----------------------------------------------------------------------+-----------------------+
| ASSISTANT DOCK: [Ask Case Copilot about v7 ledger... (Ctrl+/)]  [@III-1] [#LMNA] [/hunt conflicts] [Quick v]|
+------------------------------------------------------------------------------------------------------------+
```

### 2.2 Bento Summary Strip — Exact Specification

| Bento Card | Primary Metric (`24px`, `tabular-nums`) | Breakdown Micro-Row (`12px`) | Click Action |
| :--- | :--- | :--- | :--- |
| **People** | Total non-ghost individuals | `●` affected, `○` unaffected, `◌` unknown, `⬚` ghost count | Switches to `People` tab |
| **Variants** | Total variant observation rows | `●` present, `○` absent, `◌` unknown, `◐` conflicting | Switches to `Variants` tab |
| **Unknowns** | Count & `%` of `STRICT_UNKNOWN` loci | Top subtype pill (e.g., `6 never tested`) | Filters current tab to `STRICT_UNKNOWN` |
| **Conflicts & Admissibility** | Active conflicts count + MVC status pill | `True: N · Notation-only: M` | Filters to `CONFLICTING` + opens conflict banner |

### 2.3 Exact Wireframe — People / Phenotypes / Evidence Tabs

```text
PEOPLE TAB COLUMNS:
+-----------+--------+-----+-----------+---------+--------+------+----------+-----------+--------------+
| State     | ID     | Sex | Karyotype | Status  | Born   | Gen  | Proband  | Variants  | Last Ev.     |
| ● Present | III-1  | M   | 46,XY     | AFFECT. | 2004   | III  | ★ Index  | ●1 ○0 ◌0  | 2026-03-18   |
| ◌/// Unk  | II-3   | F   | 46,XX     | UNKNOWN | 1974   | II   | —        | ●0 ○0 ◌2  | Never tested |
| ⬚ Ghost   | III-2  | U   | —         | UNKNOWN | —      | III  | —        | Anecdotal | Verbal note  |

PHENOTYPES TAB COLUMNS:
+-----------+--------+------------+-----------------------+-------+--------+------+-----------+--------+
| State     | Person | HPO ID     | Feature Label         | Onset | Age    | Tier | Source    | Since  |
| ● Present | III-1  | HP:0001639 | Hypertrophic cardiomy.| 18 y  | 22 y   | T1   | Echo rep. | v3     |
| ○ Absent  | II-2   | HP:0001639 | Hypertrophic cardiomy.| —     | 51 y   | T1   | Normal ec.| v5     |
| ◌/// Unk  | II-3   | HP:0001639 | Hypertrophic cardiomy.| —     | —      | —    | No exam   | v1     |

EVIDENCE TAB COLUMNS:
+--------+------+------------+--------------+------------+--------------------------+--------+-----------+
| Ev. ID | Tier | Lab ID     | Assay Type   | Report Date| Assay Scope (Exclusions) | Linked | Hash      |
| EV-011 | T1   | LAB-ACME-1 | NGS Panel v4 | 2026-03-18 | SNV/indel · ⚠ No CNV     | 6 rows | 4c91…d2a  |
| EV-014 | T2   | LAB-EXT-09 | Sanger       | 2026-02-02 | Targeted exon 9 only     | 2 rows | 9e02…77b  |
| EV-019 | T3   | SELF-REP   | Verbal hist. | 2025-11-11 | Anecdotal (ghost-only)   | 1 row  | 11f4…c80  |
```

---

## 3. Epistemic Visual System & Immutability Lock Banner

The Ledger Explorer implements the strictest epistemic rendering across the entire platform. **Color is never the sole indicator** — every state combines unique glyph geometry, CSS background fill/pattern, and text label.

### 3.1 Exact CSS Custom Properties & Tailwind Tokens

```css
/* GenInherit Care — Ledger Explorer Tokens (shared locked design system) */
:root {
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

  --status-ok:     #0D9488;
  --status-warn:   #D97706;
  --status-danger: #DC2626;

  /* Care portal accent */
  --portal-accent:        #1252B8;
  --portal-accent-bright: #2F7BEA;
  --portal-soft:          #EBF3FF;

  /* Unknown diagonal hatch pattern — MUST NEVER resemble Verified Absent */
  --epistemic-unknown-hatch: repeating-linear-gradient(
    -45deg,
    #EEF3F9,
    #EEF3F9 3px,
    #DCE5F1 3px,
    #DCE5F1 6px
  );

  /* Conflict zigzag indicator border */
  --epistemic-conflict-bg: #FEF6E7;
  --epistemic-conflict-border: #D97706;
}

.ledger-row-unknown {
  background-image: var(--epistemic-unknown-hatch);
}

.ledger-row-conflict {
  background-color: var(--epistemic-conflict-bg);
  box-shadow: inset 3px 0 0 var(--epistemic-conflict-border);
}

.ledger-row-ghost {
  opacity: 0.65;
  border-bottom: 1px dashed var(--ink-400);
}

.ledger-immutability-bar {
  background: var(--brand-50);
  border: 1px solid var(--brand-200);
  border-radius: 10px;
  color: var(--brand-900);
}

.ledger-drawer-overlay {
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(12px);
  border-left: 1px solid var(--line);
  box-shadow: -8px 0 28px rgba(10, 42, 94, 0.08);
}

.ledger-table-num {
  font-variant-numeric: tabular-nums;
  font-feature-settings: "tnum" 1, "zero" 1;
}

.ledger-mono {
  font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
  font-size: 12.5px;
  letter-spacing: -0.01em;
}
```

### 3.2 Tailwind Utility Recipes

| Element | Tailwind Classes |
| :--- | :--- |
| Page Canvas | `bg-[#F2F7FE] min-h-screen text-[#0F1B2D] font-sans text-[14px] leading-[1.45]` |
| Bento Card | `bg-white border border-[#DCE5F1] rounded-[10px] px-4 py-3 flex flex-col gap-1` |
| Active Tab | `border-b-2 border-[#1252B8] text-[#0A2A5E] font-semibold bg-[#EBF3FF]/60 px-3 py-2` |
| Inactive Tab | `border-b-2 border-transparent text-[#4A5A70] hover:text-[#0F1B2D] hover:bg-[#F2F7FE] px-3 py-2` |
| Table Wrapper | `bg-white border border-[#DCE5F1] rounded-[10px] overflow-hidden` |
| Table Header Cell | `bg-[#F2F7FE] text-[#4A5A70] text-[12px] font-semibold uppercase tracking-[0.04em] border-b border-[#DCE5F1] h-9 px-3 sticky top-0 z-10` |
| Compact Data Cell | `h-9 px-3 border-b border-[#DCE5F1] text-[14px] align-middle whitespace-nowrap` |
| Immutability Pill | `inline-flex items-center gap-1.5 px-2.5 py-1 rounded-[8px] bg-[#EBF3FF] border border-[#C9DEFB] text-[#0A2A5E] text-[12px] font-medium` |
| Historical Version Banner | `bg-[#FEF6E7] border border-[#D97706]/40 text-[#0F1B2D] rounded-[8px] px-3 py-2 flex items-center justify-between` |
| Glassmorphic Provenance Popover | `bg-white/92 backdrop-blur-md border border-[#DCE5F1] rounded-[10px] shadow-[0_12px_32px_rgba(10,42,94,0.12)] p-3 w-[320px]` |

---

## 4. TypeScript Prop & Data Contracts

```ts
export type EpistemicState =
  | 'VERIFIED_PRESENT'
  | 'VERIFIED_ABSENT'
  | 'STRICT_UNKNOWN'
  | 'CONFLICTING';

export type UnknownSubtype =
  | 'NEVER_TESTED'
  | 'PENDING_RESULT'
  | 'UNINFORMATIVE_ASSAY'
  | 'DECLINED_TESTING'
  | 'LOST_TO_FOLLOWUP'
  | 'ANECDOTAL_GHOST';

export type EvidenceTier = 'T1' | 'T2' | 'T3';

export type LedgerTab = 'people' | 'variants' | 'phenotypes' | 'evidence';

export interface AssayScope {
  detects_snv_indel: boolean;
  detects_cnv_exon_del: boolean;
  detects_repeat_expansion: boolean;
  detects_deep_intronic: boolean;
  target_regions?: string;
  exclusion_notes: string[];
}

export interface LedgerEvidenceRecord {
  id: string;
  tier: EvidenceTier;
  lab_id: string | null;
  assay_type: string | null;
  report_date: string | null;
  assay_scope: AssayScope;
  linked_record_count: number;
  ingestion_id: string;
  record_hash: string; // BLAKE2b hex prefix
}

export interface LedgerVariantRow {
  record_id: string;
  individual_id: string;
  pedigree_label: string; // e.g., "III-1"
  gene_symbol: string;
  locus_id: string | null;
  chromosome: string;
  build: 'GRCh38' | 'GRCh37';
  hgvs_c: string | null;
  hgvs_g: string | null;
  mane_transcript: string | null;
  zygosity: 'HET' | 'HOM' | 'HEMI' | 'WT' | 'UNKNOWN';
  epistemic_state: EpistemicState;
  unknown_subtype: UnknownSubtype | null;
  evidence_id: string | null;
  evidence_tier: EvidenceTier | null;
  assay_scope_summary: string;
  has_assay_exclusion_warning: boolean;
  homology_risk: 'SAFE' | 'PARALOG_WARNING' | 'PSEUDOGENE_HIGH' | null;
  conflict_kind: 'NONE' | 'NOTATION_ONLY' | 'TRUE_CONFLICT';
  conflict_pair_ids: string[];
  added_in_version: number;
  is_ghost: boolean;
}

export interface LedgerSnapshotResponse {
  family_id: string;
  version: number;
  latest_version: number;
  version_hash: string;
  committed_at: string;
  committed_by_role: string;
  mvc_status: 'PASS' | 'NEEDS_DATA';
  mvc_missing: string[];
  synthetic_data: boolean;
  counts: {
    people_total: number;
    people_present: number;
    people_absent: number;
    people_unknown: number;
    people_ghost: number;
    variants_total: number;
    variants_unknown: number;
    conflicts_true: number;
    conflicts_notation_only: number;
  };
  people: LedgerPersonRow[];
  variants: LedgerVariantRow[];
  phenotypes: LedgerPhenotypeRow[];
  evidence: LedgerEvidenceRecord[];
}

export interface LedgerPersonRow {
  id: string;
  pedigree_label: string;
  sex: 'MALE' | 'FEMALE' | 'INTERSEX' | 'UNKNOWN';
  karyotype: string;
  sry_positive: boolean;
  affected_status: 'AFFECTED' | 'UNAFFECTED' | 'UNKNOWN';
  birth_year: number | null;
  death_year: number | null;
  deceased: boolean;
  is_proband: boolean;
  is_ghost: boolean;
  twin_group_id: string | null;
  twin_zygosity: 'MZ' | 'DZ' | 'UNKNOWN' | null;
  generation_index: number;
  variant_tally: { present: number; absent: number; unknown: number; conflicting: number };
  last_evidence_date: string | null;
}

export interface LedgerPhenotypeRow {
  record_id: string;
  individual_id: string;
  pedigree_label: string;
  hpo_id: string;
  hpo_label: string | null;
  epistemic_state: EpistemicState;
  onset_age: number | null;
  evidence_id: string | null;
  evidence_tier: EvidenceTier | null;
  added_in_version: number;
}

export interface LedgerExplorerProps {
  familyId: string;
  initialTab?: LedgerTab;
  initialVersion?: number;
  onSelectPersonForPedigree: (individualId: string, version: number) => void;
  onAskCopilot: (seedPrompt: string, entityChips: string[]) => void;
  onOpenIngestionWizard: (familyId: string, parentVersion: number) => void;
}
```

---

## 5. Interaction Flows & Micro-Interactions

### 5.1 Immutability & Change Proposal Flow
1. Clinician hovers any row cell containing a value → subtle lock tooltip appears after `450ms`: *"Ledger records are immutable (v7). Click to inspect provenance, or propose a correction via Ingestion."*
2. Clinician clicks **`+ New Version via Ingestion`** → navigates to `/care/families/:id/review?mode=new&parentVersion=7` carrying optional pre-selected record context ID (never copying raw PHI into URL query strings).
3. If the ledger advances on the server while the clinician is viewing `v7` (detected via background poll or notification event), a non-blocking amber banner slides down (`160ms ease-out`):
   `Record updated to v8 since you opened this view. [Jump to v8]  [Compare v7 → v8]`

### 5.2 Conflict Disambiguation Panel
When `CONFLICTING` rows exist, a compact expandable ribbon renders directly below the filter bar:
- **Notation-only conflicts** (e.g., GRCh37 vs GRCh38 coordinate or un-normalized HGVS alias resolved by `F035/F036`) appear with an `#1252B8` info badge: *"Normalized automatically — clinically concordant"*.
- **True conflicts** (e.g., Lab A reports `HET`, Lab B reports `WT` on same build & locus) appear with `#D97706` amber zigzag border and a side-by-side comparison trigger opening the DiffViewer inside the Context Drawer, citing both `evidence_id` records and assay scopes (`F022`, `F021`).

### 5.3 Version Scrubber Time-Travel
- Dragging the horizontal **Version Scrubber** (`v1` … `v7`) previews version metadata in a glassmorphic thumb popover (`v4 · 2026-02-19 · +3 variants, 1 resolved`).
- Releasing the thumb fetches `GET /v1/families/{id}/ledger?version=4` and highlights rows that did not exist or changed relative to latest (`latest_version`).
- Historical snapshots display a persistent calm amber banner: **`Viewing historical snapshot v4 (read-only). Latest is v7. [Return to v7]`**.
- **Compare vA ↔ vB** opens the inline structural diff view (added green-teal `#0D9488`, changed amber `#D97706`, retired slate `#7A8798` strikethrough) using `DiffViewer`.

### 5.4 Provenance Context Drawer (Spring Animation)
- Clicking any row slides open the `380px` right **Context Drawer** using a damped spring (`stiffness: 380, damping: 34`; falls back to instant `opacity` fade under `prefers-reduced-motion`).
- Drawer sections (in strict order):
  1. Epistemic badge + exact subtype explanation (`F020`).
  2. Assay scope checklist (`SNV/indel`, `CNV/del`, `Repeat expansion`, `Deep intronic`) with amber warnings for exclusions (`F021`).
  3. **Homology Guard** card (`F038`) — flags pseudogene / paralog risks (e.g., *PMS2*, *STRC*, *SMN1*).
  4. Record lineage chain (`Ingestion ID → Lab → Evidence Tier → Ledger Version → BLAKE2b Hash`).
  5. Linked records (other variants/phenotypes sharing the same `evidence_id`).
  6. Actions: **`Open on Pedigree`**, **`Ask Case Copilot`**, **`Copy Record ID`**, **`Copy HGVS`**.

### 5.5 Safe Export (Formula-Neutralized CSV)
- Exporting CSV calls the backend formula-neutralized exporter or sanitizes leading `=`, `+`, `-`, `@`, `\t`, `\r` characters with a leading apostrophe, includes a metadata header comment (`family_id`, `version`, `hash`, `SYNTHETIC_DATA` flag), and logs the export event in the audit chain (`F105`).

---

## 6. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Loading** | Shimmer skeleton mirroring the 4 bento cards + 8 compact rows (`#EEF3F9` → `#F7FAFE` gradient sweep, `1.4s ease-in-out infinite`). Never collapses table height. | Automatic; cancel stale request on rapid tab/version switch (`AbortController`). |
| **Empty (Fresh Family)** | Centered calm card with hollow blue ledger icon: *"No records in this family ledger yet (v0)."* Explains accepted formats (`JSON`, `Phenopacket`, `PED`, `CSV`, `VCF`, `FHIR R4`). | Primary button: **`Start First Ingestion`** |
| **Empty (Filtered)** | Table body displays: *"No records match your current filters (e.g. `STRICT_UNKNOWN` + `T1`)."* Note clarifying why T1 + Unknown often returns 0 rows. | **`Clear all filters`** secondary pill |
| **Error (API / RFC 9457)** | Inline panel with `#DC2626` hairline left border: human-readable title, HTTP status, `code` (e.g., `E_SCOPE`, `E_INTERNAL`), and `X-Request-ID` copy button. Never exposes raw PHI or stack traces. | **`Retry`** button + **`Copy Request ID`** |
| **Degraded (MVC Needs Data)** | Top blue-amber info bar listing missing `mvc_missing` items (e.g., `missing hgvs`, `missing provenance`) without hiding existing rows (`F024`). | **`Add missing data via Ingestion`** |
| **Offline** | Cached last-viewed snapshot renders read-only with header pill `Offline · Cached v7 (14:02)`. Version scrubber jumps only among cached versions; CSV export disabled with tooltip. | Auto-revalidates on `window.online`. |
| **Reduced Motion** | `@media (prefers-reduced-motion: reduce)`: disables shimmer sweep (static `#EEF3F9` pulse-free bars), replaces drawer spring slide with `0ms` state swap, disables row transition flashes. | Automatically respected via CSS + `useReducedMotion()`. |

---

## 7. Keyboard Shortcuts & Focus Management

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `1` / `2` / `3` / `4` | Switch tab (`People` / `Variants` / `Phenotypes` / `Evidence`) | Outside inputs |
| `J` / `K` or `↓` / `↑` | Move active row highlight down / up | Table focused |
| `Enter` / `Space` | Open / update Provenance Context Drawer for active row | Table focused |
| `Escape` | Close Context Drawer → else clear active search → else reset popover | Page global |
| `U` | Toggle quick filter **`◌ Unknowns only`** | Outside inputs |
| `C` | Toggle quick filter **`◐ Conflicts only`** | Outside inputs |
| `[` / `]` | Step Version Scrubber back / forward by 1 version | Outside inputs |
| `P` | Jump to selected person in Pedigree Studio (`?focus=`) | Row selected |
| `Ctrl+/` | Focus Case Copilot dock pre-seeded with selected row ID chip | Page global |
| `Ctrl+K` | Open global Command Palette (actions: filter unknowns, compare versions, export CSV) | App global |
| `F` | Focus Ledger search input | Outside inputs |

Focus return rule: closing the Context Drawer **must** return focus deterministically to the exact `<tr>` row button that opened it.

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Contrast Ratios:** Primary text `#0F1B2D` on `#FFFFFF` (`16.8:1`); secondary `#4A5A70` on `#FFFFFF` (`6.8:1`); active nav `#1252B8` on `#FFFFFF` (`6.4:1`); unknown hatch background uses `#0F1B2D` ink (`>11:1`). Conflict amber icon paired with `#7C3F00` / `#0F1B2D` text (`>7:1`) — never bare `#D97706` small text on white.
2. **Non-Color Differentiation:** Every epistemic state carries distinct Unicode/SVG silhouette (`●`, `○`, dotted hatched `◌`, zigzag split `◐`, dashed `⬚`) + visible text label inside table cells.
3. **ARIA Grid Semantics:** Table uses semantic `<table>` with `scope="col"`, `aria-sort="ascending|descending|none"` on sortable headers, and `aria-selected` on active row. Dynamic filter counts announce via polite `aria-live="polite"` region (*"Showing 4 unknown variant records"*).
4. **Target Sizes & Focus Rings:** All buttons, chips, and scrubber thumbs meet ≥`24×24px` target area (`36px` preferred on desktop toolbar controls). Focus indicator uses `2px solid #2F7BEA` with `2px` offset (`box-shadow: 0 0 0 2px #FFF, 0 0 0 4px #2F7BEA`).
5. **Screen Reader Unknown Distinction:** `STRICT_UNKNOWN` cell announces `"Strictly unknown, never tested — not verified absent"` so screen-reader users cannot confuse missing evidence with negative results.
6. **Table Overflow Announcements:** On horizontal scroll viewports (`<1280px`), sticky first two columns (`State`, `ID/Person`) keep row identity anchored with subtle edge shadow cues.

---

## 9. Backend API & Function Registry Mapping

| UI Feature / Region | Backend Endpoint / Function | Role & Privacy Contract |
| :--- | :--- | :--- |
| Load Ledger Snapshot | `GET /v1/families/{family_id}/ledger?version=` | `CLINICIAN` full scoped; `RESEARCHER` pooled counts only; `PATIENT_MEDIATED` released view only |
| Version Scrubber List | `GET /v1/families/{family_id}/versions` (`F023`) | Immutable version integers, timestamps, BLAKE2b hashes |
| Read Full Ledger (Run) | `F013` `load_family_ledger` | Envelope-verified family context |
| Individual / Variant / Pheno | `F014`, `F015`, `F016` | Structured records with `unknown_subtype` |
| Provenance Chain Drawer | `F017` `get_provenance_chain` + `GET /v1/claims/{id}/provenance` | Source ingestion, tier, lab, hash |
| Untested & Ghost Counters | `F018` `list_untested_individuals`, `F019` `list_ghost_nodes` | Explicitly separated from verified absent |
| Epistemic State Lookup | `F020` `get_epistemic_state` | Prevents blank/null coercion |
| Assay Scope & Exclusions | `F021` `get_assay_scope` | Surfaces CNV/SV/intronic blind spots |
| Conflict Detection Banner | `F022` `get_conflicts` | Separates notation-only vs true conflict |
| MVC Admissibility Pill | `F024` `verify_mvc_admissibility` | Reports `PASS` or `NEEDS_DATA` missing items |
| Homology Guard Drawer Card | `F038` `homology_guard` | Warns paralog / pseudogene ambiguity |
| ACMG Evidence Tally Link | `F043` `acmg_points_checklist` | Links out to detailed evidence review |
| Audit Logging on Export | `F105` `audit_logger` | Appends BLAKE2b audit chain record |
| Response Headers | `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Request-ID` | Enforced on all PHI-bearing routes |

---

## 10. Anti-Patterns (Strictly Forbidden)

1. **NEVER render an inline edit icon, contenteditable cell, or "Quick Fix" button inside the Ledger.** Mutations MUST pass through Ingestion validation (R1–R9), structural diff, and explicit commit.
2. **NEVER display `STRICT_UNKNOWN` as an empty cell, `-`, `N/A`, or hollow white circle.** It must always show the dotted ring + diagonal hatch pattern + subtype label.
3. **NEVER show a `○ Verified absent` variant result without surfacing its `assay_scope` exclusion indicator** when CNV, SV, repeat expansion, or deep intronic coverage is absent.
4. **NEVER silently auto-advance a clinician's view from historical `v4` to `v8`.** Show a non-blocking banner with an explicit button so comparisons remain stable mid-review.
5. **NEVER mix inferred probabilities directly into verified ledger rows.** Inferences belong in Risk & Tests (Doc 13) and Pedigree overlays; here they appear only as cross-reference links.
6. **NEVER pass raw variant values, patient names, or HGVS strings inside error banners or global un-scoped search indices.**
7. **NEVER allow CSV exports without formula-injection neutralization** (`=`, `+`, `-`, `@`, `\t`, `\r`).
8. **NEVER hide `⬚ Ghost` rows permanently without a visible count** — analysts must know an anecdotal report exists without mistaking it for verified evidence.
9. **NEVER use red `#DC2626` for `STRICT_UNKNOWN` or `CONFLICTING`.** Unknown is neutral grey-blue hatch; Conflict is amber `#D97706`; red is strictly reserved for system errors, security blocks, or impossible biological violations.
10. **NEVER omit the `SYNTHETIC DATA` pill in synthetic/demo environments.**

---

*Next specification: [12_insights_hub_and_property_graph_explorer.md](./12_insights_hub_and_property_graph_explorer.md)*

