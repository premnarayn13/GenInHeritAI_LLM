# 04 — Epistemic Vocabulary & Signature Components (GenInherit Care)

> **Portal**: GenInherit Care (shared component contract across Care, Learn, and Research)
> **Scope**: The 6-state Epistemic Vocabulary (glyph + SVG fill/pattern + label), exact SVG hatch specs, and the 12 core signature components used across Care: `EpistemicBadge`, `CertaintyStrip`, `ConfidenceBand`, `EvidenceChip`, `ProvenancePopover`, `PlanCard`, `HypothesisCard`, `ChartFrame`, `ChipComposer`, `CalculationCard`, `SuppressionBadge` (read-compat), and `RecipeCard` (export footer).
> *(Live `PonderingPanel` is specified in full in doc 05; `PedigreeCanvas` in doc 09; `VersionScrubber` & `DiffViewer` in doc 10.)*
> **Backend anchor**: `F017`, `F020`, `F021`, `F022`, `F050`, `F051`, `F064`, `F065`, `F067`, `F090–F098`, `F102`, `F103`, `GET /v1/claims/{claim_id}/provenance`.

---

## 1. The Epistemic Vocabulary (Signature Visual Language)

GenInherit Care's foundational rule: **Unknown is NEVER drawn like Absent, anywhere**—not in badges, not in ledger tables, not in pedigree nodes, not in charts, and not in printed PDFs.

### 1.1 Six Locked Epistemic States

| State Key | Clinician Label | Family Mode Label | Glyph | Stroke / Fill / Pattern | Color Token |
| :--- | :--- | :--- | :-: | :--- | :--- |
| `verified_present` | Verified present | Confirmed found | `●` | Solid filled circle | `#1252B8` |
| `verified_absent` | Verified absent | Tested, not found | `○` | Solid `#FFFFFF` fill + `1.75px` `#1252B8` outline | `#1252B8` |
| `unknown` | Unknown | Not tested yet | `◌` | Dotted ring (`2 2`) + **45° diagonal hatch** inside (`#7C92B0` at `38%` over `#F4F7FB`) | `#7C92B0` |
| `conflicting` | Conflicting | Needs review (mixed results) | `◐` | Split circle (left `#D97706`, right `#FFFFFF`) + **zigzag amber outline** | `#D97706` |
| `inferred` | Inferred | Estimated | ◑ | Half-filled vertical gradient `#2F7BEA -> #EBF3FF` + inline **probability bar** | `#2F7BEA` → `#EBF3FF` |
| `ghost` | Ghost (anecdote) | Family story (unconfirmed) | `⬚` | Dashed rounded square/ring (`3 2`), faded `#7A8798` at `55%` opacity *(pedigree only)* | `#7A8798` |

### 1.2 Shared Inline SVG `<defs>` (Mounted Once at App Root)

```html
<svg aria-hidden="true" width="0" height="0" style="position:absolute">
  <defs>
    <!-- Unknown: 45° diagonal hatch (NEVER solid white like Absent!) -->
    <pattern id="epistemic-hatch-unknown" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="6" height="6" fill="#F4F7FB" />
      <line x1="0" y1="0" x2="0" y2="6" stroke="#7C92B0" stroke-width="1.6" stroke-opacity="0.65" />
    </pattern>

    <!-- Inferred: vertical gradient #2F7BEA -> #EBF3FF -->
    <linearGradient id="epistemic-grad-inferred" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#2F7BEA" />
      <stop offset="55%" stop-color="#6DA4F3" />
      <stop offset="100%" stop-color="#EBF3FF" />
    </linearGradient>

    <!-- Conflicting: crisp zigzag outer halo symbol reusable at 16px -->
    <polygon id="epistemic-zigzag-ring"
      points="8,0.8 9.9,2.1 12.2,1.6 12.8,3.9 14.9,4.9 14.2,7.1 15.2,9.2 13.5,10.8 13.4,13.1
              11.1,13.6 9.9,15.3 7.7,14.5 5.6,15.3 4.4,13.5 2.2,12.8 2.3,10.5 0.8,8.8 1.8,6.7
              1.1,4.5 3.3,3.6 4.1,1.5 6.4,2.0"
      fill="none" stroke="#D97706" stroke-width="1.25" stroke-linejoin="miter" />
  </defs>
</svg>
```

### 1.3 ASCII Glyph Rendering Reference

```text
  Verified present   Verified absent    Unknown (hatched!)   Conflicting (zigzag)   Inferred (+bar)    Ghost (anecdote)
      .---.              .---.              . . . .              /\/\/\                .---.            + - - - +
     /#####\            /     \            . / / / .            < ### | >             /###| \           |       |
     |#####|            |     |            . / / / .            < ### | >             |###|  |          |  ? ?  |
     \#####/            \     /            . / / / .            < ### | >             \###| /           |       |
      '---'              '---'              ' ' ' '              \/\/\/                '---'            + - - - +
  solid #1252B8      white + #1252B8    dotted + #7C92B0     split + #D97706        [██████░░░░] 62%    dashed faded
```

---

## 2. Signature Components Specification

### 2.1 `EpistemicBadge`
Compact inline pill displaying the exact SVG glyph, concise state label, and optional sub-qualifier (e.g., `het`, `c.1521del`, `P = 0.62`).
- Hover/focus tooltip explains the epistemic meaning + source tier (`Tier 1 assay` vs `BIE peeling`).
- Height `22px` (`compact`) / `28px` (`family`), `border-radius: var(--radius-pill)`, `border: 1px solid`.

```text
[● Verified present]  [○ Verified absent]  [◌ Unknown · hatched]  [◐ Conflicting]  [◑ Inferred  ███░ 62%]  [⬚ Ghost]
```

### 2.2 `CertaintyStrip`
Mandatory segmented horizontal bar rendered directly beneath every assistant answer headline and at the top of Family Overview. Summarizes counts of **Observed** (present + absent), **Inferred**, and **Unknown** (+ Conflicts badge if `> 0`).

```text
CertaintyStrip (11 statements):
+------------------------------------+-------------------+---------------+
|████████████████████████████████████|▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓|///////////////|
+------------------------------------+-------------------+---------------+
 ● Observed: 6 (55%)                  ◑ Inferred: 3 (27%)  ◌ Unknown: 2 (18%)   [◐ 1 conflict]
```

- Exact heights: `8px` track height, `2px` white gap between segments, `border-radius: 4px`.
- Unknown segment uses **SVG hatch fill** (`url(#epistemic-hatch-unknown)`), never blank white space!
- Clicking any segment filters the adjacent evidence list or ledger rows to that epistemic state.

### 2.3 `ConfidenceBand`
Rule: **No probability is ever shown as a bare percentage.** Every posterior, recurrence risk, or penetrance estimate renders a range bar with lower/upper bounds, point marker, and basis tag.

```text
Carrier posterior (II-2)     0%          25%          50%          75%         100%
                             |------------|------------|------------|------------|
                                            [=======●=========]
                                       48%  (range 34–63% · age 42, 70% penetrance)
                                       Basis: genotype peeling (F051) + age cond. (F053)
```

- Bounds track: `height: 6px`, fill `#C9DEFB`, outer ticks `#1252B8`, point diamond `#0A2A5E` (`10px`).
- Hover/click expands exact sensitivity assumptions (`penetrance`, `allele freq`, `phenocopy rate`, `assay sensitivity`).

### 2.4 `EvidenceChip`
Inline clickable citation pill anchored to the end of every factual sentence (`F102 citation_attacher`).

```text
"III-1 is hemizygous for LMNA c.1621C>T"  [● Tier 1 · Lab A · v7] [F050 Lattice]
```

- Max length `28ch` before ellipsis; monospace ID inside tooltip.
- Hovering previews a `280px` summary card (`180ms` delay); clicking opens `ProvenancePopover` pinned to the chip.
- Active/pinned chip highlights with `#C9DEFB` border and `#EBF3FF` background.

### 2.5 `ProvenancePopover` (Glassmorphic Overlay)

```text
+----------------------------------------------------------------------+
| Provenance chain · claim_8f2a9c                          [Pin] [×]   |
|----------------------------------------------------------------------|
| STATEMENT                                                            |
| "Mother (II-2) is an obligate carrier under X-linked inheritance."   |
| Status: ◑ Inferred   Confidence: 96% (91–99%)                        |
|                                                                      |
| DERIVATION PATH                                                      |
|  ① [● Tier 1]  III-1: hemizygous c.1621C>T  (Panel, SNV/indel)  v7   |
|  ② [● Tier 1]  II-1 (father): wild-type     (Sanger, site only) v7   |
|  ③ [F052]      obligate_carrier_finder      (Deterministic BIE)      |
|  ④ [F065]      self_verify_audit            (Passed · 0 violations)  |
|                                                                      |
| ASSAY SCOPE WARNING                                                  |
| [!] II-1 Sanger covers c.1621 only; excludes exon deletions / mosaic.|
|                                                                      |
| Plan hash: 9a4f...c201   Ledger: v7   [Open in Ledger] [Copy cite]   |
+----------------------------------------------------------------------+
```

- Backed by `GET /v1/claims/{claim_id}/provenance` (`F017 get_provenance_chain`).
- Glass styling: `rgba(255,255,255,0.92)` + `backdrop-filter: blur(16px)` + `--shadow-popover`.
- Pinning docks it inside the right Context Drawer so clinicians can inspect multiple chips side by side.

### 2.6 `PlanCard` (Deterministic Orchestration Transparency)

```text
+----------------------------------------------------------------------+
| Analysis Plan · 7 functions selected (Intent: Deduce)    [Plan v]    |
|----------------------------------------------------------------------|
|  1  F013  load_family_ledger          Read verified v7 record        |
|  2  F050  moi_falsification_lattice   Test AD/AR/XL/MT modes         |
|  3  F051  genotype_peeling            Carrier posteriors (untested)  |
|  4  F063  geninherit_generate_struct  Draft structured deduction     |
|  5  F065  self_verify_audit           Check draft vs BIE rules       |
|  6  F084  minimal_discriminating_test Rank smallest settling test    |
|  7  F091  render_pedigree_dag         Draw NSGC family tree          |
|----------------------------------------------------------------------|
|  Plan hash: sha256:c18e...4b22 · Envelope guards (14) always active  |
+----------------------------------------------------------------------+
```

### 2.7 `HypothesisCard` (Competing Explanations Board)

```text
+----------------------------------------------------------------------+
|  X-LINKED RECESSIVE (non-PAR)            [COMPATIBLE]  Margin: +0.41 |
|  Probability bar: [███████████████████░░░░░░]  68% (54–79%)          |
|  Escape cost: 0 violations   ·   Supporting: 4   ·   Unknowns: 2     |
|----------------------------------------------------------------------|
|  FALSIFIERS & OPEN GATES                                             |
|  [● Absent] No male-to-male transmission                             |
|  [◌ Unknown] II-2 (mother) untested — could also be de novo          |
|  [● Scope]   Assay excludes germline mosaicism (< 5% VAF)            |
|----------------------------------------------------------------------|
|  [Highlight on Pedigree]   [What would flip this?]                   |
+----------------------------------------------------------------------+
```

Three visual statuses (shape + border + label):
- **Compatible**: `#1252B8` top strip `3px`, clean white fill, solid border.
- **Strained**: `#D97706` dashed amber top strip, subtle `#FFFBEB` header tint, `escape_cost >= 1`.
- **Impossible**: `#DC2626` `2px` muted red border, diagonal subtle tint, explicit falsifier chip explaining **which single fact broke it** (never deleted silently!).
- When the margin between #1 and #2 falls `< 0.15`, the board displays a prominent **`UNRESOLVED`** badge in amber.

### 2.8 `ChartFrame` (Universal Accessible Wrapper)
Every visual (`F091–F098`: pedigree, penetrance curve, recurrence bars, segregation heatmap, kinship matrix, timeline, hypothesis lattice, reasoning flow) wraps inside `ChartFrame`:
- Header: Title, subtitle (`as of v7`), `Chart | Table` segmented toggle (mandatory WCAG data-table alternative!).
- Footer: Plain-English screen-reader summary (`alt` text), `EvidenceChips`, `Provenance`, `Export SVG / PNG / CSV`.
- Border: `1px solid var(--line)`, radius `10px`, white surface.

### 2.9 `ChipComposer` (Assistant Input Bar)
- Supports `@` individual mentions (`@III-1`, `@II-2`), `#` gene/variant/HPO mentions (`#LMNA`, `#HP:0001638`), and `/` commands (`/plan`, `/hunt`, `/tune`, `/compare`, `/export`).
- Mode chips below composer: **`Quick`** (fewer functions), **`Deep`** (up to 12 functions), **`Explain-steps`**.
- Attachment clip opens ingestion staging (never dumps raw unvalidated VCF text into LLM prompt!).
- Autosaves drafts per `(family_id, conversation_id)` in memory/draft store.

### 2.10 `CalculationCard` (Clinician Safe Alternative to Free Python)
Because clinicians do **not** run arbitrary Python, Care provides reviewed deterministic calculators: **Kinship**, **Carrier posterior with age**, **Penetrance adjuster**, and **Hardy-Weinberg**. Each displays editable numeric inputs, live tabular outputs with bounds, and an expandable `"Show formula & BIE function (F027/F049/F053)"` section.

### 2.11 `SuppressionBadge` & `RecipeCard`
Primarily owned by Research, exported in Care for shared audit/PDF parity:
- `SuppressionBadge`: Displays `< 5` hidden marker when viewing de-identified aggregate citations, explaining HIPAA/k-anonymity suppression.
- `RecipeCard`: Renders at the bottom of exported reports containing `plan_hash`, `ledger_version`, `knowledge_snapshot_id`, `model_rung`, and `timestamp_utc` for reproducibility.

---

## 3. Exact CSS / Tailwind Specs

```css
.epistemic-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 22px;
  padding: 0 8px 0 5px;
  border-radius: var(--radius-pill);
  font-size: 12px;
  font-weight: 500;
  line-height: 1;
  white-space: nowrap;
  border: 1px solid var(--line);
  background: var(--surface);
  color: var(--ink-900);
}
.epistemic-badge[data-state="verified_present"] {
  background: var(--portal-soft);
  border-color: var(--brand-200);
  color: var(--brand-900);
}
.epistemic-badge[data-state="verified_absent"] {
  background: var(--surface);
  border-color: #9FB9E3;
  color: var(--brand-900);
}
.epistemic-badge[data-state="unknown"] {
  background: #F4F7FB;
  border: 1px dashed #7C92B0;
  color: #3D516C;
}
.epistemic-badge[data-state="conflicting"] {
  background: var(--status-warn-soft);
  border: 1px solid #D97706;
  color: var(--status-warn-text);
}
.epistemic-badge[data-state="inferred"] {
  background: linear-gradient(90deg, #EBF3FF 0%, #FFFFFF 100%);
  border-color: #84B2F2;
  color: var(--brand-900);
}
.epistemic-badge[data-state="ghost"] {
  background: transparent;
  border: 1px dashed rgba(122, 135, 152, 0.6);
  color: var(--ink-600);
  opacity: 0.78;
}
.evidence-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 1px 6px;
  margin-inline-start: 3px;
  border-radius: 5px;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 500;
  color: var(--brand-700);
  background: var(--brand-50);
  border: 1px solid var(--brand-200);
  cursor: pointer;
  vertical-align: baseline;
  transition: background-color var(--dur-fast) var(--ease-clinical);
}
.evidence-chip:hover,
.evidence-chip[aria-expanded="true"] {
  background: var(--portal-soft);
  border-color: var(--brand-500);
}
.hypothesis-card[data-status="compatible"] { border-top: 3px solid var(--brand-700); }
.hypothesis-card[data-status="strained"]   { border-top: 3px dashed var(--status-warn); }
.hypothesis-card[data-status="impossible"] { border-top: 3px solid var(--status-danger); background: #FEFBFB; }
```

---

## 4. TypeScript Prop & Data Contracts

```ts
export interface EpistemicBadgeProps {
  state: EpistemicState;
  label?: string;                       // Auto-mapped by portal/mode (Clinician vs Family)
  qualifier?: string;                   // e.g. 'het', 'hemi', 'c.1621C>T'
  probability?: number;                 // 0..1 — required when state === 'inferred'
  familyMode?: boolean;                 // Switches copy to 'Not tested yet', etc.
  size?: 'xs' | 'sm' | 'md';
  onClick?: () => void;
}

export interface CertaintyStripProps {
  observed: number;
  inferred: number;
  unknown: number;
  conflicting?: number;
  activeFilter?: EpistemicState | 'all';
  onFilterChange?: (state: EpistemicState | 'all') => void;
  compact?: boolean;
}

export interface ConfidenceBandProps {
  label: string;
  point: number;                        // 0..1
  lower: number;                        // 0..1
  upper: number;                        // 0..1
  basisLabel: string;                   // e.g. 'Peeling (F051) + age cond. (F053)'
  assumptions: Array<{ key: string; value: string }>;
  format?: 'percent' | 'probability';
}

export interface ClaimProvenanceResponse {
  claim_id: string;
  statement: string;
  epistemic_state: EpistemicState;
  confidence_basis: string;
  plan_hash: string;
  ledger_version: number;
  evidence_rows: Array<{
    record_id: string;
    tier: 1 | 2 | 3;
    source_label: string;
    assay_scope: string;
    assay_exclusions?: string;
    ledger_version: number;
    function_id?: string;               // e.g. 'F052'
  }>;
  audit_status: 'passed' | 'repaired' | 'deterministic_only';
}

export interface HypothesisCardProps {
  id: string;
  modeName: string;                     // e.g. 'X-linked recessive (non-PAR)'
  status: 'compatible' | 'strained' | 'impossible';
  posterior: { point: number; lower: number; upper: number };
  marginToRunnerUp?: number;            // < 0.15 triggers UNRESOLVED banner
  escapeCost: number;
  supportingCount: number;
  unknownCount: number;
  falsifiers: Array<{
    state: EpistemicState;
    text: string;
    evidenceRecordId?: string;
  }>;
  onHighlightPedigree: (hypothesisId: string) => void;
  onAskFlip: (hypothesisId: string) => void;
}

export interface ChartFrameProps {
  title: string;
  subtitle?: string;
  ledgerVersion: number;
  altSummary: string;                   // Required WCAG non-visual description
  tableColumns: string[];
  tableRows: Array<Array<string | number>>;
  evidenceChips: Array<{ id: string; label: string; claimId: string }>;
  onExport: (format: 'svg' | 'png' | 'csv') => void;
  children: React.ReactNode;
}
```

---

## 5. Interaction Flows

### 5.1 Claim -> Provenance Inspection Flow
1. Clinician clicks `[F052]` `EvidenceChip` at the end of a sentence.
2. Chip transitions to `aria-expanded="true"` (`#EBF3FF`).
3. `ProvenancePopover` mounts anchored near chip (smart collision flip using Floating UI), fetching `GET /v1/claims/{claim_id}/provenance` with a 3-line skeleton shimmer (`< 120ms` cache hit).
4. Clinician clicks **`Pin`** to dock inside right Context Drawer, or **`Open in Ledger`** to deep-link to exact row highlighted in `brand-200`.

### 5.2 Hypothesis Cross-Highlighting
1. Hovering a `HypothesisCard` highlights its supporting and falsifying nodes subtly on the adjacent `PedigreeCanvas`.
2. Clicking **`Highlight on Pedigree`** pins the `Hypothesis` overlay on the canvas and draws amber zigzag outlines on any conflicting transmissions.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| Component | Loading | Error | Empty / Offline |
| :--- | :--- | :--- | :--- |
| `ProvenancePopover` | 3 shimmer rows matching derivation path | RFC 9457 inline row + `Retry` + `request_id` | Cached chips open offline; uncached show `"Offline — provenance unavailable"` |
| `CertaintyStrip` | Full-width `#EEF4FC` static/shimmer bar | Fallback text counts without bar | Shows `"No verified statements yet"` with link to Ingestion |
| `HypothesisCard` | 2-card skeleton (`168px` height) | Card border `#DC2626` + `E_TIER1` safe summary | Shows `"No competing modes computed — verify pedigree integrity (F026)"` |
| `ChartFrame` | Aspect-ratio locked shimmer frame (`CLS = 0`) | Friendly error + **Table view fallback** if SVG fails | Table view still works offline from cached payload |
| `ChipComposer` | Send button shows arc spinner; composer disables duplicate send | Restores draft text on `422`/`500` so nothing typed is lost! | Offline disables `Send`, saves draft locally |

**Reduced Motion**: Disables probability bar width transitions, popover scale entrance, and hypothesis card highlight pulses; updates state crisply in `0ms`.

---

## 7. Keyboard Shortcuts

| Shortcut | Component | Action |
| :--- | :--- | :--- |
| `Enter` / `Space` | `EvidenceChip` | Toggle `ProvenancePopover` |
| `Escape` | `ProvenancePopover` | Close popover and return focus to chip |
| `T` | `ChartFrame` (focused) | Toggle `Chart` ↔ `Table` view |
| `@` / `#` / `/` | `ChipComposer` | Open mention/command autocomplete menu |
| `Ctrl+Enter` | `ChipComposer` | Submit message regardless of multiline mode |
| `↑` | `ChipComposer` (empty) | Edit previous unsent/last question |

---

## 8. WCAG 2.2 AA Rules

- Every `EpistemicBadge` renders `<svg aria-hidden="true">` paired with exact visible text (`Verified present`, `Unknown`, etc.). Never hide the label solely inside a `title` attribute!
- `CertaintyStrip` includes `role="img"` + computed `aria-label="Certainty summary: 6 observed, 3 inferred, 2 unknown, 1 conflicting"` plus interactive filter buttons underneath.
- `ConfidenceBand` adds `role="meter"` or `aria-label="Carrier posterior 48 percent, range 34 to 63 percent"`.
- `ChartFrame` enforces a real HTML `<table>` (`<caption>`, `<th scope="col">`) accessible via the `Table` tab for screen readers and keyboard spreadsheet users.
- `ChipComposer` autocomplete listbox uses proper `aria-activedescendant` and announces count updates politely.

---

## 9. Backend API & Function Mappings

| Signature Component | Backend API / Event | Mapped F-Numbers |
| :--- | :--- | :--- |
| `EpistemicBadge` | `GET /v1/families/{id}/ledger` | `F020` (`get_epistemic_state`), `F019` (`list_ghost_nodes`), `F022` (`get_conflicts`) |
| `CertaintyStrip` | `GET /v1/runs/{id}/answer` | `F020`, `F067`, `F103` (`uncertainty_language_enforcer`) |
| `ConfidenceBand` | `AnswerBundle` posteriors | `F049`, `F051`, `F053`, `F060`, `F067` (`confidence_calibrator`) |
| `EvidenceChip` + `ProvenancePopover` | `GET /v1/claims/{claim_id}/provenance` | `F017` (`get_provenance_chain`), `F021` (`get_assay_scope`), `F102` |
| `PlanCard` | SSE `plan.created` + `GET /v1/runs/{id}` | `F012` (`plan_select_and_validate`), `F001–F010` envelope guards |
| `HypothesisCard` | `AnswerBundle` + `GET /v1/families/{id}/insights` | `F050` (`moi_falsification_lattice`), `F064`, `F065`, `F084` |
| `ChartFrame` | SSE `visual.ready` | `F090–F098` (`render_*` specs) |
| `CalculationCard` | Scenario / calc run endpoint | `F027`, `F049`, `F051`, `F053`, `F089` (`scenario_engine`) |
| `RecipeCard` | `POST /v1/runs/{id}/exports` | `F104` (`export_fhir_report`), `plan_hash`, `knowledge_snapshot_id` |

---

## 10. Anti-Patterns to Avoid

1. **NO drawing Unknown as hollow white**: That is the cardinal visual sin of clinical pedigree UI—Unknown *must* carry dotted ring + `#7C92B0` diagonal hatch!
2. **NO bare percentages anywhere**: Never show `"68%"` without lower/upper bounds or deterministic exact-value rationale.
3. **NO uncited factual claims**: Never render narrative assertions without at least one trailing `EvidenceChip` (`F102`).
4. **NO silently dropping impossible hypotheses**: Keep ruled-out modes visible in the board with their exact falsifier chip so clinicians understand *why* they were excluded.
5. **NO auto-expanding `ProvenancePopover` on accidental mouse pass**: Use `180ms` hover intent for preview and explicit click to pin.
6. **NO free-form Python execution box in Care**: Always use reviewed `CalculationCard` widgets inside clinical workflows.
7. **NO decorative colors that mimic epistemic states**: Never use `#D97706` amber for neutral badges or `#1252B8` solid dots as generic bullet points inside clinical tables.
8. **NO truncating HGVS strings without tooltip**: Always expose the complete normalized variant string (`c.1521_1523del`) on hover and copy.
9. **NO skipping the Table toggle in `ChartFrame`**: Charts without an accessible data table fail both WCAG AA and clinician copy-to-note workflows.
10. **NO exposing raw JSON inputs/outputs in `PlanCard` or step tooltips**: Respect backend strict SSE redaction.

---

## 11. Component-Level State Matrix & Real Claim Provenance JSON

### 11.1 `GET /v1/claims/{claim_id}/provenance` Sample Payload

```json
{
  "claim_id": "clm_8f2a9c41",
  "statement": "Mother (II-2) is an obligate carrier under X-linked inheritance.",
  "epistemic_state": "inferred",
  "confidence_basis": "BIE obligate carrier set (F052) + age-adjusted peeling (F051/F053)",
  "plan_hash": "sha256:9a4f8b21c90e4a12dd81c201",
  "ledger_version": 7,
  "evidence_rows": [
    {
      "record_id": "rec_var_014",
      "tier": 1,
      "source_label": "Lab A Targeted Panel",
      "assay_scope": "SNV/indel exon coverage 99.4%",
      "assay_exclusions": "Excludes deep intronic and exon-level deletions",
      "ledger_version": 7,
      "function_id": "F015"
    },
    {
      "record_id": "rec_var_009",
      "tier": 1,
      "source_label": "Lab A Sanger confirmation",
      "assay_scope": "Site-specific LMNA c.1621 only",
      "assay_exclusions": "Cannot detect mosaicism < 15% VAF or CNV",
      "ledger_version": 6,
      "function_id": "F021"
    }
  ],
  "audit_status": "passed"
}
```

### 11.2 Complete Signature Component Print & Monochrome Survivability Matrix

| Component | Monochrome PDF Print Treatment | Screen-Reader Spoken Summary |
| :--- | :--- | :--- |
| `EpistemicBadge` | SVG hatch renders crisp grey diagonal lines for `Unknown`; solid black for `Present`; hollow for `Absent`; zigzag stroke for `Conflict` | `"Unknown, hatched ring"` / `"Verified present"` |
| `CertaintyStrip` | Uses distinct pattern fills (solid / dotted / hatched) + numeric legend directly below bar | `"Certainty summary: 6 observed, 3 inferred, 2 unknown, 1 conflicting"` |
| `ConfidenceBand` | Prints crisp bracket ticks `[---◆---]` with numeric bounds (`48%, 95% CI 34 to 63 percent`) | `"48 percent, range 34 to 63 percent, based on genotype peeling"` |
| `HypothesisCard` | Preserves top border style (`solid` / `dashed` / `double`) + uppercase text tag (`COMPATIBLE` / `STRAINED` / `IMPOSSIBLE`) | `"Hypothesis: X-linked recessive, compatible, margin plus 0.41"` |
| `ChartFrame` | Embeds SVG + optional compact summary data table below chart when printing clinical reports | `"Chart title, ledger version 7. Press T to switch to data table."` |

### 11.3 `ChipComposer` Slash Command Registry (Care Clinician)

| Slash Command | Available in Family Mode? | Inserts / Triggers | Backend Functions Selected |
| :--- | :-: | :--- | :--- |
| `/plan` | No | Requests editable `PlanCard` before running | `F012` (`plan_select_and_validate`) |
| `/hunt` | No | Multi-source evidence search across ledger + `P01–P16` | `F013–F022`, `F041–F042`, `F076` |
| `/tune` | No | Opens non-persistent What-If simulation drawer | `F051`, `F053`, `F060`, `F089` |
| `/compare` | No | Compares two relatives, variants, or ledger versions | `F022`, `F023`, `F029`, `F035` |
| `/export` | No | Opens FHIR / PDF / JSON export sheet | `F104` (`export_fhir_report`) |

### 11.4 Production QA / Storybook Acceptance Checklist
- [ ] Verify every one of the 6 epistemic badges renders distinctly under simulated **deuteranopia**, **protanopia**, **achromatopsia**, and **grayscale print**.
- [ ] Verify `ConfidenceBand` refuses to render (TypeScript compile error + dev warning) if `lower` or `upper` is omitted.
- [ ] Verify clicking `[Pin]` on `ProvenancePopover` moves content into the right Context Drawer without losing scroll position in the thread.
- [ ] Verify `@III-1` mention chip renders inline inside `ChipComposer` and deletes atomically on single `Backspace`.
- [ ] Verify `CalculationCard` outputs update instantaneously in tabular numerals and expand formula citations (`F027`, `F049`, `F053`).

