# 08 — Family Overview & Key Findings (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode)
> **Route**: `/care/families/:id`
> **Scope**: The clinical "Case Brief" landing page for an open family—3-column bento architecture featuring **Family Summary** (left), **Key Findings & Current Best Explanation** (center), and **Open Questions & Data-Quality Alerts** (right), unified beneath a persistent `CertaintyStrip` header and one-click jumps to Pedigree Studio, Risk & Tests, Ledger, and Case Copilot.
> **Ideology**: *"In ten seconds, a clinician grasps what is observed, what is inferred, what is still unknown, and which single test would settle any disagreement."*
> **Backend anchor**: `GET /v1/families/{id}`, `GET /v1/families/{id}/ledger`, `GET /v1/families/{id}/insights`, `GET /v1/families/{id}/versions`, `F013`, `F018–F024`, `F038`, `F050`, `F051`, `F084`, `F085`, `P01–P16`.

---

## 1. Layout & ASCII Wireframe (`xl >= 1440px`)

```text
+---------------------------------------------------------------------------------------------------+
| Families / F-042                                 [v7 · Latest]  [Preview as family]  [Ask Copilot]|
| F-042 · 3 generations · 14 members · Proband: III-1 (male) · Primary locus: LMNA (NM_170707.4)   |
| CertaintyStrip: [███████████████████████|▓▓▓▓▓▓▓▓▓|/////////] ● 8 Observed · ◑ 2 Inferred · ◌ 4 Unk|
+---------------------------------------------------------------------------------------------------+
| LEFT RAIL (col-span-3)          | CENTER FOCUS (col-span-6)              | RIGHT RAIL (col-span-3)|
|                                 |                                        |                        |
| +-----------------------------+ | +------------------------------------+ | +--------------------+ |
| | FAMILY SUMMARY              | | | CURRENT BEST EXPLANATION           | | | OPEN QUESTIONS     | |
| |-----------------------------| | |  [UNRESOLVED · margin +0.09]       | | | (F084 / F085)      | |
| | ● Verified present     5    | | |                                    | | |--------------------| |
| | ○ Verified absent      3    | | | #1  X-linked recessive (non-PAR)   | | | 1. Test II-2       | |
| | ◌ Unknown (untested)   4    | | |     [████████████░░░░░] 48% (35-62)| | |    Mother · Panel  | |
| | ◐ Conflicting          1    | | |     Escape cost: 0 · 2 unknowns    | | |    Flips #1 vs #2  | |
| | ⬚ Ghost (anecdote)     1    | | |                                    | | |    [Ask about II-2]| |
| |-----------------------------| | | #2  Autosomal dominant (de novo)   | | |                    | |
| | Generations:           3    | | |     [██████████░░░░░░░] 39% (26-53)| | | 2. Re-assay II-1   | |
| | Proband:          III-1*    | | |     Escape cost: 0 · 2 unknowns    | | |    Add del/dup CNV | |
| | Admissibility:   ● Pass     | | |                                    | | |    Info gain: Med  | |
| |-----------------------------| | | [!] Top two within 0.15 margin.    | | +--------------------+ |
| | KEY VARIANTS (2)            | | | [Open Hypothesis Board ->]         | |                        |
| | LMNA c.1621C>T     ● Tier 1 | | +------------------------------------+ | +--------------------+ |
| | TTN  c.44102G>A    ◌ VUS    | |                                        | | DATA QUALITY (3)   | |
| |-----------------------------| | +------------------------------------+ | |--------------------| |
| | [Mini Pedigree Thumbnail]   | | | KEY FINDINGS · P01–P16 (4 active)  | | | ◐ True conflict    | |
| |   (I-1)--[]--(I-2)          | | |------------------------------------| | |   Lab A vs B on    | |
| |      [II-1]--(*)            | | | [● Strong] P02 Skipped generation  | | |   II-3 c.1621C>T   | |
| | [Open Pedigree Studio ->]   | | |   II-2 unaffected/untested carrier | | |   [Inspect diff]   | |
| +-----------------------------+ | |   [III-1] [I-2]  [Show on tree]    | | |                    | |
|                                 | |                                    | | | ✓ Notation-only    | |
|                                 | | [● Strong] P03 No male-to-male     | | |   Resolved (v6->v7)| |
|                                 | |   0 of 3 paternal paths transmit   | | |                    | |
|                                 | |                                    | | | [!] Homology guard | |
|                                 | | [◐ Alert]  P13 Conflict propagat.  | | |   F038 paralog     | |
|                                 | |   Impacts II-2 posterior (±14%)    | | |   caution region   | |
|                                 | | [View all 16 detectors ->]         | | +--------------------+ |
|                                 | +------------------------------------+ |                        |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Three-Column Clinical Architecture

### 2.1 Left Column — Family Summary (`col-span-3`, `min-w-[260px]`)
1. **Epistemic Census**: Clickable count rows for all 5 member states (`Verified present`, `Verified absent`, `Unknown`, `Conflicting`, `Ghost`). Clicking any row deep-links straight to `/care/families/:id/ledger?state={state}`.
2. **Structural Facts**: Generation span (`3`), Proband (`III-1*`), Kinship max/consanguinity flag (`None` / `F = 0.0625`), and `F024` admissibility badge (`● Pass` or clickable `Needs data: 2`).
3. **Key Variants Card**: Lists normalized HGVS strings (`JetBrains Mono`, slashed zero, `F035–F037` MANE Select transcript tooltip) + `EpistemicBadge` + Tier tag (`Tier 1`, `VUS`).
4. **Interactive Mini Pedigree Thumbnail**: Live lightweight SVG preview of the family tree (`180px` height) with zero text clutter—clicking anywhere jumps straight to **Pedigree Studio** (`/care/families/:id/pedigree`).

### 2.2 Center Column — Key Findings & Current Best Explanation (`col-span-6`)
1. **Current Best Explanation Card** (anchored top center):
   - Always compares **#1 leading mode vs #2 runner-up** with `ConfidenceBand` intervals (`point` + `lower–upper`), `escape_cost`, and `unknowns`.
   - **Signature Safety Flag**: Whenever `margin < 0.15`, displays a prominent amber **`UNRESOLVED`** banner with exact copy: *"Top two explanations are within the uncertainty margin (Δ = 0.09). Do not treat either as definitive."*
   - One-click **`Open Hypothesis Board ->`** navigates to `/care/families/:id/risk`.
   - **`What would flip this?`** link opens a crisp inline strip naming the single fact (e.g., *"If II-2 tests negative on SNV+del panel, X-linked recessive becomes strained"*).
2. **Key Findings (`P01–P16` Top Insights)**:
   - Ordered strictly by strength (`Strong` > `Moderate` > `Caveat`) and safety priority (`P13 conflict propagation`, `P16 Mendelian inconsistency` float up automatically).
   - Each card includes: strength pill, plain deterministic statement, `EvidenceChips` (e.g., `[III-1]`, `[I-2]`), caveats line, **`Show on tree`** (opens Pedigree Studio with `Insights` overlay pre-selected for that detector!), and **`Ask assistant`**.
   - Stale findings (computed at older ledger version) render muted with amber `Stale (v6)` tag and quick **`Recompute`** trigger.

### 2.3 Right Column — Open Questions & Data-Quality Alerts (`col-span-3`, `min-w-[260px]`)
1. **Open Questions (Ranked Testing Gaps)**:
   - Top 3 recommendations from `F084` (`minimal_discriminating_test`) and `F085` (`test_gap_report`).
   - Shows target member (`II-2 mother`), assay scope required (`Panel SNV+del`), hypotheses separated (`Flips #1 vs #2`), and one-click **`Ask about II-2`**.
2. **Data-Quality Alerts** (Deterministic Guardrails):
   - **True conflicts** (`◐` amber `#D97706`, from `F022`): E.g., Lab A reported heterozygous vs Lab B wild-type at same locus -> `[Inspect diff]`.
   - **Notation-only conflicts resolved** (calm muted teal `✓`): Separates harmless HGVS normalization differences (`c.1621del` vs `3'-shifted`) from true biological disagreement!
   - **Homology / Paralog Risks** (`F038 homology_guard`): Warns if short-read panels cover pseudogene/look-alike regions.
   - **Assay Exclusion Reminders** (`F021 get_assay_scope`): E.g., *"Sanger on II-1 excludes exon deletions and low-VAF mosaicism."*

### 2.4 Sub-Header Utility Actions
- **`Preview as family`**: Opens a clean modal/side-by-side preview displaying *only* the currently released plain-language blocks (`PATIENT_MEDIATED` view) so clinicians immediately verify zero jargon leaks.
- **`Ask Copilot`**: Opens bottom/side Assistant Dock pre-scoped to `F-042 · v7` with suggested prompts dynamically sourced from the active testing gaps (never hallucinated prompts!).

---

## 3. Exact CSS / Tailwind Specs

```css
.overview-header {
  background: var(--surface);
  border-bottom: 1px solid var(--line);
  padding: 16px 24px 14px;
}
.overview-bento {
  display: grid;
  grid-template-columns: minmax(260px, 3fr) minmax(380px, 6fr) minmax(260px, 3fr);
  gap: var(--bento-gap);
  padding: 16px 24px 32px;
  max-width: 1520px;
  margin-inline: auto;
  align-items: start;
}
@media (max-width: 1199px) {
  .overview-bento { grid-template-columns: 1fr 1fr; }
  .overview-center { grid-column: 1 / -1; order: -1; }
}
@media (max-width: 767px) {
  .overview-bento { grid-template-columns: 1fr; padding: 12px; }
}
.unresolved-banner {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: var(--radius-pill);
  background: var(--status-warn-soft);
  border: 1px solid var(--status-warn);
  color: var(--status-warn-text);
  font-size: 12px;
  font-weight: 600;
  letter-spacing: 0.02em;
}
.finding-card {
  padding: 14px 16px;
  border-bottom: 1px solid #EEF3F9;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.finding-card:last-child { border-bottom: none; }
.finding-card[data-stale="true"] {
  background: #FAFBFE;
  opacity: 0.82;
}
.finding-card[data-severity="alert"] {
  box-shadow: inset 3px 0 0 var(--status-warn);
}
.mini-pedigree-thumb {
  height: 170px;
  border: 1px solid var(--line);
  border-radius: var(--radius-ctrl);
  background: var(--brand-50);
  background-image: radial-gradient(rgba(18, 82, 184, 0.09) 1px, transparent 1px);
  background-size: 14px 14px;
  display: grid;
  place-items: center;
  cursor: pointer;
  overflow: hidden;
  transition: border-color var(--dur-fast) var(--ease-clinical);
}
.mini-pedigree-thumb:hover {
  border-color: var(--brand-500);
}
```

---

## 4. TypeScript Prop & Data Contracts

```ts
export interface FamilySummaryData {
  family_id: string;
  label: string;
  current_version: number;
  viewing_version: number;
  generations: number;
  proband_label: string | null;
  primary_locus?: { gene: string; transcript?: string; hgvs?: string };
  census: {
    verified_present: number;
    verified_absent: number;
    unknown: number;
    conflicting: number;
    ghost: number;
    inferred_statements: number;
  };
  admissibility: 'pass' | 'needs_data' | 'blocked';
  missing_slots: string[];
  key_variants: Array<{
    variant_id: string;
    gene: string;
    hgvs_c: string;
    mane_transcript?: string;
    epistemic_state: EpistemicState;
    tier: 1 | 2 | 3;
    classification_tag?: string;       // e.g. 'P/LP' | 'VUS'
  }>;
}

export interface KeyFindingInsight {
  insight_id: string;
  detector_code: string;               // 'P01'..'P16'
  title: string;
  statement: string;
  strength: 'strong' | 'moderate' | 'caveat' | 'alert';
  evidence_chips: Array<{ id: string; label: string; claim_id?: string }>;
  caveat?: string;
  computed_at_version: number;
  is_stale: boolean;
  member_ids: string[];                // Used for 'Show on pedigree' deep-link
}

export interface BestExplanationSummary {
  is_unresolved: boolean;
  margin: number;                      // #1 minus #2 posterior
  top_two: Array<{
    hypothesis_id: string;
    mode_name: string;
    status: 'compatible' | 'strained' | 'impossible';
    point: number;
    lower: number;
    upper: number;
    escape_cost: number;
    unknown_count: number;
  }>;
  flip_statement: string;              // 'If II-2 tests negative...'
}

export interface DataQualityAlert {
  id: string;
  kind: 'true_conflict' | 'notation_resolved' | 'homology_risk' | 'assay_exclusion' | 'parentage_check';
  title: string;
  summary: string;
  function_source: 'F021' | 'F022' | 'F032' | 'F038';
  target_route?: string;
  severity: 'danger' | 'warn' | 'info' | 'resolved';
}

export interface FamilyOverviewProps {
  summary: FamilySummaryData;
  bestExplanation: BestExplanationSummary | null;
  findings: KeyFindingInsight[];
  openQuestions: TestingGapItem[];
  qualityAlerts: DataQualityAlert[];
  onFilterLedgerByState: (state: EpistemicState) => void;
  onShowFindingOnPedigree: (insight: KeyFindingInsight) => void;
  onAskAboutMember: (memberLabel: string) => void;
  onPreviewAsFamily: () => void;
  onRecomputeInsights: () => Promise<void>;
}
```

---

## 5. Interaction Flows

### 5.1 Historical Time-Travel Consistency
If the clinician scrubs back to `v5` (from `v7`), **every single card** on Overview re-renders `"as of v5"` simultaneously, displays a subtle `#FEF3C7` top ribbon (`"Viewing historical snapshot v5 of 7 — insights reflect v5 state"`), and swaps primary action to **`Jump back to v7`**.

### 5.2 Finding -> Pedigree Deep Link
Clicking **`Show on tree`** on `P02 Skipped generation` navigates to `/care/families/:id/pedigree?overlay=insights&focusInsight=P02`, automatically pulsing the exact connecting transmission edges (`I-2 -> II-2 -> III-1`) on entry (static highlight if reduced motion!).

### 5.3 Conflict Drill-Down
Clicking **`Inspect diff`** on a `true_conflict` alert opens the Ledger Evidence tab filtered directly to the two disagreeing lab records side by side, displaying assay scope, date, tier, and exact normalization delta.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Behaviour |
| :--- | :--- |
| **Brand-New Empty Family (`0 members`)** | Replaces center/right cards with calm onboarding checklist: `1. Upload PED / VCF / JSON` -> `2. Review & commit v1` -> `3. Run initial insights`. Primary button: `[Start ingestion]`. |
| **No Insights Yet** | Center Findings card shows `"No detector findings computed yet for v7"` + `[Run P01–P16 analysis]` button. |
| **Insufficient Data for Explanation** | Best Explanation card stays visible (never blank!) showing `Insufficient data` badge + exact missing slots from `F024` + link to Testing Gaps. |
| **Loading** | Exact 3-column bento skeleton preserving thumbnail height (`170px`) and `CertaintyStrip` (`CLS < 0.01`). |
| **Partial API Error** | Insights or Quality Alerts card degrades independently with inline RFC 9457 box + `Retry`; Summary & Mini Pedigree remain usable. |
| **Offline** | Disables `Recompute` and `Preview refresh`; displays cached version badge (`v7 · Offline copy`). |
| **Reduced Motion** | Instant tab/link highlight transitions, static mini pedigree hover border, no fade slide on drawers. |

---

## 7. Keyboard Shortcuts

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| `P` | Family Overview | Jump to Pedigree Studio |
| `L` | Family Overview | Jump to Ledger |
| `R` | Family Overview | Jump to Risk & Tests (Hypothesis Board) |
| `I` | Family Overview | Jump to Insights |
| `H` | Family Overview | Toggle Version Scrubber |
| `A` | Family Overview | Open Case Copilot scoped to this family |

---

## 8. WCAG 2.2 AA Rules

- **Reading order**: DOM order places `Header` -> `Current Best Explanation` -> `Key Findings` -> `Open Questions` -> `Data Quality` -> `Summary` logically (CSS Grid positions Summary left on widescreen while screen readers & mobile see the primary clinical verdict right after the header!).
- **Mini Pedigree SVG**: Wrapped with `role="img"` and meaningful `aria-label="Preview of F-042 pedigree, 3 generations, 14 members. Activate to open full interactive Pedigree Studio."` inside a real `<button>`.
- **Conflict vs Resolved badges**: Distinguish amber zigzag/half-circle (`◐ True conflict`) from teal check (`✓ Notation-only resolved`) with explicit visible text prefixes.
- **Evidence chips**: Keyboard focusable with `Enter` opening `ProvenancePopover` and `Esc` closing cleanly.

---

## 9. Backend API & Function Mappings

| Overview Section | Backend Endpoint | Mapped F-Numbers |
| :--- | :--- | :--- |
| Header census & `CertaintyStrip` | `GET /v1/families/{id}` + `/ledger?version=` | `F013`, `F018`, `F019`, `F020`, `F024` |
| Key variants | `GET /v1/families/{id}/ledger` | `F015`, `F035–F037` (`normalize_variant`, `mane`) |
| Mini pedigree thumbnail | `GET /v1/families/{id}/pedigree?version=` | `F025`, `F030`, `F091` (`PedigreeSpec`) |
| Current best explanation | Latest run `AnswerBundle` / insights summary | `F050` (`lattice`), `F051` (`peeling`), `F067` |
| Key findings (`P01–P16`) | `GET /v1/families/{id}/insights?version=` | All `P01–P16` detectors |
| Open questions (testing gaps) | Insights / deterministic ranking | `F084` (`minimal_discriminating_test`), `F085` |
| Data-quality alerts | Ledger conflicts & verification checks | `F021`, `F022`, `F032`, `F038` (`homology_guard`) |
| Provenance popover | `GET /v1/claims/{claim_id}/provenance` | `F017`, `F102` |

---

## 10. Anti-Patterns to Avoid

1. **NO hiding `UNRESOLVED` when top two modes are close (`Δ < 0.15`)**: Always highlight ambiguity loudly and calmly—overconfidence is the exact fear Care removes.
2. **NO merging notation-only diffs with true biological conflicts**: Clinicians lose trust fast if `c.1621del` formatting noise alarms like a real lab contradiction.
3. **NO bare percentages on the #1/#2 explanations**: Always show `ConfidenceBand` intervals and basis (`peeling + age`).
4. **NO clickable mini pedigree with tiny overlapping text labels**: Render clean uncluttered nodes on the thumbnail; save detailed overlays for Pedigree Studio.
5. **NO showing stale insights without their version badge**: Always stamp `Computed at v6 (HEAD v7)` loudly so nobody mistakes outdated reasoning for current truth.
6. **NO burying `Preview as family` inside deep settings**: Keep it accessible directly from the Overview header before any summary is shared.
7. **NO AI-invented suggested questions**: Pull Open Questions deterministically from `F084`/`F085`.
8. **NO silent hiding of `assay_exclusion` warnings**: Always surface missing deletion/CNV/mosaicism coverage in Data-Quality Alerts.
9. **NO dropping `CertaintyStrip` when a family is sparse**: Sparse families benefit *most* from seeing an honest hatched `Unknown` majority!
10. **NO mixing historical `v5` cards with HEAD `v7` alerts**: All cards lock atomically to the same `viewing_version`.

---

## 11. Complete `P01–P16` Insight Detector Display Registry

Every detector badge appearing in **Key Findings** uses a concise clinical label, strength classification, and Pedigree Studio highlight rule:

| Code | Detector Display Title | Overlay Arc / Node Highlight | Default Severity Weight |
| :-: | :--- | :--- | :-: |
| `P01` | Vertical transmission | Highlight parent → child affected chain | Strong |
| `P02` | Skipped generation | Dashed arc through unaffected/untested bridge | Strong |
| `P03` | Male-to-male transmission | Highlight father → son pairs (rules out XL!) | Strong |
| `P04` | Sex bias | Subtle badge tally on affected sex | Moderate |
| `P05` | Consanguinity loop | Double-line union loop highlight (`F031`) | Strong |
| `P06` | Maternal-line only | Maternal pedigree ribbon (`F057` MT cue) | Strong |
| `P07` | Anticipation signal | Onset-age delta badge across generations (`F073`) | Moderate |
| `P08` | Branch clustering | Soft enclosure halo on clustered kindred | Moderate |
| `P09` | Co-segregation | Genotype-phenotype concordance highlight (`F044`) | Strong |
| `P10` | Shared variants | Variant chip badge across carriers | Moderate |
| `P11` | Discordance | Zigzag subtle mark on genotype/phenotype mismatch | Alert |
| `P12` | Testing gap | Hatched pulse hint on highest-value untested node | Action |
| `P13` | Conflict propagation | Amber ring radiating from conflicting record | Alert |
| `P14` | Fragile inference | Dashed warning outline on sensitivity-prone posterior | Caveat |
| `P15` | Cohort shift | Info pill citing reference cohort variance | Caveat |
| `P16` | Mendelian inconsistency | Red dashed ring on impossible transmission | Critical |

---

## 12. `"Preview as Family"` Modal Wireframe

Clicking **`Preview as family`** in the Overview header opens a true side-by-side safety preview showing **exactly** what an invited `PATIENT_MEDIATED` relative would see right now:

```text
+---------------------------------------------------------------------------------------------------+
|  Preview as Family · F-042  (Read-only simulation — nothing released)                [Close ×]    |
|  [!] Showing ONLY blocks explicitly marked Released. 2 clinician drafts & all probabilities hidden|
+---------------------------------------------------------------------------------------------------+
|          +-------------------------------------------------------------------------------+        |
|          |  [Family Mode View · Large Text 17px · Mobile-safe]                           |        |
|          |                                                                               |        |
|          |  What your care team has shared                                               |        |
|          |  ---------------------------------------------------------------------------  |        |
|          |  ● What was found                                                             |        |
|          |    A change in the LMNA gene was found in your son's test.                    |        |
|          |                                                                               |        |
|          |  ● What is not known yet                                                      |        |
|          |    Other family members have not been tested yet. We cannot say yet whether   |        |
|          |    this gene change started with him or was passed down.                      |        |
|          |                                                                               |        |
|          |  ● Next step                                                                  |        |
|          |    Your care team can talk with you about optional testing for Mom.           |        |
|          |  ---------------------------------------------------------------------------  |        |
|          |  Reading level check: ● Grade 7 (Plain language passed)                       |        |
|          +-------------------------------------------------------------------------------+        |
|                                                                   [Open Release Centre ->]        |
+---------------------------------------------------------------------------------------------------+
```

---

## 13. Responsive Reflow, i18n Keys & QA Checklist

### 13.1 Tablet / Mobile Column Ordering (`< 1200px`)
1. Header + `CertaintyStrip` (full width)
2. **Current Best Explanation** (promoted first via `order: -1` so critical `UNRESOLVED` warnings never scroll below the fold!)
3. **Key Findings (`P01–P16`)**
4. **Data-Quality Alerts** & **Open Questions** (2-col on tablet, stacked on phone)
5. **Family Summary** + Mini Pedigree thumbnail

### 13.2 Canonical i18n Keys
- `overview.unresolved`: `"UNRESOLVED · top two within uncertainty margin"`
- `overview.flip_prompt`: `"What would flip this?"`
- `overview.preview_family`: `"Preview as family"`
- `overview.data_quality`: `"Data-quality alerts"`
- `overview.notation_resolved`: `"Notation-only conflict resolved"`
- `overview.open_questions`: `"Open questions & testing gaps"`

### 13.3 Production QA / Acceptance Checklist
- [ ] Verify `UNRESOLVED` amber banner appears automatically whenever `|posterior_1 - posterior_2| < 0.15`.
- [ ] Verify clicking any row in **Epistemic Census** navigates to `/care/families/:id/ledger?state=...` with that exact filter applied.
- [ ] Verify `Show on tree` on `P02` opens Pedigree Studio with `Insights` overlay active and `P02` edges highlighted.
- [ ] Verify switching Version Scrubber to `v5` updates Summary, Best Explanation, Findings, Quality Alerts, and Mini Pedigree atomically to `v5`.
- [ ] Verify `Preview as family` displays **zero** HGVS strings (unless explicitly released), zero F-numbers, zero `UNRESOLVED` jargon, and zero unapproved probability intervals.
- [ ] Verify Data-Quality card visually distinguishes amber `True conflict` (`◐`) from teal `Notation-only resolved` (`✓`).
- [ ] Verify Mini Pedigree thumbnail carries complete accessible `aria-label` describing generation count, member count, and proband.
- [ ] Verify `F038` homology/paralog guard and `F021` assay exclusions appear clearly without being collapsed inside hidden drawers.

---

## 14. Sample Overview Data Bundle & Empty Family Onboarding

### 14.1 Brand-New Empty Family State (`0 members` committed)

```text
+---------------------------------------------------------------------------------------------------+
| Families / F-099                                               [v0 · Empty]   [Ask Copilot]       |
| CertaintyStrip: [ No verified statements yet — upload initial pedigree or variant record ]        |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|                          Set up Family F-099 to start clinical analysis                           |
|                                                                                                   |
|   [ 1 ]  Upload records           VCF, PED, CSV, TSV, JSON, or FHIR R4 FamilyMemberHistory        |
|   [ 2 ]  Validate & diff          Automatic R1–R9 integrity checks + notation normalization       |
|   [ 3 ]  Commit immutable v1      Review diff, confirm, and run P01–P16 pattern detectors         |
|                                                                                                   |
|                        [ + Upload initial family records ]    [ Open Ledger ]                     |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

### 14.2 Sample `BestExplanationSummary` JSON Contract

```json
{
  "is_unresolved": true,
  "margin": 0.09,
  "top_two": [
    {
      "hypothesis_id": "hyp_xlr",
      "mode_name": "X-linked recessive (non-PAR)",
      "status": "compatible",
      "point": 0.48,
      "lower": 0.35,
      "upper": 0.62,
      "escape_cost": 0,
      "unknown_count": 2
    },
    {
      "hypothesis_id": "hyp_ad_dn",
      "mode_name": "Autosomal dominant (de novo)",
      "status": "compatible",
      "point": 0.39,
      "lower": 0.26,
      "upper": 0.53,
      "escape_cost": 0,
      "unknown_count": 2
    }
  ],
  "flip_statement": "If II-2 (mother) tests negative on SNV+del panel, X-linked recessive becomes strained (escape cost +1)."
}
```

### 14.3 Safe Non-PHI Telemetry & Performance Budget
- **Time-to-First-Card**: `< 220ms` p95 with parallel fetch of `/families/{id}`, `/pedigree`, and `/insights` (never waterfall sequentially!).
- **Telemetry events**: `care.overview.viewed`, `care.overview.preview_family_opened`, `care.overview.finding_jump_pedigree` (`{ detector_code }`), `care.overview.census_filter_clicked` (`{ epistemic_state }`).
- **Print summary**: `@media print` collapses 3-column bento to clean stacked monograph preserving `CertaintyStrip` SVG hatch, `UNRESOLVED` amber/border notice, and `SYNTHETIC DATA` watermark.


