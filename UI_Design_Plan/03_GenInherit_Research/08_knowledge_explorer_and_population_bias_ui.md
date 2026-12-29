# 08 — Knowledge Explorer and Population Bias UI

```text
====================================================================================================
 DOCUMENT  : 08_knowledge_explorer_and_population_bias_ui.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTES    : /research/knowledge  |  /research/knowledge/:source/:entityId
 DENSITY   : Compact default (14px base, 28-32px reference tables, tabular-nums scientific notation)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Purpose & Epistemic Stance

Curated genomic knowledge bases (`ClinVar`, `gnomAD`, `HPO`, `ClinGen`, `OMIM`) are **living, versioned snapshots with well-documented Eurocentric sampling bias**. Researchers frequently misinterpret "absent in gnomAD" as "rare globally" or cite drifted ClinVar assertions without noting snapshot dates.

`/research/knowledge` makes three things impossible to miss:
1. **Exact Snapshot Pinning & Licence Chips** on every single table, lookup, and variant row.
2. **Ancestry-Stratified Frequency Views** paired with an unmistakable **Population Bias Warning** whenever a population is under-represented (low allele number `AN`, wide Wilson CI, or missing cohort coverage).
3. **"Used in Analyses" Reverse Lineage** linking every snapshot to the exact saved analyses that depend on it—so updating from `ClinVar 2026.04` to `2026.08` immediately exposes downstream impact.

---

## 2. Full Page Wireframes

### 2.1 Knowledge Explorer Overview & Table Browser (`/research/knowledge`)

```text
+--------------------------------------------------------------------------------------------------+
| KNOWLEDGE EXPLORER                                      [Snapshot Policy: Pinned]  [Check Updates]|
| Browse curated gene-disease, allele-frequency, and phenotype resources with licence & bias gates.|
+--------------------------------------------------------------------------------------------------+
| SOURCE SNAPSHOT STRIP (clickable cards, pinned versions synced to top Version Bar)               |
| +---------------------+ +---------------------+ +---------------------+ +----------------------+ |
| | ClinVar             | | gnomAD              | | HPO                 | | ClinGen / Lit Refs   | |
| | 2026.08 [● Pinned]  | | v4.1    [● Pinned]  | | v24     [● Pinned]  | | 2026-Q3 [● Pinned]   | |
| | [CC0 / Public Dom.] | | [ODC-BY / CC-BY]    | | [HPO Licence]       | | [CC-BY-4.0]          | |
| | Used in: 5 analyses | | Used in: 6 analyses | | Used in: 4 analyses | | Used in: 2 analyses  | |
| | [Update: none]      | | [! Bias alert: 4]   | | [Update: v24.1 out] | | [f082 lookup ready]  | |
| +---------------------+ +---------------------+ +---------------------+ +----------------------+ |
+--------------------------------------------------------------------------------------------------+
| TABS: [Gene–Disease]  [Allele Frequencies (gnomAD)]  [Phenotypes (HPO)]  [Literature (f082)]     |
+--------------------------------------------------------------------------------------------------+
| Search: [#BRCA1, HP:0003002, c.68_69del...]   [Filter: Pop bias flagged]   [Used in my project]  |
+--------------------------------------------------------------------------------------------------+
| GENE / VARIANT         SOURCE       CLASSIFICATION    MAX POP AF       POP. BIAS         USED IN |
| ------------------------------------------------------------------------------------------------ |
| BRCA1                  ClinVar      ● Pathogenic      2.41e-4 (NFE)    [!] Under-rep:    3 an.   |
| c.68_69delAG           2026.08      ★★★ (3-star)      [CI: 1.9–3.0e-4]  AFR, SAS, OCE    [View]  |
| ------------------------------------------------------------------------------------------------ |
| LMNA                   ClinVar      ◐ Conflicting     1.12e-5 (ALL)    [!] Sparse AN     2 an.   |
| c.1580G>A              2026.08      ★☆☆ (1-star)      [CI: 0.3–2.8e-5]  (3 pops AN<2k)   [View]  |
| ------------------------------------------------------------------------------------------------ |
| LDLR                   ClinGen      ● Definitive      —                [●] Balanced      4 an.   |
| Familial hyperchol.    2026-Q3      AD / Semi-dom     Panel curated    cohort coverage   [View]  |
| ------------------------------------------------------------------------------------------------ |
| MYBPC3                 gnomAD       ◌ Unclassified    8.90e-4 (SAS)    [!] Missing in    1 an.   |
| c.3624delC             v4.1         Not in ClinVar    [CI: 6.1–1.3e-3]  ref. EUR panel   [View]  |
+--------------------------------------------------------------------------------------------------+
```

### 2.2 Variant / Gene Detail with Ancestry-Stratified Frequency & Population Bias Warning

```text
+--------------------------------------------------------------------------------------------------+
| <- Knowledge Explorer  /  BRCA1:c.68_69delAG       [ClinVar 2026.08] [gnomAD v4.1] [CC-BY-4.0]   |
+--------------------------------------------------------------------------------------------------+
| +==============================================================================================+ |
| | [AlertTriangle #D97706] POPULATION BIAS WARNING — UNDER-REPRESENTED REFERENCE COHORTS        | |
| | 78.4% of assayed alleles (AN) for this variant come from European (NFE + ASJ + FIN) groups.  | |
| | AFR, SAS, EAS, and OCE fall below the reference precision floor (AN < 10,000 or wide 95% CI).| |
| | Absence or zero AC in those groups MUST NOT be read as proof of global rarity (◌ Unknown).   | |
| | Recommended action: Report ancestry-stratified AFmax (Grpmax FAF) rather than global AF.     | |
| +==============================================================================================+ |
|                                                                                                  |
| ANCESTRY-STRATIFIED ALLELE FREQUENCY (ChartFrame: Toggle Data Table / Export SVG/CSV)            |
| +----------------------------------------------------------------------------------------------+ |
| | Group   AC / AN (exact ref.)   Allele Freq (95% Wilson CI)         Coverage Status           | |
| | -------------------------------------------------------------------------------------------- | |
| | ASJ     42 / 29,412            1.43e-3  [────●─────] [1.06–1.93e-3]  ● Well-powered          | |
| | NFE     21 / 87,120            2.41e-4  [──●───]     [1.57–3.69e-4]  ● Well-powered          | |
| | AMR      4 / 19,200            2.08e-4  [──●───────] [0.81–5.35e-4]  [!] Moderate AN         | |
| | SAS      0 /  6,140            0.00     [●─────────] [0.00–6.01e-4]  ◌ Low AN (<10k) Bias!   | |
| | AFR      0 /  5,880            0.00     [●─────────] [0.00–6.27e-4]  ◌ Low AN (<10k) Bias!   | |
| | EAS      0 /  4,100            0.00     [●───────────][0.00–9.00e-4] ◌ Low AN (<10k) Bias!   | |
| | OCE      0 /    —              Unavail. [//// hatched /////////////] ◌ Not represented       | |
| +----------------------------------------------------------------------------------------------+ |
|  Note: Global pooled AF = 4.41e-4 hides strong founder skew. Always inspect Grpmax FAF 95%.     |
|                                                                                                  |
| USED IN ANALYSES (Reverse Lineage — 3 saved analyses pinned to these snapshots)                  |
| +----------------------------------------------------------------------------------------------+ |
| | [Pre-Reg] an_8812  Onset shift Gen1–Gen3          gnomAD v4.1 (current)  ● Aligned   [Open]  | |
| | [Exp]     an_8803  Consang. loop cluster          ClinVar 2026.04!       [!] Drifted [Diff]  | |
| | [Exp]     an_8790  Carrier rate by ancestry       gnomAD v4.0!           [!] Drifted [Diff]  | |
| +----------------------------------------------------------------------------------------------+ |
|                                                                                                  |
| LITERATURE REFERENCES (via f082_literature_reference_lookup, snapshot: lit_2026-Q3)              |
|  1. Levy-Lahad et al. (1997) Nat Genet  · PMID:9042909 · Founder allele origin [Copy citation]   |
|  2. Rebbeck et al. (2018) Hum Mutat     · PMID:29446198 · Mutation spectrum    [Copy citation]   |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Exact Styling & Visual Rules

| Element | CSS / Tailwind Spec |
| :--- | :--- |
| Snapshot card (active pin) | `bg-surface border border-line border-t-2 border-t-portal-accent rounded-[10px] p-3` |
| Snapshot card (update available) | `border-t-2 border-t-status-warn` + crisp `[Update: v24.1 out]` chip in `#92400E` on `#FFFBEB` |
| Population Bias Warning Banner | `bg-[#FFFBEB] border border-[#FCD34D] border-l-4 border-l-[#D97706] rounded-[8px] px-4 py-3 text-sm text-[#92400E]` |
| Well-powered ancestry row | `●` solid `#0D9488` indicator + `#0F5E57` text |
| Low AN / Under-represented row | `◌` dotted ring + subtle `--epistemic-unknown-hatch` bar cell (NEVER plain empty white bar!) |
| Scientific notation AF cells | `font-mono text-[13px] tabular-nums text-ink-900` inside `<bdi dir="ltr">` |
| ClinVar conflict badge | `◐` amber zigzag ring + `#92400E` text on `#FFFBEB` |
| Review star rating | Crisp monospaced Unicode stars (`★★★`) with `aria-label="3 of 4 review stars"` |

### 3.1 Exact Precision Floor Constants (Population Bias Thresholds)
```ts
export const AN_WELL_POWERED_FLOOR = 10_000;
export const AN_MODERATE_FLOOR = 2_000;
export const EURO_DOMINANCE_WARN_PCT = 65;   // Triggers warning banner if EUR/NFE/ASJ/FIN >= 65%
export const UPPER_CI_RATIO_WARN = 5.0;      // Warns if upper 95% CI exceeds point est by >= 5x
```

---

## 4. TypeScript Data & Prop Contracts

```ts
export type KnowledgeSourceId = "CLINVAR" | "GNOMAD" | "HPO" | "CLINGEN" | "OMIM" | "LITERATURE";
export type CoverageStatus = "WELL_POWERED" | "MODERATE_AN" | "LOW_AN_BIAS" | "UNREPRESENTED";

export interface KnowledgeSnapshotCard {
  source: KnowledgeSourceId;
  displayName: string;
  pinnedSnapshotId: string;           // e.g. "2026.08"
  releasedAtUtc: string;
  licenceCode: string;                // e.g. "CC0-1.0", "ODC-BY", "CC-BY-4.0"
  licenceCommercialOk: boolean;
  usedInAnalysesCount: number;
  biasFlaggedCount: number;
  newerSnapshotAvailable?: {
    snapshotId: string;
    releasedAtUtc: string;
    changelogSummary: string;
  };
}

export interface AncestryFrequencyRow {
  groupCode: "NFE" | "ASJ" | "FIN" | "AFR" | "AMR" | "EAS" | "SAS" | "MID" | "OCE";
  groupLabel: string;
  alleleCount: number | null;         // Public gnomAD summary AC (null if unrepresented)
  alleleNumber: number | null;        // Public gnomAD summary AN
  af: number | null;                  // null if AN === 0 or unavailable
  wilsonCiLower: number | null;
  wilsonCiUpper: number | null;
  grpmaxFaf95?: number | null;
  coverageStatus: CoverageStatus;
  biasNote?: string;
}

export interface PopulationBiasAssessment {
  hasBiasWarning: boolean;
  dominantAncestrySharePct: number;   // e.g. 78.4
  dominantLabel: string;              // e.g. "European (NFE + ASJ + FIN)"
  underRepresentedGroups: string[];   // e.g. ["AFR", "SAS", "EAS", "OCE"]
  recommendedMetric: "GRPMAX_FAF" | "STRATIFIED_AF" | "CURATED_PANEL";
  warningHeadline: string;
  guidanceCopy: string;
}

export interface KnowledgeEntityRow {
  id: string;
  source: KnowledgeSourceId;
  snapshotId: string;
  geneSymbol: string;
  hgvsOrTerm: string;
  classification: "PATHOGENIC" | "LIKELY_PATHOGENIC" | "VUS" | "CONFLICTING" | "BENIGN" | "DEFINITIVE" | "UNCLASSIFIED";
  epistemicState: "VERIFIED_PRESENT" | "CONFLICTING" | "UNKNOWN";
  reviewStars?: 0 | 1 | 2 | 3 | 4;
  maxPopAf?: number | null;
  maxPopCode?: string;
  ciLabel?: string;
  biasAssessment: PopulationBiasAssessment;
  usedInAnalysesCount: number;
}

export interface ReverseLineageLink {
  analysisId: string;
  title: string;
  intentTag: "EXPLORATORY" | "PRE_REGISTERED" | "DEVIATION";
  pinnedSnapshotId: string;
  isDrifted: boolean;                 // pinnedSnapshotId !== current source pin
  href: string;
}

export interface LiteratureRefDTO {
  pmid?: string;
  doi?: string;
  title: string;
  authorsShort: string;
  year: number;
  journal: string;
  snapshotId: string;
}
```

---

## 5. Interaction Flows

### 5.1 Comparing Snapshot Releases (`2026.04` -> `2026.08`)
1. When a source card displays `[Update: v24.1 out]`, clicking it opens a calm **Snapshot Upgrade Drawer**.
2. Shows classification/term delta counts (e.g., `+142 reclassified ClinVar variants`, `18 conflicting -> resolved`), licence changes (if any), and the exact list of **affected saved analyses** (`ReverseLineageLink[]`).
3. Offers two safe options:
   - `[Keep pinned to v24]` (preserves strict reproducibility for active papers).
   - `[Adopt v24.1 for new analyses]` (does **NOT** overwrite existing locked analyses; marks old ones `Drifted`).

### 5.2 Inspecting an Under-Represented Population Zero (`AC = 0, AN = 5,880`)
- Hovering or clicking `0 / 5,880` in the `AFR` row opens a `ProvenancePopover` explaining the **Rule of Three / Wilson Upper Bound**:
  - *"Observing 0 alleles in 5,880 chromosomes does not prove absence. The 95% Wilson upper bound is `6.27e-4` (roughly 1 in 1,600 alleles). Treat zero AC in under-represented groups as `◌ Unknown` precision, never `○ Absent`."*

### 5.3 Literature Lookup Integration (`f082_literature_reference_lookup`)
- Searching a gene or switching to `[Literature (f082)]` calls the existing backend lookup function `f082_literature_reference_lookup`, tagging every citation block with the exact `snapshot_id` (`ctx.knowledge().snapshot_id`) and a `[Copy citation]` button (APA / BibTeX / PMID).

### 5.4 Sending Knowledge Entities to Cohort Builder or Copilot
- Every row exposes a quick action `[Filter cohort by gene ->]` (navigates to `/research/cohorts?gene=BRCA1`) and `[Ask Copilot]` (opens Assistant Dock with `#BRCA1:c.68_69delAG` chip pinned).

### 5.5 Population Bias Banner Dismissal Rule
- The Population Bias Warning Banner is **intentionally non-dismissible** on detail views where `hasBiasWarning === true`. It may collapse to a compact 1-line strip (`[!] Population bias: 78% EUR reference — Expand`) after reading, preserving constant visual accountability without cluttering screenshots.

---

## 6. States: Empty, Loading, Error, Offline, Reduced Motion

| State | Behavior |
| :--- | :--- |
| **Empty (No results for query)** | `"No records found in ClinVar 2026.08 / gnomAD v4.1. Check HGVS notation or switch snapshot."` + `[Try Research Copilot search]` |
| **Empty (Never used in analyses)** | Reverse Lineage panel shows `"Not yet referenced by any saved analysis in this project."` + `[Build Cohort with gene ->]` |
| **Loading** | 4 snapshot skeleton cards + 6×36px table skeleton rows; `ChartFrame` skeleton on detail view. |
| **Error (Snapshot unreachable)** | Banner displays `ErrorCode` (`E_KNOWLEDGE_SNAPSHOT`), `request_id`, active cached snapshot fallback option, and `[Retry]`. |
| **Offline** | Cached pinned snapshots remain browsable (`[Offline snapshot]`); `[Check Updates]` and live `f082` lookups disable cleanly. |
| **Reduced Motion** | Collapse/expand transitions on bias banner and comparison drawer execute in `0ms`. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `/` | Focus knowledge search box |
| `1` – `4` | Switch source tabs (`Gene-Disease`, `Allele Freq`, `Phenotypes`, `Literature`) |
| `B` | Toggle filter `"Pop bias flagged only"` |
| `ArrowUp` / `ArrowDown` | Move across result rows |
| `Enter` | Open variant/gene detail page |
| `C` | Copy pinned snapshot tuple (`ClinVar:2026.08;gnomAD:v4.1`) |

---

## 8. WCAG 2.2 AA Accessibility Rules
- **Non-color bias encoding:** `WELL_POWERED` uses `●`, `MODERATE_AN` uses `[!]`, `LOW_AN_BIAS` and `UNREPRESENTED` use `◌` + diagonal hatch + text label (`"Low AN (<10k) Bias!"`).
- **CI bar chart inside `ChartFrame`:** Full semantic `<table>` toggle mirrors AC, AN, AF, 95% Wilson CI bounds, and coverage status.
- **ClinVar stars:** Always include accessible label (`aria-label="ClinVar review status: 3 of 4 stars"`), never bare Unicode stars read clumsily.
- **Scientific notation:** Wrap `2.41e-4` in `<span aria-label="2.41 times 10 to the minus 4">2.41e-4</span>` inside primary summary callouts so screen readers pronounce exponents clearly.

---

## 9. Backend API & Function Mappings

| Feature | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| Literature reference lookup | `f082_literature_reference_lookup` (`app/functions/search_aggregate.py`) | Existing |
| Knowledge client & snapshot pin | `ctx.knowledge().snapshot_id` (`app/clients/file_knowledge.py`) | Existing |
| List snapshots, licences, update status | `GET /research/knowledge/snapshots` | **NEW** research-service |
| Search genes/variants/HPO/bias flags | `GET /research/knowledge/search?source=&q=&bias_only=` | **NEW** research-service |
| Variant stratified AF + bias metadata | `GET /research/knowledge/variants/:id?gnomad_ver=&clinvar_ver=` | **NEW** research-service |
| Reverse lineage (`Used in analyses`) | `GET /research/knowledge/snapshots/:source/:ver/usage` | **NEW** research-service |
| Snapshot diff preview | `GET /research/knowledge/snapshots/:source/diff?from=&to=` | **NEW** research-service |

---

## 10. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Misleads Researchers | Required Alternative |
| :--- | :--- | :--- |
| Displaying `AF = 0.00` without `AN` and Wilson upper bound | Conflates tiny/absent reference sample with true population absence | Always display `AC / AN`, 95% Wilson CI, and `◌ Low AN` warning |
| Allowing silent `"Always use latest ClinVar"` mode | Makes yesterday's published results irreproducible | Require explicit snapshot pins per project and analysis |
| Hiding licence strings (`CC-BY-NC-4.0`, `ODC-BY`) in footer | Risks publishing restricted assets into commercial/open exports | Show licence chip on every snapshot card and exported `RecipeCard` |
| Reporting only global pooled gnomAD AF | Masks high-frequency founder variants in non-EUR or founder groups | Foreground `Grpmax FAF` and ancestry-stratified rows |
| Using `○ Absent` styling for `OCE: Unrepresented` | Violates GenInherit's signature epistemic rule | Always render `◌ Unknown` with diagonal hatch |
| Permanently dismissing Population Bias Warnings | Encourages downstream over-generalization | Allow compact collapse only, never permanent dismissal |

---

## 11. Secondary Wireframes & Reference Panels

### 11.1 Snapshot Upgrade & Impact Drawer (`ClinVar 2026.04 -> 2026.08`)

```text
+----------------------------------------------------------+
| Snapshot Release Diff: ClinVar 2026.04 -> 2026.08  [ X ] |
| Licence: CC0-1.0 (unchanged)  |  Released: 2026-08-19    |
+----------------------------------------------------------+
| CLASSIFICATION TRANSITIONS (summary deltas)              |
|  Pathogenic <-> Likely Path.    :  1,842 records         |
|  VUS -> Likely Benign / Benign  :  4,109 records         |
|  Conflicting ◐ -> Resolved ●/○  :    318 records         |
|  Newly submitted variants       : 18,450 records         |
|                                                          |
| DOWNSTREAM IMPACT ON YOUR PROJECT (BRCA-Meta)            |
|  2 saved analyses are pinned to ClinVar 2026.04:         |
|  • an_8803  Consang. loop cluster       [Exploratory]    |
|  • an_8790  Carrier rate by ancestry    [Pre-Reg v1.0]   |
|                                                          |
| [!] Updating the project default applies ONLY to new     |
|     analyses. Existing locked records stay immutable.    |
+----------------------------------------------------------+
| [ Keep 2026.04 pinned ]   [ Adopt 2026.08 for new -> ]   |
+----------------------------------------------------------+
```

### 11.2 HPO Phenotype Ontology Tree Tab (`Phenotypes (HPO)`)

```text
+--------------------------------------------------------------------------------------------------+
| HPO SNAPSHOT: v24  ·  Licence: [HPO Licence]  ·  Search: [HP:0003002 Breast neoplasm]            |
+--------------------------------------------------------------------------------------------------+
| [v] HP:0002664  Neoplasm                                          18 cohorts · 1,210 pooled rec  |
|  └── [v] HP:0003002  Breast carcinoma                              6 cohorts ·   412 pooled rec  |
|       ├── [ ] HP:0100787  Ductal carcinoma in situ                 2 cohorts ·    38 pooled rec  |
|       └── [ ] HP:0003003  Male breast carcinoma                    1 cohort  ·  [/// <5 masked]  |
|                                                                                                  |
| Selected: HP:0003002  |  Descendant matching: [x] Include sub-terms                              |
| [ Send to Cohort Builder -> ]   [ View associated ClinGen genes -> ]   [ Copy term ID ]          |
+--------------------------------------------------------------------------------------------------+
```

### 11.3 Rule-of-Three / Wilson Upper-Bound Reference Popover

```text
+----------------------------------------------------------+
| Why AC = 0 in AFR is NOT "Absent"                  [ X ] |
+----------------------------------------------------------+
| Observed alleles : 0 / 5,880 chromosomes (gnomAD v4.1)   |
| 95% Wilson CI    : [0.00, 6.27e-4]                       |
| Plain meaning    : A true allele frequency up to ~1 in   |
|                    1,600 remains compatible with zero    |
|                    observations in this sample.          |
| Epistemic label  : ◌ Unknown precision (LOW AN < 10k)    |
+----------------------------------------------------------+
| Tip: Never use global pooled AF as a proxy for under-    |
| represented groups. Report Grpmax FAF 95% instead.       |
+----------------------------------------------------------+
```

### 11.4 Responsive Breakpoints (`/research/knowledge`)

| Viewport | Snapshot Strip | Reference Table | Variant Detail Layout |
| :--- | :--- | :--- | :--- |
| `>= 1280px` | 4 cards side-by-side | Full 6 columns | Full-width stratified CI chart + split lineage/lit |
| `768px – 1279px` | 2 × 2 grid | 4 primary cols + expandable subrow | Stacked sections, CI bars scrollable if narrow |
| `< 768px` | Horizontal snap strip | Card-list layout per variant | Collapsed bias warning strip expands on tap |

### 11.5 ClinVar Review Star Mapping

| Stars | ClinVar Review Status | Visual Badge | Epistemic Hint |
| :---: | :--- | :--- | :--- |
| `★★★★` | Practice guideline | `●●●●` (`#0D9488`) | Highest clinical consensus |
| `★★★` | Expert panel reviewed | `●●●○` (`#1252B8`) | Strong curated evidence |
| `★★` | Multiple submitters, no conflict | `●●○○` (`#2F7BEA`) | Moderate consensus |
| `★` | Single submitter / criteria | `●○○○` (`#64748B`) | Single-lab assertion |
| `0` | Conflicting or no criteria | `◐` (`#D97706`) | Amber zigzag conflict warning |

### 11.6 Sample Bias Assessment & Stratified Response JSON

```json
{
  "variantId": "BRCA1:c.68_69delAG",
  "snapshots": { "clinvar": "2026.08", "gnomad": "v4.1" },
  "biasAssessment": {
    "hasBiasWarning": true,
    "dominantAncestrySharePct": 78.4,
    "dominantLabel": "European (NFE + ASJ + FIN)",
    "underRepresentedGroups": ["AFR", "SAS", "EAS", "OCE"],
    "recommendedMetric": "GRPMAX_FAF",
    "warningHeadline": "Under-represented reference cohorts detected",
    "guidanceCopy": "Absence or zero AC in AFR, SAS, EAS, or OCE must not be interpreted as global rarity."
  },
  "rows": [
    { "groupCode": "ASJ", "alleleCount": 42, "alleleNumber": 29412, "af": 0.00143, "coverageStatus": "WELL_POWERED" },
    { "groupCode": "AFR", "alleleCount": 0, "alleleNumber": 5880, "af": 0.0, "wilsonCiUpper": 0.000627, "coverageStatus": "LOW_AN_BIAS" },
    { "groupCode": "OCE", "alleleCount": null, "alleleNumber": null, "af": null, "coverageStatus": "UNREPRESENTED" }
  ]
}
```

### 11.7 API Error Handling Matrix

| Error Code | HTTP | User-Facing Copy | Recovery Action |
| :--- | :---: | :--- | :--- |
| `E_KNOWLEDGE_SNAPSHOT` | 404 | `"Requested snapshot version is not indexed."` | Show available pinned snapshots |
| `E_HGVS_PARSE` | 422 | `"Could not parse HGVS expression. Check transcript prefix."` | Offer normalized autocomplete suggestions |
| `E_LIT_TIMEOUT` | 504 | `"Literature lookup (f082) timed out."` | `[Retry lookup]` leaving variant data intact |
| `E_LICENCE_RESTRICTED` | 403 | `"This source requires institutional agreement."` | Link to `/research/access` |

### 11.8 i18n Keys & Performance Budgets
- **i18n keys:** `research.knowledge.biasBanner.title`, `research.knowledge.biasBanner.guidance`, `research.knowledge.coverage.wellPowered`, `research.knowledge.coverage.lowAn`, `research.knowledge.coverage.unrepresented`, `research.knowledge.lineage.drifted`.
- **Performance:** Search debounce `250ms`, paginated 25 rows/page, virtualized HPO tree (`> 17,000` terms), payload `< 40 KB` gzipped per page.
- **Note on public gnomAD summary counts:** Public population-reference summaries (`AC/AN` in gnomAD) are external published statistics; internal project cohort counts stratified by ancestry STILL enforce GenInherit's strict `k >= 5` suppression everywhere.

### 11.9 Reference React Component Structure (`PopulationBiasBanner.tsx` & `StratifiedAfTable.tsx`)

```tsx
export function PopulationBiasBanner({ assessment }: { assessment: PopulationBiasAssessment }) {
  const [collapsed, setCollapsed] = useState(false);
  if (!assessment.hasBiasWarning) return null;

  if (collapsed) {
    return (
      <button
        type="button"
        onClick={() => setCollapsed(false)}
        aria-expanded={false}
        className="w-full px-3 py-2 rounded-[8px] bg-[#FFFBEB] border border-[#FCD34D] text-[12px] text-[#92400E] flex items-center justify-between"
      >
        <span>Population bias active: {assessment.dominantAncestrySharePct.toFixed(1)}% {assessment.dominantLabel}</span>
        <span className="underline font-medium">Expand warning</span>
      </button>
    );
  }

  return (
    <section
      role="region"
      aria-label="Population bias warning"
      className="rounded-[8px] bg-[#FFFBEB] border border-[#FCD34D] border-l-4 border-l-[#D97706] px-4 py-3 text-sm text-[#92400E]"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex flex-col gap-1">
          <h2 className="font-semibold text-[14px]">{assessment.warningHeadline}</h2>
          <p className="text-[13px] leading-snug">{assessment.guidanceCopy}</p>
          <p className="text-[12px] font-mono">
            Under-represented: {assessment.underRepresentedGroups.join(", ")} · Recommended: {assessment.recommendedMetric}
          </p>
        </div>
        <button type="button" onClick={() => setCollapsed(true)} className="text-[12px] underline shrink-0">
          Collapse
        </button>
      </div>
    </section>
  );
}
```

### 11.10 Storybook & Automated E2E Test Matrix

| Scenario | Assertion |
| :--- | :--- |
| `BiasBannerTriggered` | Activates when dominant EUR share `>= 65%`; cannot be permanently dismissed |
| `ZeroAcLowAnPopover` | Clicking `AFR: 0 / 5,880` explains Rule-of-Three / Wilson upper bound `6.27e-4` |
| `UnrepresentedHatched` | `OCE` renders diagonal hatch `◌ Unknown` — never hollow `○ Absent` |
| `DriftedSnapshotLineage` | Reverse lineage lists analyses pinned to `ClinVar 2026.04` with amber `Drifted` badge |
| `LiteratureF082Lookup` | Renders citations tagged with exact `snapshot_id` and working `[Copy citation]` |

---

## 12. QA Acceptance Checklist
- [ ] Every source snapshot card shows pinned version, licence chip, `Used in N analyses` count, and update alert if newer release exists.
- [ ] Population Bias Warning banner automatically activates when EUR share `>= 65%` or any core ancestry has `AN < 2,000` / unrepresented.
- [ ] `OCE Unrepresented` row renders hatched `◌` pattern — unmistakably distinct from `WELL_POWERED`.
- [ ] Wilson 95% CI upper bound renders beside zero-AC rows so researchers see true detection limits.
- [ ] Literature tab pulls via `f082_literature_reference_lookup` with `snapshot_id` preserved on citation export.
- [ ] Reverse lineage accurately tags analyses pinned to older snapshots as `Drifted`.
- [ ] Scientific notation values carry crisp screen-reader `aria-label` descriptions.
- [ ] Snapshot comparison drawer never mutates locked historical analyses.
- [ ] HPO descendant toggle accurately flags `<5` pooled counts without exposing sub-cohort identities.
- [ ] Bias banner can collapse to a 1-line warning strip but cannot be permanently dismissed.
