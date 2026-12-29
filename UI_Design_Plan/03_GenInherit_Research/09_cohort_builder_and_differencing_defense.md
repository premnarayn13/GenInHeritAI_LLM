# 09 — Cohort Builder and Differencing Defense

```text
====================================================================================================
 DOCUMENT  : 09_cohort_builder_and_differencing_defense.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTES    : /research/cohorts  |  /research/cohorts/:cohortId
 DENSITY   : Compact default (14px base, crisp predicate chips, live suppressed counts rail)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Purpose & Privacy-by-Design Architecture

The **Cohort Builder** is the core analytical gatekeeper of GenInherit Research. Researchers compose multi-attribute inclusion/exclusion rules (gene, variant class, MOI archetype, HPO phenotype, generation, ancestry proxy, assay type, and epistemic state) and receive **live, server-computed, `k>=5` suppressed counts**—never individual IDs, never raw row lists.

Crucially, this screen makes **differencing-attack defense** transparent and educational rather than mysterious:
- Narrowing any cell to `1..4` triggers immediate primary suppression (`<5`) AND complementary suppression (`<5*`) via `pool_and_suppress(min_cell=5)`.
- Submitting two slightly different queries whose difference (`|A \ B|`) falls between `1` and `4` records is **actively blocked server-side**, shifting the top bar Privacy Meter to `BLOCKED` and explaining calmly how to widen criteria.

---

## 2. Full Page Wireframe (`/research/cohorts`)

```text
+--------------------------------------------------------------------------------------------------+
| COHORT BUILDER  ·  coh_brca_early_onset (Draft v0.3)          [Recipe]  [Save Version]  [Explore]|
| Pinned to: syn_cohort_v4.2 (SYNTHETIC · CC-BY-4.0)  |  Privacy: [!] CAUTION (2 masked, k<5)     |
+--------------------------------------------------------------------------------------------------+
| LEFT: CRITERIA BUILDER (7 cols)                    | RIGHT: LIVE SUPPRESSED PREVIEW (5 cols)     |
| +------------------------------------------------+ | +-----------------------------------------+ |
| | SAVED COHORTS: [coh_brca_all (412)] [+ New]    | | | [(((Shield)))] LIVE COHORT ESTIMATE     | |
| | ---------------------------------------------- | | |                                         | |
| | INCLUSION LOGIC (ALL groups must match — AND)  | | |  TOTAL MATCHING RECORDS                 | |
| |                                                | | |      142   (18.4% of syn_cohort_v4.2)   | |
| | [Group 1 · Gene & Variant]          [+ Rule]   | | |      24 families contributing           | |
| |  Gene       [is any of v] [BRCA1 x] [BRCA2 x]  | | |      (no individual IDs ever visible)   | |
| |  Var. Class [is any of v] [LoF / Trunc. x]     | | |                                         | |
| |                                                | | |  EPISTEMIC BREAKDOWN (min_cell k=5)     | |
| | [Group 2 · Epistemic State]         [+ Rule]   | | |  ● Present  : 118  [███████████████]    | |
| |  State      [is any of v] [● Verified present] | | |  ○ Absent   :   0  [               ]    | |
| |  [ ] Include ◌ Unknown (hatched — off by def.) | | |  ◌ Unknown  :  19  [/// ███         ]    | |
| |  [ ] Include ◐ Conflicting                     | | |  ◐ Conflict :   5  [█              ]    | |
| |                                                | | |                                         | |
| | [Group 3 · Phenotype / MOI / Assay] [+ Rule]   | | |  STRATIFIED PREVIEW (k<5 + Comp. Guard) | |
| |  HPO Term   [includes v]  [HP:0003002 Breast]  | | |  Gen1 :  46  [███████████]              | |
| |  MOI Arch.  [is any of v] [AD v]               | | |  Gen2 :  58  [██████████████]           | |
| |  Assay Type [is any of v] [Panel] [WES]        | | |  Gen3 :  31  [███████]                  | |
| |  Generation [between v]   [1] to [4]           | | |  Gen4 :  [/// <5]     (Primary suppr.)  | |
| |  Ancestry   [any v]       [All groups]         | | |  Gen5 :  [:::<5*]     (Comp. mask!)     | |
| |                                                | | |                                         | |
| | EXCLUSION LOGIC (EXCLUDE matching — NOT)       | | |  POWER & SAMPLE NOTE                    | |
| |  Assay      [excludes v]  [Unverified ghost ⬚] | | |  [●] Adequate for onset median & IQR.   | |
| |                                                | | |  [!] Low power for 5-way ancestry split.| |
| | [+ Add Inclusion Group]  [+ Add Exclusion]     | | |                                         | |
| |                                                | | |  QUERY BUDGET: [■■■■■■□□□□] 12/20 hr    | |
| | ---------------------------------------------- | | |  [ Promote to Saved Cohort ]            | |
| | LIVE RECIPE PREVIEW (read-only DSL)            | | |  [ Open in Explore Studio -> ]          | |
| | WHERE gene IN (BRCA1,BRCA2) AND state=PRESENT  | | +-----------------------------------------+ |
| |   AND hpo CONTAINS HP:0003002 AND gen IN 1..4  | |                                             |
| |   AS OF syn_cohort_v4.2 · min_cell_k = 5       | | +-----------------------------------------+ |
| +------------------------------------------------+ | | [v] DIFFERENCING DEFENSE LOG (Session)  | |
|                                                    | | 18:10  #12  n=142  ● PASS (Δ=38 vs #11) | |
|                                                    | | 18:08  #11  n=180  ● PASS (baseline)    | |
|                                                    | | 18:05  #10  —      ✕ BLOCKED (Δ=2 risk) | |
|                                                    | +-----------------------------------------+ |
+--------------------------------------------------------------------------------------------------+
```

### 2.1 Differencing Attack Blocked State (Modal / Inline Guardrail)

When a researcher narrows a predicate slightly (e.g., adding `age_band = 55–59` to a previous query of `n=142` that yields `n=140`, leaving `Δ = 2 < 5` records isolated), the server refuses the count and renders this **calm, non-accusatory** blocked panel:

```text
+--------------------------------------------------------------------------------------------------+
| [Ban #DC2626]  QUERY BLOCKED — DIFFERENCING RISK DETECTED (k < 5)                                |
|                                                                                                  |
| Your edit changed the cohort size by between 1 and 4 records compared with query #12             |
| (n=142, run at 18:10 UTC). Publishing both counts would let someone subtract them to isolate     |
| fewer than 5 individuals.                                                                        |
|                                                                                                  |
| What changed   : Added filter  "Age at onset: 55–59"                                             |
| Policy rule    : differencing_delta_min = 5  (server-enforced; cannot be overridden)             |
| Privacy Meter  : Updated to BLOCKED · Query logged to Access & Privacy budget                    |
|                                                                                                  |
| SAFE NEXT STEPS:                                                                                 |
|  [ Undo last filter (age_band) ]   [ Widen bin to 10-year bands (50–59) ]   [ Reset to saved ]   |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Supported Filter Dimensions & Epistemic Hygiene

| Predicate Field | Control Type | Default Behavior | Epistemic / Privacy Guard |
| :--- | :--- | :--- | :--- |
| **Gene** | Multi-select token input (`#` autocomplete) | Any | Only genes with `>=5` pooled records selectable without warning |
| **Variant class** | Multi-select chips (`LoF`, `Missense`, `Splice`, `CNV`, `Synon.`) | Any | Flags assay exclusions (`"CNVs excluded on SNP-panel subset"`) |
| **MOI archetype** | Chips (`AD`, `AR`, `XLD`, `XLR`, `MT`, `De novo`, `Unresolved`) | Any | Clearly labels inferred vs verified assignments |
| **HPO phenotype** | Hierarchical ontology picker (`HP:0003002`, descendant toggle) | Any | Shows ontology snapshot pin (`HPO v24`) |
| **Generation** | Range slider / dual numeric input (`1` to `5`) | `1..5` | Stratified preview automatically masks `k<5` + complementary |
| **Ancestry proxy** | Multi-select (`AFR`, `AMR`, `EAS`, `EUR`, `SAS`, `OCE`) | All | Displays inline Population Bias warning if selected group sparse |
| **Assay type** | Chips (`WES`, `WGS`, `Gene panel`, `Targeted Sanger`) | All | Warns when mixing panel & WGS affects `○ Absent` certainty |
| **Epistemic state** | Checkboxes (`● Present`, `○ Absent`, `◌ Unknown`, `◐ Conflict`) | `● Present` | **`◌ Unknown` is visibly separated from `○ Absent` with hatch!** |

> **Rule on `Include Unknown`:** Checking `◌ Unknown` displays a calm note: *"Including untested/unknown records changes your denominator. Keep stratified charts split by epistemic state."*

---

## 4. Exact Styling & Visual Specs

| Element | CSS / Tailwind Spec |
| :--- | :--- |
| Split layout | `grid grid-cols-1 lg:grid-cols-12 gap-4 items-start` (`lg:col-span-7` + `lg:col-span-5 sticky top-[104px]`) |
| Filter group card | `bg-surface border border-line rounded-[10px] p-3.5 flex flex-col gap-2.5` |
| Exclusion group card | `bg-[#FEF2F2]/40 border border-dashed border-[#FCA5A5] rounded-[10px] p-3.5` |
| Active predicate chip | `inline-flex items-center gap-1 h-7 px-2.5 rounded-[6px] bg-portal-soft text-portal-accent text-[12px] font-medium border border-[#A5B4FC]` |
| Live DSL recipe box | `bg-brand-50 border border-line rounded-[8px] p-2.5 font-mono text-[12px] text-ink-600` |
| Differencing blocked card | `bg-[#FEF2F2] border border-[#FECACA] border-l-4 border-l-[#DC2626] rounded-[10px] p-4 text-[#991B1B]` |
| Live preview updating pulse | Right card applies subtle `0.85` opacity + `Checking k-anonymity` shield pulse (no layout jump!) |

---

## 5. TypeScript Data & Prop Contracts

```ts
export type CohortFilterField =
  | "gene"
  | "variant_class"
  | "moi_archetype"
  | "hpo_term"
  | "generation"
  | "ancestry_proxy"
  | "assay_type"
  | "epistemic_state"
  | "age_band";

export interface CohortPredicate {
  id: string;
  field: CohortFilterField;
  operator: "IN" | "NOT_IN" | "BETWEEN" | "CONTAINS_DESCENDANTS";
  values: Array<string | number>;
}

export interface CohortRuleGroup {
  id: string;
  label: string;
  logic: "INCLUDE" | "EXCLUDE";
  predicates: CohortPredicate[];
}

export interface CohortDefinition {
  cohortId: string;
  name: string;
  version: string;
  datasetId: string;
  datasetVersion: string;
  status: "DRAFT" | "SAVED" | "SHARED_PROJECT";
  groups: CohortRuleGroup[];
  dslPreview: string;
  recipeHash?: string;
  updatedAtUtc: string;
}

export interface DifferencingCheckOutcome {
  allowed: boolean;
  code?: "E_DIFF_RISK" | "E_BUDGET_EXCEEDED" | "E_COHORT_TOO_SMALL";
  comparedQuerySeq?: number;
  policyMinDelta: number;          // Always >= 5
  blockedMessage?: string;
  suggestedAction?: {
    label: string;                 // e.g. "Widen bin to 10-year bands (50–59)"
    patchPredicateId: string;
    replacementValues: Array<string | number>;
  };
}

export interface CohortLivePreviewResponse {
  querySeq: number;
  datasetVersion: string;
  totalDisplay: string;            // "142" or "<5"
  totalSuppressed: boolean;
  fractionPct: number | null;
  familiesDisplay: string;         // "24" or "<5"
  epistemicCounts: Array<{
    state: "VERIFIED_PRESENT" | "VERIFIED_ABSENT" | "UNKNOWN" | "CONFLICTING";
    display: string;
    suppressed: boolean;
    complementary: boolean;
  }>;
  generationPreview: Array<{
    label: string;
    count: number | null;
    display: string;
    suppressed: boolean;
    complementary: boolean;
  }>;
  powerNote: {
    level: "ADEQUATE" | "LOW" | "NOT_ESTIMABLE";
    message: string;
  };
  privacyLevel: "SAFE" | "CAUTION" | "BLOCKED";
  primarySuppressedCount: number;
  complementarySuppressedCount: number;
  differencing: DifferencingCheckOutcome;
  queryBudgetUsed: number;
  queryBudgetLimit: number;
}
```

---

## 6. Interaction Flows & Debouncing

### 6.1 Debounced Live Preview (`400ms`) + Budget Protection
Because every live count evaluation hits `f079_cohort_filter` + differencing check and can increment the **narrow-query privacy budget**, UI updates follow strict discipline:
1. Typing inside a token picker or dragging the generation slider **does NOT spam the server on every keystroke**.
2. Wait `400ms` after the last discrete rule change (or fire immediately on explicit `[Run preview]` click if researcher toggles `"Manual preview mode"` to conserve query budget).
3. **Never** fire duplicate identical predicates (SHA-canonicalized client cache returns cached result with zero budget cost).
4. During flight, trigger the `k`-anonymity check pulse inside the sticky right preview card (`Checking k-anonymity…`).

### 6.2 Auto-Suggested Bin Widening on Differencing Block
- If a block occurs on `age_band` or `generation`, the server may attach `suggestedAction` (e.g., widen 5-year band `55–59` to 10-year band `50–59`).
- Clicking `[Widen bin to 10-year bands]` patches the predicate, logs the undo step, and re-evaluates cleanly.

### 6.3 Saving, Versioning & Sharing a Cohort
1. Click `[Save Version]` -> Modal captures cohort name, description, optional project-share toggle (`Visible to members of BRCA-Meta`).
2. Disabled if `differencing.allowed === false` or `totalDisplay === "<5"` (cannot save an empty or re-identifying cohort recipe).
3. Saved cohort gets an immutable `recipeHash` (`v1.0`) and becomes selectable in Explore Studio, Pattern Observatory, Analyses, and Code Studio.

### 6.4 Manual Undo/Redo Stack
- Keep an in-memory 25-step undo stack for predicate edits (`Ctrl+Z` / `Ctrl+Shift+Z`).
- Note in UI: *"Undoing a blocked edit restores your previous safe filter set, but the blocked attempt remains in the Access & Privacy audit log."*

---

## 7. States: Empty, Loading, Error, Offline, Reduced Motion

| State | Behavior |
| :--- | :--- |
| **Empty (New Blank Cohort)** | Criteria shows 1 empty Inclusion Group (`[+ Add predicate]`). Preview card shows full dataset baseline (`4,200 pooled rec · syn_cohort_v4.2`) so researcher sees denominator immediately. |
| **Zero Matches (`n = 0`)** | Displays `"0 matching records — widen or remove a filter."` Note: exact `0` is distinguishable from `<5` (`1..4` masked) ONLY when not creating a differencing leak against a prior `1..4` cohort. |
| **Budget Exhausted (`E_BUDGET_EXCEEDED`)** | Preview button locks calmly with reset timestamp (`"Hourly narrow-query budget reached (20/20). Resets at 19:00 UTC. Saved cohorts remain explorable."`). |
| **Loading (Initial)** | Left 3 skeleton groups + Right sticky preview skeleton matching exact card geometry. |
| **Error** | Inline red card with `request_id`, `[Retry preview]`; preserves all user-authored filter chips untouched. |
| **Offline** | Rule editing stays functional locally as draft JSON; live count preview pauses with `[Offline — draft autosaved]`. |
| **Reduced Motion** | `k`-anonymity check pulse renders static ring; bar width changes snap cleanly (`0ms`). |

---

## 8. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+Enter` | Manually execute live preview (when Manual preview mode is active) |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Undo / redo cohort predicate edits |
| `Ctrl+S` | Open Save Cohort Version modal |
| `Alt+E` | Toggle `Open in Explore Studio` (when cohort allowed) |
| `Backspace` (empty token input) | Remove last chip in focused filter field |

---

## 9. WCAG 2.2 AA Accessibility Rules
- Right live preview card marks `aria-live="polite"` on the **total outcome line only** (`"142 matching records, 24 families, privacy caution with 2 masked bins"`).
- Differencing blocked panel shifts to `role="alert"` (`assertive`) and moves focus smoothly to `[Undo last filter]` so keyboard/SR users immediately know how to recover.
- Filter group headers use semantic `<fieldset>` + `<legend>` (`"Inclusion Group 1: Gene & Variant"`).
- `Exclusion` group combines dashed red border, muted tint, **and explicit `"EXCLUDE (NOT)"` text label**.
- Stratified preview bars pair with `SuppressionBadge` text (`<5` / `<5*`) so values are never conveyed by hatch alone.

---

## 10. Backend API & Function Mappings

| Feature | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| Cohort filter & `k>=5` handle | `f079_cohort_filter` (`app/functions/search_aggregate.py`) | Existing |
| Pooled cohort summary stats | `f080_cohort_statistics` (`app/functions/search_aggregate.py`) | Existing |
| Primary + complementary masking | `pool_and_suppress(min_cell=5)` (`app/viz/pooling.py`) | Existing |
| Live preview + differencing engine | `POST /research/cohorts/preview` | **NEW** research-service |
| Saved versioned cohorts CRUD | `GET / POST /research/cohorts`, `GET /research/cohorts/:id` | **NEW** research-service |
| Session differencing audit log | `GET /research/privacy/differencing-log` | **NEW** research-service |
| Promote to Explore Studio | Route `/research/explore?cohort=:id&dv=:ver` | **NEW** route integration |

---

## 11. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Breaks Privacy or Trust | Required Alternative |
| :--- | :--- | :--- |
| Showing a `"Preview 5 matching individuals"` table | Directly destroys `"no individual is ever visible"` | Display pooled totals, family count, and suppressed strata only |
| Letting researchers reset the differencing log by refreshing | Defeats differencing protection with a trivial `F5` | Track query delta history server-side per user + cohort scope |
| Punishing a blocked query with an accusatory error (`"Attack detected!"`) | Alienates legitimate researchers exploring narrow phenotypes | Use calm, objective language explaining *why* `Δ < 5` was blocked + offer `[Widen bin]` |
| Showing raw counts on slider drag (`onChange`) | Rapid dragging inadvertently leaks boundary transitions & burns budget | Debounce `400ms` + offer Manual preview mode |
| Grouping `◌ Unknown` inside `○ Absent` by default | Corrupts cohort denominators and carrier frequency estimates | Separate checkboxes with diagonal hatch on `◌ Unknown` |
| Allowing cohort export with `total < 5` | Leaks small-group presence into external tools | Disable Save/Explore/Export when `allowed === false` or `total < 5` |

---

## 12. Secondary Wireframes, Differencing Math & Edge Specs

### 12.1 Save Version & Project Share Modal

```text
+------------------------------------------------------------------+
| Save Cohort Version                                        [ X ] |
| Saves an immutable recipe pinned to syn_cohort_v4.2 (k>=5 OK).   |
+------------------------------------------------------------------+
| Cohort Name                                                      |
| [ BRCA1/2 Early-Onset Present (Gen 1–4)                        ] |
|                                                                  |
| Version Tag                                                      |
| [ v1.0 ]  (auto-increments from last saved tag)                  |
|                                                                  |
| Rationale / Inclusion Note (saved inside RecipeCard)             |
| [ Restricted to directly assayed present carriers; excludes      |
|   unverified ghost mentions for baseline onset study.          ] |
|                                                                  |
| Visibility                                                       |
| (•) Private to me                                                |
| ( ) Share with project: BRCA-Meta Observatory (4 members)        |
|                                                                  |
| Recipe Hash Preview: sha256:6b210fa9…                            |
| Safety Verification: [●] 142 rec · 2 masked (k<5) · Diff. PASS   |
+------------------------------------------------------------------+
| [ Cancel ]                         [ Save Immutable Version -> ] |
+------------------------------------------------------------------+
```

### 12.2 Saved Cohorts Switcher Drawer

```text
+------------------------------------------------------+
| Saved Cohorts (syn_cohort_v4.2)                [ X ] |
+------------------------------------------------------+
| [Search saved cohorts...]                            |
|                                                      |
| ● coh_brca_all            v1.2    412 rec   Shared   |
|   BRCA1/2 · All states · Hash: 12aa904f  [Load]      |
|                                                      |
| ● coh_lmna_cardio         v1.0     88 rec   Private  |
|   LMNA · Present · WES   · Hash: 80c41e11  [Load]    |
|                                                      |
| [!] coh_brca_old          v0.9    398 rec   v4.1!    |
|   Pinned to older v4.1 snapshot            [Diff]    |
+------------------------------------------------------+
| Note: Deleting a cohort archives it; linked analyses |
| retain their frozen recipe hash for reproducibility. |
+------------------------------------------------------+
```

### 12.3 Differencing Defense Threat Model & User Mental Model
To keep researchers informed without exposing exploit thresholds beyond the public policy (`k = 5`), the UI documents the 3 server-side checks transparently:

| Defense Check | What It Prevents | UI Signal |
| :--- | :--- | :--- |
| **1. Primary Small-Cell (`k < 5`)** | Direct reading of cells containing `1..4` records | `SuppressionBadge` (`<5`, `///` hatch) |
| **2. Complementary Masking** | Recovering a single hidden cell by subtracting visible cells from published total | `SuppressionBadge` (`<5*`, `:::` indigo hatch) |
| **3. Differencing Delta (`|A Δ B| < 5`)** | Issuing two nearly identical queries (`n=142` then `n=140`) to isolate `2` records | `BLOCKED` panel + Privacy Meter red + audit log |
| **4. Narrow Query Budget (`20/hr`)** | Brute-force slicing across dozens of attribute combinations | KPI & meter countdown (`12 / 20 hr`) |

### 12.4 Cohort Builder Finite State Machine

```text
  DRAFT_IDLE ──(edit predicate)──> DEBOUNCE_400MS ──(fire API)──> CHECKING_K_ANON
      ^                                                               |   |   |
      |                              allowed & k>=5 all               |   |   | allowed & >=1 masked
      +────────────────── PREVIEW_SAFE <──────────────────────────────+   |   +──> PREVIEW_CAUTION
      |                                                                   |
      |                              E_DIFF_RISK / E_COHORT_TOO_SMALL     |
      +──(undo / widen bin)── BLOCKED_DIFFERENCING <──────────────────────+
      |
      └──(click Save Version when SAFE or CAUTION)──> SAVED_IMMUTABLE
```

### 12.5 Sample `POST /research/cohorts/preview` Request / Response

```json
{
  "dataset_id": "syn_cohort_v4.2",
  "dataset_version": "v4.2",
  "manual_save_check": false,
  "groups": [
    {
      "logic": "INCLUDE",
      "predicates": [
        { "field": "gene", "operator": "IN", "values": ["BRCA1", "BRCA2"] },
        { "field": "epistemic_state", "operator": "IN", "values": ["VERIFIED_PRESENT"] },
        { "field": "generation", "operator": "BETWEEN", "values": [1, 4] }
      ]
    }
  ]
}
```

```json
{
  "querySeq": 12,
  "totalDisplay": "142",
  "familiesDisplay": "24",
  "privacyLevel": "CAUTION",
  "primarySuppressedCount": 1,
  "complementarySuppressedCount": 1,
  "differencing": { "allowed": true, "policyMinDelta": 5 },
  "powerNote": { "level": "ADEQUATE", "message": "Adequate for onset median & IQR." },
  "queryBudgetUsed": 12,
  "queryBudgetLimit": 20
}
```

### 12.6 API Error Handling Matrix (`/research/cohorts`)

| Error Code | HTTP | User-Facing Copy | Recovery Action |
| :--- | :---: | :--- | :--- |
| `E_DIFF_RISK` | 403 | `"Edit changes cohort by 1–4 records vs prior query."` | `[Undo last filter]` or `[Widen bin]` |
| `E_BUDGET_EXCEEDED` | 429 | `"Hourly narrow-query budget reached (20/20)."` | Show reset UTC time; saved cohorts still work |
| `E_COHORT_TOO_SMALL` | 422 | `"Cohort below k=5 cannot be saved or exported."` | Prompt to remove narrowest predicate |
| `E_INVALID_ONTOLOGY` | 422 | `"Selected HPO term is deprecated in snapshot v24."` | Offer current replacement term link |

### 12.7 Responsive Breakpoints & i18n Keys
- **Responsive:** `>= 1024px` uses 7/5 split with sticky preview rail; `< 1024px` stacks criteria above a sticky compact footer summary bar (`"142 rec · CAUTION (2 masked) · [View preview]"`).
- **i18n keys:** `research.cohort.include`, `research.cohort.exclude`, `research.cohort.unknownNotice`, `research.cohort.diffBlocked.title`, `research.cohort.diffBlocked.undo`, `research.cohort.budget.remaining`.
- **Performance:** Canonicalized client-side preview cache (keyed by sorted predicate JSON + `datasetVersion`) avoids burning privacy budget when toggling a rule off and back on within the same session.

### 12.8 Reference React Hook & Debounce Logic (`useCohortPreview.ts`)

```ts
export function useCohortPreview(
  datasetId: string,
  datasetVersion: string,
  groups: CohortRuleGroup[],
  manualMode: boolean,
) {
  const canonicalKey = useMemo(
    () => JSON.stringify({ datasetId, datasetVersion, groups: sortPredicates(groups) }),
    [datasetId, datasetVersion, groups],
  );
  const cacheRef = useRef<Map<string, CohortLivePreviewResponse>>(new Map());
  const [result, setResult] = useState<CohortLivePreviewResponse | null>(null);
  const [checking, setChecking] = useState(false);

  const runPreview = useCallback(async () => {
    const cached = cacheRef.current.get(canonicalKey);
    if (cached) {
      setResult(cached);
      return cached;
    }
    setChecking(true);
    try {
      const res = await fetch("/research/cohorts/preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: canonicalKey,
      });
      const payload: CohortLivePreviewResponse = await res.json();
      if (payload.differencing.allowed) cacheRef.current.set(canonicalKey, payload);
      setResult(payload);
      return payload;
    } finally {
      setChecking(false);
    }
  }, [canonicalKey]);

  useEffect(() => {
    if (manualMode) return;
    const id = window.setTimeout(() => void runPreview(), 400);
    return () => window.clearTimeout(id);
  }, [canonicalKey, manualMode, runPreview]);

  return { result, checking, runPreview };
}
```

### 12.9 Storybook & Automated E2E Test Matrix

| Scenario | Assertion |
| :--- | :--- |
| `BaselineOpen` | Full dataset denominator renders (`4,200 rec`); `Privacy: SAFE` |
| `SmallCellComplementary` | `Gen4` shows `<5` primary (`///`), `Gen5` shows `<5*` comp. (`:::`); meter is `CAUTION` |
| `DifferencingBlockedDelta2` | Panel `role="alert"` mounts, focus jumps to `[Undo last filter]`, Save & Explore disabled |
| `WidenBinRecovery` | Clicking `[Widen bin to 10-year bands]` patches predicate and restores `CAUTION` or `SAFE` |
| `BudgetExhausted429` | Disables preview with exact UTC reset timestamp; saved cohorts stay accessible |
| `CanonicalCacheHit` | Toggling a rule off/on fires zero duplicate network calls |

---

## 13. QA Acceptance Checklist
- [ ] Primary `<5` AND complementary `<5*` masking trigger identically to `pool_and_suppress` in Python.
- [ ] Adding a filter that changes cohort size by `1..4` triggers `BLOCKED` panel, logs audit event, and disables Save/Explore.
- [ ] Clicking `[Undo last filter]` recovers safely while preserving audit trail honesty.
- [ ] Debounce (`400ms`) and Manual preview mode prevent unnecessary narrow-query budget burn.
- [ ] `◌ Unknown` checkbox is visually hatched and excluded from `○ Absent` by default.
- [ ] Zero individual IDs, family names, or sample IDs ever appear in network responses or DOM.
- [ ] Keyboard undo/redo (`Ctrl+Z` / `Ctrl+Shift+Z`) and `role="alert"` focus move pass manual verification.
- [ ] Toggling a predicate off then back on hits canonical cache without burning an extra budget slot.
- [ ] Saving a cohort records exact `dslPreview`, `datasetVersion`, `snapshots`, and immutable `recipeHash`.
- [ ] Mobile/tablet `< 1024px` sticky summary bar always displays total count (or `<5`) and live privacy level.
