# 13 — Pedigree Builder & Live R1–R9 Linter (`/learn/builder`)

```text
====================================================================================================
 DOCUMENT  : 13_pedigree_builder_and_live_r1_r9_linter.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/builder  |  /learn/builder/:draftId
 DATA MODE : SYNTHETIC DATA ONLY — user-authored fictional pedigrees, never real patient records
 DENSITY   : Comfortable (16px body default; crisp 1px grid guides; standard NSGC-compatible symbols)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Pedagogical Goal & Export Bridge

The **Pedigree Builder** (`/learn/builder`) turns passive pedigree readers into structural thinkers. Learners draw their own multi-generation families using standard clinical-genetics nomenclature symbols (square = male, circle = female, diamond = unspecified, slash = deceased, arrow = proband, double line = consanguinity, horizontal bar = twins) while a **live integrity linter** evaluates biology engine rules **`R1–R9`** continuously in the background. When the pedigree passes admissibility, one click exports the draft directly into **Case Studio** (`/learn/cases/:id`), **What-If Lab** (`/learn/whatif`), or **Notebook** (`/learn/notebook`).

### 1.1 The Nine Live Integrity Rules (`R1–R9`)

| Rule ID | Rule Name | Severity | Example Trigger | Coaching Hint (Fix Action) |
| :--- | :--- | :---: | :--- | :--- |
| **`R1`** | Valid biological parentage | `error` | Child linked to 2 genetic fathers or 3 biological parents | Remove extra parent link or convert to `"Social/Adoptive"` |
| **`R2`** | Acyclic ancestry (no time loops) | `error` | Person `II-1` listed as ancestor of `I-1` | Break directed cycle highlighted in red |
| **`R3`** | Chronological age ordering | `error` | Child (`28 yr`) older than biological mother (`22 yr`) | Adjust birth year / age or switch parent-child direction |
| **`R4`** | Reproductive plausibility window | `warn` | Biological parent age at birth `< 12` or `> 65` (male `> 75`) | Confirm synthetic age intent or tweak year |
| **`R5`** | Unique canonical IDs & generation row | `error` | Duplicate ID `II-2` or child placed above parent row | Click `[Auto-Number NSGC]` to reassign rows |
| **`R6`** | Epistemic honesty on untested nodes | `warn` | Node flagged `○ absent` with empty assay / `"not tested"` note | Switch to `◌ unknown` (hatched) — never encode unknown as absent! |
| **`R7`** | Twin & partnership edge integrity | `error` | MZ twin edge connects male & female without somatic note, or unpaired self-loop | Change edge to `DZ twin` or check sex symbols |
| **`R8`** | Proband & generation anchor | `info` | No proband (`↗`) designated, or orphan disconnected subgraph | Mark at least one proband for Case Studio export |
| **`R9`** | Locus / genotype notation validity | `error` | Invalid allele string for sex/ploidy (e.g. `het` on hemizygous X-male) | Fix allele notation (`hemi`) or verify sex assignment |

> **Hard Gate:** `error` violations (`R1, R2, R3, R5, R7, R9`) block export to Case Studio until fixed. `warn` and `info` findings (`R4, R6, R8`) allow export with a visible `"Proceed with caveats"` confirmation so learners can intentionally build incomplete or ambiguous puzzles.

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

/* Builder Canvas Tokens */
--canvas-bg:          #FAFCFF;
--canvas-grid-dot:    #D2DFEE;
--node-snap-guide:    #0EA5E9;
--lint-error-bg:      #FEF2F2;
--lint-warn-bg:       #FFFBEB;
--lint-info-bg:       #E8F6FD;
--lint-ok-bg:         #ECFDF5;
```

### 2.1 Symbol Palette & Epistemic States

| Symbol / Tool | Keyboard | Drawing Rule |
| :--- | :---: | :--- |
| Male (`□`) / Female (`○`) / Unspecified (`◇`) | `M` / `F` / `U` | Standard 40×40px SVG primitive snapped to 24px grid |
| Verified present (`●`) | `1` | Solid `#1252B8` fill + trait label |
| Verified absent (`○`) | `2` | White fill + 2px `#1252B8` stroke (**requires assay/clinical note**) |
| Unknown (`◌`) | `3` | Dotted `#5B6E86` stroke + diagonal grey-blue hatch (**default for new nodes!**) |
| Conflicting (`◐`) | `4` | Split fill + `#D97706` amber zigzag ring |
| Ghost / anecdote (`⬚`) | `5` | Dashed faded stroke, 60% opacity |
| Deceased slash (`/`) | `D` | Diagonal stroke through symbol with corner `d. age` label |
| Proband arrow (`↗`) | `P` | Lower-left 45° arrow anchored to node bounding box |
| Partnership / Consanguineous (`—` / `══`) | `L` / `C` | Single or double horizontal bridge; automatic drop line |
| Twins (MZ / DZ) | `T` | V-branch with (MZ) or without (DZ) horizontal crossbar |

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Main Pedigree Builder Workspace (`/learn/builder/:draftId`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [Learn] [Draft: "My X-linked puzzle" *saved 10:14]  [Auto-Number] [Undo][Redo] [SYNTH]  |
|          [R1-R9 Status: 1 Error | 1 Warn | 7 Pass]    [Export to Case Studio]  [SVG/JSON v]      |
+-----------+------------------------------------------------------+-------------------------------+
| SYMBOL    |  BUILDER CANVAS (24px grid snap, zoom 100%, pan)     | RIGHT DRAWER (2 tabs)         |
| PALETTE   |                                                      | (o) Linter [2]  ( ) Inspector |
|           |  Gen I   [I-1]● ---------- (I-2)◌  (hatched=unk)     +-------------------------------+
| Select [V]|             |                                        | LIVE R1-R9 LINTER             |
|           |             +-----------------+                      | Status: Blocked for export    |
| People    |             |                 |                      |                               |
|  [□] M    |  Gen II  [II-1]○ (22y)    (II-2)● (28y)              | [X] R3  Age order impossible  |
|  (○) F    |                \\             ^                      |  II-2 (28y) is older than     |
|  <◇> U    |               (double = loop) |                      |  mother I-2 (age not set /    |
|           |                               |                      |  Wait: child I-1=24y, II-2=28)|
| State     |  Gen III     (III-1)⬚  [!] R3 arrow                  |  [Highlight]  [Quick Fix]     |
|  ● Pres   |                                                      |                               |
|  ○ Abs    |  * Hover warning on I-2: "Untested -> good default"  | [!] R6  Unknown vs Absent     |
|  ◌ Unk*   |                                                      |  II-1 marked ○ absent with    |
|  ◐ Conf   |                                                      |  no exam/assay recorded.      |
|  ⬚ Ghost  |                                                      |  [Switch to ◌] [Add Assay]    |
|           |                                                      |                               |
| Links     |  --------------------------------------------------  | [✓] R1, R2, R4, R5, R7, R8,   |
|  — Pair   |  Floating canvas bar:                                |     R9 passing  [Show all v]  |
|  = Loop   |  [Grid: ON] [Snap: ON] [Fit] [100% -/+] [Keyboard]   |                               |
|  / Dec    |                                                      | Tip: "Click Quick Fix or drag |
|  ↗ Prob   |  Pondering: "Checking rules R1-R9... 18 ms"          |  a node to inspect it."       |
+-----------+------------------------------------------------------+-------------------------------+
```

### 3.2 Node Inspector Tab (Right Drawer)

```text
+-----------------------------------+
| INSPECTOR: II-1  [Delete Node]    |
+-----------------------------------+
| Display ID    [ II-1     ] (auto) |
| First-name tag[ none     ] (synth)|
| Biological Sex (o)M ( )F ( )U     |
| Life status   [x] Alive [ ] Dec.  |
| Age (years)   [ 22 ]              |
| Proband       [ ] Mark as proband |
|                                   |
| EPISTEMIC STATE (Locus: demo-G1)  |
|  ( ) ● Verified present           |
|  (o) ○ Verified absent            |
|  ( ) ◌ Unknown (default safe)     |
|  ( ) ◐ Conflicting                |
|  ( ) ⬚ Ghost (anecdote)           |
|                                   |
| Assay / Basis [REQUIRED for ●/○]: |
|  [Select: None / Exam / Panel v]  |
|  -> ! R6 fires if empty on ○      |
|                                   |
| Genotype (optional, e.g. het):    |
|  [ none                 ]  (R9)   |
|                                   |
| [Apply]          [Show on Canvas] |
+-----------------------------------+
```

### 3.3 Export to Case Studio Modal

```text
+----------------------------------------------------------------------+
| EXPORT TO CASE STUDIO (SYNTHETIC PRACTICE FAMILY)              [ x ] |
+----------------------------------------------------------------------+
| Admissibility check:  [✓] 0 Errors   [!] 1 Warning (R6: II-1 note)   |
|                                                                      |
| Puzzle Title        [ My maternal uncle puzzle            ]          |
| Hide genotype chips [x] Yes (recommended for Predict-then-reveal)    |
| Hide node states    [ ] Select nodes to mask as clue tokens...       |
| Intended mode       (o) Explore   ( ) Predict-then-reveal            |
| Save also to        [x] My Notebook  [ ] Download JSON / SVG         |
|                                                                      |
| Notice: User-built pedigrees stay private to your synthetic library  |
| and carry the SYNTHETIC DATA badge everywhere.                       |
|                                                                      |
| [Cancel]                               [Create & Open Case Studio]   |
+----------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Builder 3-Column Shell */
.builder-shell {
  @apply grid h-[calc(100vh-56px)] grid-cols-[96px_1fr_340px]
         bg-[var(--surface)] overflow-hidden;
}

.builder-palette {
  @apply flex flex-col gap-1.5 p-2 bg-[var(--brand-50)]
         border-r border-[var(--line)] overflow-y-auto;
}

.builder-tool-btn {
  @apply flex flex-col items-center justify-center gap-0.5 py-2 px-1
         rounded-[8px] border border-transparent text-[11px] font-medium
         text-[var(--ink-600)] hover:bg-white hover:border-[var(--line)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}

.builder-tool-btn[data-active="true"] {
  @apply bg-[var(--portal-soft)] border-[var(--portal-accent)] text-[var(--brand-900)];
}

/* Dotted Grid Canvas */
.builder-canvas {
  background-color: var(--canvas-bg);
  background-image: radial-gradient(var(--canvas-grid-dot) 1px, transparent 1px);
  background-size: 24px 24px;
  @apply relative overflow-hidden outline-none;
}

/* Linter Card Variants */
.lint-card {
  @apply rounded-[8px] p-3 border border-[var(--line)] flex flex-col gap-1.5 text-sm;
}
.lint-card[data-severity="error"] { @apply bg-[var(--lint-error-bg)] border-l-4 border-l-[var(--status-danger)]; }
.lint-card[data-severity="warn"]  { @apply bg-[var(--lint-warn-bg)]  border-l-4 border-l-[var(--status-warn)]; }
.lint-card[data-severity="info"]  { @apply bg-[var(--lint-info-bg)]  border-l-4 border-l-[var(--portal-accent)]; }

/* Error Halo directly on SVG Pedigree Node / Edge */
.svg-node-lint-error { stroke: var(--status-danger); stroke-width: 3; }
.svg-node-lint-warn  { stroke: var(--status-warn);   stroke-width: 2.5; stroke-dasharray: 5 3; }
```

### 4.1 Pondering Words (Builder Linter Tone)

Because local `R1–R9` rules execute in `< 25 ms` client-side (debounced `120 ms`), heavy spinners would be jarring. Only during **server full-engine verification** before Case Studio export does the drawer display:
- `"Checking the lattice"` — running full backend `F050` admissibility validation
- `"Mapping your step"` — verifying NSGC ID normalization and parent-child DAG
- `"Verifying against engine"` — confirming synthetic export JSON matches schema

---

## 5. TypeScript Prop & Data Contracts

```ts
export type LinterRuleId = 'R1' | 'R2' | 'R3' | 'R4' | 'R5' | 'R6' | 'R7' | 'R8' | 'R9';
export type LinterSeverity = 'error' | 'warn' | 'info';

export interface BuilderNode {
  id: string;                 // internal UUID
  displayId: string;          // e.g. "II-1" (auto or manual)
  generation: number;         // 1-indexed
  x: number;
  y: number;
  sex: 'M' | 'F' | 'U';
  deceased: boolean;
  isProband: boolean;
  ageYears?: number;
  epistemicState: 'verified_present' | 'verified_absent' | 'unknown' | 'conflicting' | 'ghost';
  assayNote?: string;
  genotype?: string;          // checked by R9
  syntheticLabel?: string;
}

export interface BuilderEdge {
  id: string;
  fromId: string;
  toId: string;
  kind: 'parent_child' | 'partnership' | 'consanguineous' | 'mz_twin' | 'dz_twin' | 'adoptive';
}

export interface LintViolation {
  ruleId: LinterRuleId;
  severity: LinterSeverity;
  title: string;
  message: string;
  nodeIds: string[];
  edgeIds: string[];
  quickFixLabel?: string;
  quickFixAction?: {
    type: 'set_epistemic_unknown' | 'remove_edge' | 'auto_number_nsgc' | 'mark_proband' | 'fix_hemi_notation';
    targetId: string;
  };
}

export interface BuilderDraft {
  draftId: string;
  title: string;
  nodes: BuilderNode[];
  edges: BuilderEdge[];
  locusClass: 'autosomal' | 'x_non_par' | 'y_linked' | 'mitochondrial';
  updatedAtIso: string;
  lintViolations: LintViolation[];
  exportAllowed: boolean;     // true iff count(severity === 'error') === 0
  dataBadge: 'SYNTHETIC_DATA';
}

export interface BuilderLinterPanelProps {
  violations: LintViolation[];
  passingRules: LinterRuleId[];
  onHighlight: (nodeIds: string[], edgeIds: string[]) => void;
  onApplyQuickFix: (violation: LintViolation) => void;
  onOpenRuleConcept: (ruleId: LinterRuleId) => void;
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Drawing + Live Linting Loop

1. **Create node:** Click palette tool (`M`/`F`/`U`) and click canvas, or press `Shift+Enter` to insert linked child below selected couple. **New nodes always default to `◌ unknown` (hatched)** — enforcing epistemic honesty from click zero.
2. **Connect partnership:** Drag from side anchor of node A to node B (double-line toggle converts to consanguineous loop; triggers `R2` check immediately).
3. **Add offspring:** Drag down from partnership midpoint drop-dot to create a child (`generation = parentGen + 1`).
4. **Live R1–R9 check:** Pure TypeScript validator runs within `120 ms` debounce after every edit; highlights failing nodes/edges with red/amber halos and updates top bar pill (`1 Error | 1 Warn | 7 Pass`).
5. **One-click Quick Fix:** Clicking `[Switch to ◌]` on an `R6` warning or `[Auto-Number NSGC]` on an `R5` error executes inside the undo stack so `Ctrl+Z` cleanly reverses it.
6. **Autosave + Privacy warning:** Drafts autosave to browser IndexedDB + `/v1/learn/builder/drafts/{draftId}` every `2 s` idle. Entering text resembling an MRN, email, or phone number inside `syntheticLabel` triggers an immediate privacy nudge (`"Use fictional names only — synthetic workspace"`).

### 6.2 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty canvas** | Faint centered watermark with 3 quick-start buttons: `[Start from Blank Trio]`, `[Load Consanguinity Starter]`, `[Open Saved Draft]`. |
| **Loading (opening draft)** | Canvas dots visible with centered progress chip `"Loading draft..."`; palette stays disabled until nodes mount. |
| **Error (save or server verify)** | Non-blocking toast with `request_id`; red dot beside title (`"Unsaved locally — Retry"`); local IndexedDB backup prevents data loss. |
| **Offline** | Full drawing & local `R1–R9` linting continue working seamlessly! Top banner notes `"Offline — drafts save locally; Case Studio export awaits reconnect."` |
| **Reduced motion** | No zoom ease, no shake on lint error, instant halo appearance and drawer switches. |
| **Large draft (> 40 nodes)** | Soft banner `"Pedigrees over 24 nodes open in Focus Subpedigree mode inside Case Studio."` |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `V` / `M` / `F` / `U` | Builder | Select tool / Add Male / Add Female / Add Unspecified |
| `L` / `C` | Builder | Partnership edge tool / Consanguineous loop tool |
| `1`–`5` | Selected Node | Set epistemic state (`●`, `○`, `◌`, `◐`, `⬚`) |
| `D` / `P` | Selected Node | Toggle Deceased slash / Toggle Proband arrow |
| `Arrow Keys` | Selected Node | Nudge 24px grid cell (`Shift+Arrow` = move 72px) |
| `Delete` / `Backspace` | Selected Node/Edge | Remove selected element (undoable) |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Builder | Undo / Redo (100-step history ring) |
| `Ctrl+Shift+A` | Builder | Run `Auto-Number NSGC` layout pass |
| `Ctrl+E` | Builder | Open `Export to Case Studio` modal |
| `F6` | Builder | Jump focus between Palette ↔ Canvas ↔ Linter Drawer |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Keyboard-only pedigree authoring:** Every drag action has a non-pointer equivalent (`"Link to..."` dropdown inside Inspector + `Add Parent` / `Add Child` / `Add Partner` buttons), satisfying WCAG 2.5.7 (Dragging Movements).
2. **Non-color severity coding:** Lint violations distinguish `error` (`[×]` solid red border), `warn` (`[!]` dashed amber border), and `info` (`[i]` sky-cyan border) with text prefixes (`R3 Error:`).
3. **Tabular structure sync:** Toggle button (`Accessible Tree Table`) lets screen-reader users inspect and edit every node's parents, partner, sex, age, and epistemic state in a standard HTML table.
4. **Live violation count:** Linter summary badge uses `aria-live="polite"` with throttled updates (`1 s`) so rapid drags don't spam screen readers.
5. **Contrast & minimum hits:** Canvas handles have `32×32px` hit zones (scaled cleanly at 100%–200% zoom); palette buttons are `>= 44×44px`.

---

## 9. Backend API & Learning-Service Mappings

### 9.1 Existing Platform Endpoints Reused

| Endpoint | Role |
| :--- | :--- |
| `GET /v1/registry` | Supplies locus classes, allowed allele notations (`R9`), and rule descriptions |
| `GET /v1/families/{family_id}/pedigree` | Used when duplicating an existing synthetic case as a Builder starting template |

### 9.2 New Learning-Service Endpoints Required (UX Plan §12.3 & §12.4)

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/learn/builder/drafts` | List learner's saved synthetic pedigree drafts | Scoped strictly to authenticated student |
| `PUT /v1/learn/builder/drafts/{draftId}` | Autosave graph JSON (`nodes`, `edges`, `locusClass`) | Strips any detected PHI patterns |
| `POST /v1/learn/builder/validate` | Authoritative server-side `R1–R9` + `F050` admissibility verification | Runs before Case Studio export |
| `POST /v1/learn/builder/drafts/{draftId}/export-case` | Promotes valid synthetic draft into a private Case Studio item | Forces `SYNTHETIC_DATA` flag & hides chosen clues |

---

## 10. Detailed R1–R9 Validation Algorithm & Worked Examples

To guarantee parity between browser live linting and server `POST /v1/learn/builder/validate`, both sides share the exact declarative rule order:

| Order | Rule | Check Expression (Simplified) | Performance Target |
| :---: | :---: | :--- | :---: |
| 1 | `R5` | All `displayId` unique; every `parent_child` edge satisfies `parent.gen < child.gen` | `< 2 ms` |
| 2 | `R2` | Kahn's topological sort over `parent_child` edges yields `|sorted| === |nodes|` | `< 2 ms` |
| 3 | `R1` | For every node `v`: `count(bio_fathers) <= 1` and `count(bio_mothers) <= 1` and `total_bio <= 2` | `< 1 ms` |
| 4 | `R3` | If both ages known: `parent.ageYears > child.ageYears` (strictly greater) | `< 1 ms` |
| 5 | `R4` | Mother age-at-birth ∈ `[12, 65]`; father age-at-birth ∈ `[12, 75]` | `< 1 ms` |
| 6 | `R7` | MZ twins share identical sex (unless somatic note); no self-loops or duplicate parallel edges | `< 1 ms` |
| 7 | `R6` | Every `verified_absent` (`○`) node has non-empty `assayNote` | `< 1 ms` |
| 8 | `R9` | If `locusClass === 'x_non_par'` and `sex === 'M'`: allele ∈ `{hemi_ref, hemi_alt, WT, var}` | `< 1 ms` |
| 9 | `R8` | Connected component count = 1 and `count(isProband) >= 1` | `< 2 ms` |

### 10.1 Worked Quick-Fix Example (R6 + R9 Together)

```text
Student draws a male II-2 under X-linked non-PAR locus, marks him ○ (verified absent)
with no assay note, and enters genotype "het".
  -> Linter emits:
     [X] R9 Error: Hemizygous male II-2 cannot be labeled "het".
         Quick Fix: [Change "het" -> "hemi_ref"]   [Verify sex -> Female]
     [!] R6 Warn : II-2 is marked ○ absent without an assay/exam note.
         Quick Fix: [Switch to ◌ unknown]          [Add assay note]
Clicking both Quick Fixes resolves R9 and R6 in 2 atomic undo-stack entries.
```

---

## 11. Export JSON Schema & Privacy Guard

```json
{
  "schemaVersion": "pedigree_builder.v1",
  "draftId": "bld_7a91c0",
  "title": "My maternal uncle puzzle",
  "dataBadge": "SYNTHETIC_DATA",
  "locusClass": "x_non_par",
  "maskedNodeIdsForCaseStudio": ["II-2"],
  "nodes": [
    {
      "id": "n1",
      "displayId": "I-1",
      "generation": 1,
      "sex": "M",
      "deceased": false,
      "isProband": false,
      "ageYears": 64,
      "epistemicState": "verified_absent",
      "assayNote": "Exam + targeted SNV panel"
    }
  ],
  "edges": [],
  "linterSummary": { "errors": 0, "warns": 0, "infos": 0, "passed": 9 }
}
```

### 11.1 Client-Side PHI Heuristic Guard

Before saving or exporting, the builder scans `title`, `syntheticLabel`, and `assayNote` strings with lightweight local regexes for email addresses, phone patterns, SSN/national-ID shapes, and 8+ digit MRN-like strings. Hits never block typing — they display a calm amber pill (`"Looks like real contact/ID info — keep synthetic drafts fictional"`).

---

## 12. Responsive Layout & Mobile Behavior

| Breakpoint | Width | Layout Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | 3-column fixed shell (`Palette 96px | Canvas 1fr | Linter/Inspector 340px`) |
| **Tablet** | `768px–1279px` | Top compact horizontal tool strip; Canvas full width; Linter/Inspector slides out as `360px` right overlay drawer |
| **Mobile** | `< 768px` | Read/edit via **Accessible Tree Table Mode** default (touch-safe `48px` buttons) with toggle to SVG preview canvas; bottom sheet for Linter findings |

---

## 13. Component Acceptance Checklist (QA / E2E)

- [ ] Newly dropped nodes always initialize as **`◌ unknown` (hatched)**, never `○`.
- [ ] All 9 rules (`R1–R9`) fire deterministically within `150 ms` of edits without UI jank.
- [ ] Blocking errors (`R1, R2, R3, R5, R7, R9`) reliably disable `Export to Case Studio`.
- [ ] Every drag-and-drop creation has a working keyboard/form alternative in the Inspector (WCAG 2.5.7).
- [ ] `Ctrl+Z` / `Ctrl+Shift+Z` reverses Quick Fixes, Auto-Number passes, and node deletions atomically.
- [ ] Offline edits survive full browser refresh via IndexedDB and sync seamlessly when reconnected.
- [ ] Exported case opens immediately in `/learn/cases/:newId` with `SYNTHETIC DATA` pill visible.
- [ ] Accessible Tree Table view reflects live mutations bidirectionally with the SVG canvas.
- [ ] Zero console errors or horizontal page overflow at 200% zoom and 320px viewport.

---

## 14. Anti-Patterns to Reject

- **Do NOT** default newly placed nodes to `○` (verified absent) — default every new person to **`◌` (unknown)** to build epistemic discipline from step one.
- **Do NOT** allow drag-only linking with no keyboard/form alternative (violates WCAG 2.5.7).
- **Do NOT** show cryptic validator JSON paths (`$.edges[4].fromId`); render plain biology statements (`"II-2 (28 yr) cannot be older than mother I-2"`).
- **Do NOT** silently auto-delete a user's edges to fix a cycle (`R2`); highlight the loop and offer an explicit `[Quick Fix]` button that pushes onto the undo stack.
- **Do NOT** enable export to Case Studio while blocking `error` rules (`R1, R2, R3, R5, R7, R9`) remain unresolved.
- **Do NOT** allow importing real clinical Care-portal family files into Learn's student Builder.
- **Do NOT** omit assay-scope warnings on `R6` when a user draws a negative phenotype (`○`) from a targeted SNV panel that misses deletions.

---

*Cross-references:* [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) · [12_what_if_lab_and_sensitivity_ribbon.md](./12_what_if_lab_and_sensitivity_ribbon.md) · [16_concepts_encyclopedia_and_interactive_glossary.md](./16_concepts_encyclopedia_and_interactive_glossary.md) · [20_responsive_accessibility_states_and_backend_map.md](./20_responsive_accessibility_states_and_backend_map.md)
