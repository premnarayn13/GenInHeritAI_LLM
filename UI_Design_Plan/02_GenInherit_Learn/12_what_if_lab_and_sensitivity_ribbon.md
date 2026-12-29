# 12 — What-If Lab & Sensitivity Ribbon (`/learn/whatif`)

```text
====================================================================================================
 DOCUMENT  : 12_what_if_lab_and_sensitivity_ribbon.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/whatif  |  /learn/whatif/:caseId  |  /learn/whatif/:caseId?preset=:presetId
 DATA MODE : SYNTHETIC DATA ONLY — non-persistent simulation copy ("sandboxed twin")
 DENSITY   : Comfortable (16px body default; tabular-nums on all deltas, bounds, posteriors)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Mental Model & Pedagogical Goal

The **What-If Lab** (`/learn/whatif`) operationalizes the assistant verb **Tune** for learners. Genetics students frequently memorize brittle rules (*"skipped generation = recessive"*) without feeling how **sensitive** an inference is to a single observation or parameter assumption. By letting learners mutate **one controlled variable at a time** on a non-persistent copy of a synthetic family — and showing an immediate side-by-side **Before / After** hypothesis diff plus a continuous **Sensitivity Ribbon** — the lab trains counterfactual thinking and epistemic humility.

### 1.1 Supported One-Change-at-a-Time Perturbations

| Mutation Category | Control Type | Example Perturbation | Engine Binding |
| :--- | :--- | :--- | :--- |
| **Sex swap** | Toggle on parent node | Swap sex of `I-1` (father ↔ mother) to expose X-linked vs AD male-to-male | `F089` scenario copy + `F050` |
| **Epistemic flip** | Segmented 3-way pill | Mark `II-3` as `Untested (◌)` ↔ `Negative (○)` ↔ `Affected (●)` | `F089` + `F050` |
| **Consanguinity loop** | Toggle bridge edge | Add/remove first-cousin marriage edge between `II-2` and `II-3` | `F089` + `F053` |
| **Age adjustment** | Stepper / slider | Shift `III-2` age from `12 yr` to `48 yr` (updates late-onset penetrance) | `F089` + `F060` |
| **Penetrance sweep** | Continuous slider (0.10–1.00) | Sweep gene penetrance `p` and render live Sensitivity Ribbon | New **Sweep endpoint** (§12.2) |
| **Imprinting origin** | Origin toggle | Flip parent-of-origin silencing (maternal ↔ paternal germline) | `F089` + `F050` |
| **Phenocopy / non-penetrance** | Slider (0.00–0.20) | Vary background phenocopy rate $\epsilon$ | New **Sweep endpoint** (§12.2) |

### 1.2 Single-Variable Discipline & Multi-Diff Guard

By default, **Isolation Mode** is ON: flipping a second control prompts a gentle toast (`"Compare one change cleanly, or click 'Unlock Multi-Change' to stack mutations"`). Multi-change stacking records an ordered mutation chip trail (`[1] II-3: ○→◌` → `[2] p=0.9→0.5`) so learners can click any chip to rewind without losing the baseline.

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

/* Simulation & Sensitivity Ribbon Tokens */
--sim-banner-bg:     #E8F6FD;
--sim-banner-border: #0EA5E9;
--delta-up-text:     #0D9488;
--delta-down-text:   #DC2626;
--ribbon-ad-fill:    #1252B8;
--ribbon-ar-fill:    #0B6B9E;
--ribbon-xlr-fill:   #0EA5E9;
--ribbon-xld-fill:   #2F7BEA;
--ribbon-ambig-fill: #E2E8F0;
--ribbon-tipping:    #D97706;
```

### 2.1 Epistemic Vocabulary inside Before/After Pedigrees

| State | Glyph | Visual Rule | Diff Encoding in What-If Mode |
| :--- | :---: | :--- | :--- |
| Verified present | `●` | Solid `#1252B8` | Highlight ring in `#0EA5E9` if changed from baseline |
| Verified absent | `○` | Hollow `#1252B8` ring | Double dashed halo if mutated from `◌` |
| Unknown | `◌` | Dotted ring + grey-blue hatch | **NEVER** visually identical to `○` |
| Conflicting | `◐` | Amber `#D97706` zigzag ring | Shows conflict-introduced badge when edit causes contradiction |
| Inferred | ◑ | Half-filled gradient + prob bar | Animates probability delta bar (`0.50 → 0.14`) |
| Ghost | `⬚` | Dashed faded ring | Excluded from hard falsifiers unless promoted |

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Main What-If Lab Workspace (`/learn/whatif/:caseId`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit Learn] [What-If: SYN-FAM-118 v] [Hints 6/8] [SYNTHETIC DATA] [Cmd+K] [AK]   |
+--------------------------------------------------------------------------------------------------+
| SIMULATION BANNER: [~] Sandbox Copy — baseline case SYN-FAM-118 is NOT modified.                 |
| Active Change: [II-3: ○ negative  ->  ◌ unknown (untested)]   [Isolation: ON]   [Reset All]      |
+---------------------------------------------------+----------------------------------------------+
| LEFT: INTERACTIVE PEDIGREE (Diff Overlay ON)      | RIGHT: PERTURBATION CONTROLS                 |
|                                                   |                                              |
|    (I-1)● ---------- (I-2)○                       | 1. Pick a Person or Parameter                |
|      |                                            |    Selected: [ II-3 (daughter, 29 yr) ]      |
|   +--+----------+-------------+                   |                                              |
|   |             |             |                   | 2. Epistemic Status (click to flip)          |
| [II-1]●      [II-2]○      *(II-3)◌* [CHANGED]     |    ( ) ● Affected   ( ) ○ Negative           |
|                             (dotted + hatched)    |    (o) ◌ Untested (Unknown)                  |
|                                                   |                                              |
|   [Click any node to mutate | Click edge to loop] | 3. Node Attributes                           |
|   Overlay: (o)Diff ( )Posterior ( )Falsifiers     |    Sex: [ Female v ]   Age: [ - ] 29 [ + ]   |
|                                                   |    Consanguinity loop: [OFF] (toggle)        |
|   CertaintyStrip (Baseline -> Simulated):         |    Imprinting origin:  [None v]              |
|    Base: [Obs 5 | Inf 2 | Unk 0]                  |                                              |
|    Now : [Obs 4 | Inf 2 | Unk 1]  (+1 Unknown)    | 4. Quick Presets ("Try this!")               |
|                                                   |    [What if mother affected?]                |
|   > Pondering: "Checking the lattice... 140 ms"   |    [Add cousin marriage loop]                |
|                                                   |    [Drop penetrance to 0.40]                 |
+---------------------------------------------------+----------------------------------------------+
| BOTTOM BAND A: BEFORE vs AFTER HYPOTHESIS DIFF                                                   |
|                                                                                                  |
|  Mode   BASELINE                      SIMULATED (After Edit)            Delta / Falsifier Shift  |
|  ----------------------------------------------------------------------------------------------  |
|  AD     Compatible  (0.68 [0.54-0.79]) Compatible  (0.41 [0.22-0.61])   -0.27  [wider band!]     |
|  AR     Strained    (0.24 [0.15-0.35]) Compatible  (0.46 [0.28-0.66])   +0.22  [NEW LEADER!]     |
|  XLR    Impossible  [II-3 obs ○?]      Strained    (0.13 [0.04-0.28])   UN-FALSIFIED!            |
|  XLD    Impossible  [I-1->II-1 ●->●]   Impossible  [I-1->II-1 ●->●]     No change                |
|                                                                                                  |
|  WHY IT CHANGED (engine summary):                                                                |
|  Switching II-3 from verified negative (○) to untested (◌) removes the obligation against AR     |
|  and un-falsifies XLR. Uncertainty widens: margin collapses from 0.44 to 0.05 (UNRESOLVED).      |
+--------------------------------------------------------------------------------------------------+
| BOTTOM BAND B: SENSITIVITY RIBBON — Penetrance p (0.10 to 1.00)     [Variable: Penetrance v]     |
|                                                                                                  |
|  p = 0.10               0.35              0.50              0.75              0.90         1.00  |
|  +----------------------+-----------------+-----------------+-----------------+---------------+  |
|  | /////// AR ///////// | //// AR /////// |:: UNRESOLVED :: | :::::: AD ::::: | :::: AD ::::: |  |
|  +----------------------+-----------------+---▲-------------+-----------------+---------------+  |
|                                               |  Current: p = 0.80  [------o--]                  |
|                                     Tipping point: p = 0.54 (AR flips to AD)                     |
|                                                                                                  |
|  Confidence-band legend:  [■] AD   [■] AR   [■] XLR   [░] UNRESOLVED (< 0.15 margin)   ▲ Flip    |
|  [Data Table Toggle] [Export SVG] [Save Snapshot to Notebook] [Test Yourself in Case Studio ->]  |
+--------------------------------------------------------------------------------------------------+
```

### 3.2 Multi-Change Trail & Compare-Two-Snapshots Drawer

```text
+------------------------------------------------------------------+
| MUTATION HISTORY (non-persistent)         [Revert to Baseline]   |
|  o Baseline (SYN-FAM-118 v3)              Margin: 0.44 (AD)      |
|  |                                                               |
|  +--[1] II-3 status: ○ -> ◌               Margin: 0.05 (UNRES.)  |
|  |      (click to inspect diff)                                  |
|  +--[2] Penetrance p: 0.80 -> 0.40        Margin: 0.28 (AR)      |
|  |                                                               |
|  +--[3] Add loop: II-2 == II-3 (active)   Margin: 0.51 (AR)      |
|                                                                  |
|  [Ask Tutor: "Explain step 1->2 flip"]    [Copy Scenario Link]   |
+------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Simulation Isolation Banner */
.whatif-sim-banner {
  @apply flex flex-wrap items-center justify-between gap-3 px-4 py-2.5
         bg-[var(--sim-banner-bg)] border-y border-[var(--sim-banner-border)]
         text-sm text-[var(--brand-900)];
}

/* Before / After Comparison Table */
.whatif-diff-row {
  @apply grid grid-cols-[72px_1fr_1fr_160px] gap-4 items-center
         py-3 px-4 border-b border-[var(--line)] text-[15px];
}

.whatif-diff-row[data-status-flipped="true"] {
  @apply bg-[var(--portal-soft)] border-l-4 border-l-[var(--portal-accent-bright)];
}

/* Sensitivity Ribbon Track */
.sensitivity-ribbon-wrap {
  @apply relative w-full rounded-[10px] border border-[var(--line)]
         bg-[var(--surface)] p-4 flex flex-col gap-3;
}

.sensitivity-ribbon-track {
  @apply relative h-11 w-full rounded-[8px] overflow-hidden flex
         border border-[var(--line)] cursor-ew-resize;
}

.sensitivity-segment-ad    { background: repeating-linear-gradient(0deg, #1252B8, #1252B8 100%); }
.sensitivity-segment-ar    { background: repeating-linear-gradient(45deg, #0B6B9E, #0B6B9E 6px, #0F7AB3 6px, #0F7AB3 12px); }
.sensitivity-segment-xlr   { background: repeating-linear-gradient(-45deg, #0EA5E9, #0EA5E9 5px, #38BDF8 5px, #38BDF8 10px); }
.sensitivity-segment-unres { background: repeating-linear-gradient(90deg, #E2E8F0, #E2E8F0 4px, #F8FAFC 4px, #F8FAFC 8px); }

/* Tipping Point Marker */
.sensitivity-tipping-pin {
  @apply absolute top-0 bottom-0 w-0.5 bg-[var(--status-warn)] pointer-events-none;
}

.sensitivity-current-thumb {
  @apply absolute top-[-4px] bottom-[-4px] w-3 rounded-[4px]
         bg-white border-2 border-[var(--brand-900)]
         shadow-sm cursor-grab active:cursor-grabbing
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}

/* Epistemic Changed Ring on Pedigree */
.node-whatif-changed {
  stroke: var(--portal-accent-bright);
  stroke-width: 3;
  filter: drop-shadow(0 0 0 4px rgba(14, 165, 233, 0.25));
}
```

### 4.1 Pondering Words (What-If Coaching Tone)

- `"Peeling posteriors"` — recomputing node posteriors on the perturbed graph
- `"Checking the lattice"` — re-running `F050` admissibility and falsification checks
- `"Weighing hypotheses"` — sweeping parameter grid values to locate tipping points
- `"Mapping your step"` — diffing baseline vs simulated falsifier sets
- `"Framing feedback"` — producing the plain-language `"Why it changed"` summary

---

## 5. TypeScript Prop & Data Contracts

```ts
export type InheritanceMode = 'AD' | 'AR' | 'XLR' | 'XLD' | 'MT' | 'UNRESOLVED';

export type PerturbationKind =
  | 'epistemic_flip'
  | 'sex_swap'
  | 'age_shift'
  | 'consanguinity_toggle'
  | 'imprinting_origin'
  | 'penetrance_value'
  | 'phenocopy_value';

export interface ScenarioMutation {
  mutationId: string;
  order: number;
  kind: PerturbationKind;
  targetId?: string;              // node or edge ID for local edits
  label: string;                  // e.g. "II-3: ○ -> ◌"
  beforeValue: string | number | boolean;
  afterValue: string | number | boolean;
  timestampIso: string;
}

export interface HypothesisComparisonRow {
  mode: Exclude<InheritanceMode, 'UNRESOLVED'>;
  baselineStatus: 'compatible' | 'strained' | 'impossible';
  simulatedStatus: 'compatible' | 'strained' | 'impossible';
  baselinePosterior: { point: number; low: number; high: number };
  simulatedPosterior: { point: number; low: number; high: number };
  deltaPoint: number;
  falsifierAdded?: string;
  falsifierRemoved?: string;
  statusFlipped: boolean;
}

export interface SensitivityBand {
  paramStart: number;
  paramEnd: number;
  leadingMode: InheritanceMode;
  marginAtMidpoint: number;
  avgConfidenceLow: number;
  avgConfidenceHigh: number;
}

export interface TippingPoint {
  paramValue: number;             // e.g. 0.54
  fromMode: InheritanceMode;
  toMode: InheritanceMode;
  explanation: string;            // 1 sentence
}

export interface SensitivityRibbonProps {
  variable: 'penetrance' | 'phenocopy' | 'age_years';
  min: number;
  max: number;
  step: number;
  currentValue: number;
  bands: SensitivityBand[];
  tippingPoints: TippingPoint[];
  isLoading: boolean;
  gridCapNotice?: string;         // e.g. "Sweep computed at 19 grid points (cap: 25)"
  onScrub: (nextValue: number) => void;
  onCommit: (finalValue: number) => void;
}

export interface WhatIfDiffResponse {
  scenarioCopyId: string;
  baselineFamilyId: string;
  baselineVersion: number;
  isPersistent: false;            // literal guard — never mutates baseline
  mutationsApplied: ScenarioMutation[];
  certaintyBaseline: { observed: number; inferred: number; unknown: number };
  certaintySimulated: { observed: number; inferred: number; unknown: number };
  rows: HypothesisComparisonRow[];
  marginBefore: number;
  marginAfter: number;
  whyItChanged: string;
  conflictIntroduced?: { message: string; affectedNodeIds: string[] };
  engineFunctions: string[];      // e.g. ["F089", "F050", "F051", "F060"]
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Scrubbing the Sensitivity Ribbon (Zero-Jank Pattern)

1. **Pointer drag / Arrow key move:** Immediately repositions thumb and interpolates precomputed `SensitivityBand` readout locally at 60 fps (`"At p = 0.54, AD overtakes AR"`).
2. **Debounced server check (200 ms after stop / pointerup):** Fires `POST /v1/learn/whatif/evaluate` to refresh exact `HypothesisComparisonRow` confidence bounds and node posteriors on the pedigree.
3. **Predict-first challenge mode:** Optional toggle `"Predict before flipping"` asks `"Will flipping II-3 to ◌ make XLR compatible again?"` before displaying the diff table — turning the lab into active discovery.
4. **Conflict introduction:** If a mutation creates a direct Mendelian impossibility (e.g., affected son + unaffected carrier-impossible father under strict parameters), the affected node displays `◐` amber zigzag ring and the diff table shows an inline amber alert naming the rule broken.
5. **Grid-size cap honesty:** Server sweeps cap at **25 grid points** and **3 seconds** runtime (UX Plan §12.2). If a learner chooses ultra-fine step `0.01`, the UI cleanly snaps to `0.04` and displays a transparent `gridCapNotice`.

### 6.2 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Loading (initial case)** | Split skeleton matching pedigree box + control panel + flat grey ribbon bar (`"Checking the lattice..."`). |
| **Loading (recomputing sweep)** | Existing ribbon stays visible at 65% opacity with a subtle top indeterminate sky-cyan line; thumb stays draggable without losing focus. |
| **Empty (no case selected)** | Gallery of 4 curated synthetic starter scenarios (`"Hidden skip"`, `"Consanguinity surprise"`, `"Late-onset penetrance"`, `"X-linked uncle"`). |
| **Error (sweep timeout / 5xx)** | Amber alert strip inside Ribbon frame preserving the last valid table + `request_id` + `[Retry Sweep]` and `[Reset Mutation]`. |
| **Offline** | Previously fetched sweep bands remain interactively scrubbable locally; changing discrete pedigree mutations disables live re-eval with `"Offline — local ribbon scrubbing only"`. |
| **Reduced motion** | Ribbon segment crossfades and pedigree ring pulses disabled; instant crisp color/label updates. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `ArrowLeft` / `ArrowRight` | Sensitivity Ribbon | Step parameter by `step` (`0.05` or `1 yr`); `Shift+Arrow` jumps `4×` step |
| `Home` / `End` | Sensitivity Ribbon | Jump to minimum / maximum sweep bound |
| `Space` | Pedigree Node | Cycle epistemic status preview (`● → ○ → ◌`) when Isolation Mode is ON |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Lab Workspace | Undo / redo last mutation in the non-persistent mutation stack |
| `R` | Lab Workspace | Reset all mutations back to baseline |
| `D` | Lab Workspace | Toggle pedigree overlay between `Diff`, `Posterior`, and `Falsifiers` |
| `T` | Sensitivity Ribbon | Toggle accessible data table of sweep grid values |
| `S` | Lab Workspace | Save current baseline-vs-simulated snapshot to `/learn/notebook` |
| `Alt+1` / `Alt+2` / `Alt+3` | Quick Presets | Apply one of the 3 curated `"Try this!"` presets |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Ribbon ARIA slider contract:** The scrubber thumb implements `role="slider"` with `aria-label="Penetrance parameter"`, `aria-valuemin`, `aria-valuemax`, `aria-valuenow`, and rich `aria-valuetext` (e.g. `"0.54 — tipping point where Autosomal Dominant overtakes Autosomal Recessive"`).
2. **Patterned segments (color-blind safe):** Every ribbon band uses a distinct SVG/CSS stripe angle + inline text label when wide enough (`>= 72px`) so deuteranopia/protanopia learners distinguish AD, AR, XLR, and UNRESOLVED reliably.
3. **Table fallback:** Mandatory `Data Table Toggle` renders the exact sweep grid `[Parameter | Leading Mode | AD [CI] | AR [CI] | XLR [CI] | Margin | Status]`.
4. **Live delta announcements:** When a discrete edit flips a mode from `Impossible` to `Compatible`, an `aria-live="polite"` region announces the exact change once without stealing keyboard focus.
5. **Contrast & focus:** All numeric deltas pair directional symbols (`▲`, `▼`, `=`) with text colors meeting `>= 4.5:1` (`#0D9488` on `#FFFFFF` is AA-safe for bold/large, darkened to `#0F766E` for 14px body text!).
6. **Non-persistent clarity:** Screen readers read the simulation banner as `role="region" aria-label="Simulation notice"` before the mutation controls.

---

## 9. Backend API & Learning-Service Mappings

### 9.1 Existing Platform Endpoints Reused

| Endpoint | Binding & Role |
| :--- | :--- |
| `GET /v1/families/{family_id}/pedigree` | Baseline `PedigreeSpec` (`F091`) — read-only |
| `GET /v1/families/{family_id}/ledger` | Baseline observed claims and assay scopes |
| `GET /v1/families/{family_id}/versions` | Shows immutable baseline version badge (`v3`) |
| `GET /v1/runs/{run_id}/events` | SSE progress for multi-point sensitivity sweeps |
| `GET /v1/claims/{claim_id}/provenance` | Provenance popover for any baseline falsifier chip |

### 9.2 New Endpoints Required (UX Plan §12.2 & §12.3)

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `POST /v1/learn/whatif/evaluate` | Wraps scenario engine `F089` on a **non-persistent copy**; returns `WhatIfDiffResponse` | Rejects any non-synthetic family ID server-side |
| `POST /v1/learn/whatif/sweep` | **Parameter sweep & sensitivity** function (§12.2): runs `F089` across bounded grid (<=25 pts, <=3s) | Returns `SensitivityBand[]` + `TippingPoint[]` |
| `GET /v1/learn/whatif/presets?caseId=...` | Returns curated pedagogical `"Try this!"` perturbations for the case | Linked from Reasoning Gym & Tutor |
| `POST /v1/learn/notebook/entries` | Saves a baseline-vs-simulated snapshot & ribbon SVG into learner Notebook | Stores mutation list + hash |

---

## 10. Worked Pedagogical Example: "The Vanishing Skip" (`SYN-FAM-118`)

To illustrate how all panels synchronize under a single edit, consider baseline synthetic case `SYN-FAM-118 v3` (AD with incomplete penetrance vs AR vs XLR):

| Step | Action | Baseline `p` / State | Simulated `p` / State | Observed Lattice Shift | Tipping Point / Insight |
| :---: | :--- | :--- | :--- | :--- | :--- |
| 0 | Open case | `II-3 = ○ negative`, `p = 0.80` | — | AD `0.68 [0.54–0.79]` leads AR `0.24`; XLR impossible | Margin = `0.44` (confident AD) |
| 1 | Click `II-3`, flip to `◌` | `II-3 = ○` | `II-3 = ◌ unknown` | AD drops to `0.41`; AR rises to `0.46`; XLR un-falsified (`0.13`) | Margin collapses to `0.05` (`UNRESOLVED`) |
| 2 | Scrub Penetrance Ribbon | `p = 0.80` | `p = 0.54` | Ribbon hits amber pin `▲`; AR ties AD | Learners *see* tipping point at `p = 0.54` |
| 3 | Continue scrubbing left | `p = 0.80` | `p = 0.35` | AR leads cleanly (`0.58`); AD falls (`0.29`) | Low penetrance makes skipped gen common |
| 4 | Click `[Reset All]` → Add loop | No loop | `II-2 ══ II-3` | `F053` updates `F` for `III-1` from `0` to `0.0625` | AR boosts via shared IBD haplotype |

### 10.1 Responsive Layout Breakpoints

| Breakpoint | Width | Layout Behavior |
| :--- | :--- | :--- |
| **Desktop Wide** | `>= 1280px` | 2-column top (`Pedigree 58% | Controls 42%`), full-width Before/After table, full-width Sensitivity Ribbon |
| **Laptop / Tablet Landscape** | `1024px–1279px` | 2-column top (`52% | 48%`), delta badge stacks inline inside diff cells |
| **Tablet Portrait** | `768px–1023px` | Pedigree stacked above horizontal 2-column Perturbation Card grid; scrollable diff table with sticky Mode column |
| **Mobile** | `< 768px` | Pedigree with pinch-zoom + sticky bottom simulation pill; controls collapse into accordion; diff switches to stacked Baseline/After cards; ribbon remains touch-scrubbable with `44px` tall thumb |

---

## 11. Complete JSON Payload Contract (Evaluate & Sweep)

```json
{
  "request": {
    "baselineFamilyId": "SYN-FAM-118",
    "baselineVersion": 3,
    "variable": "penetrance",
    "range": { "min": 0.1, "max": 1.0, "requestedStep": 0.05 },
    "mutations": [
      { "kind": "epistemic_flip", "targetId": "II-3", "afterValue": "unknown" }
    ]
  },
  "response": {
    "scenarioCopyId": "scn_9e3f01c2",
    "isPersistent": false,
    "gridPointsComputed": 19,
    "gridCapNotice": "Sweep computed at 19 grid points (cap: 25, 3s limit)",
    "elapsedMs": 412,
    "tippingPoints": [
      {
        "paramValue": 0.54,
        "fromMode": "AR",
        "toMode": "AD",
        "explanation": "Above p = 0.54, seeing unaffected obligate carriers penalizes AD less than AR's carrier base rate."
      }
    ],
    "dataBadge": "SYNTHETIC_DATA"
  }
}
```

---

## 12. Engineering State Machine & Telemetry

```text
  [IDLE_BASELINE] --select control--> [LOCAL_PREVIEW] --debounce 200ms--> [SERVER_EVAL]
         ^                                  |                                  |
         |                            drag ribbon                    +---------+---------+
    [Reset All]                             v                        v                   v
         |                          [SCRUB_60FPS]              [DIFF_READY]       [EVAL_ERROR]
         +----------------------------------+                        |                   |
                                                                     +--[Retry]----------+
```

### 12.1 Analytics & Learning Telemetry (Non-PII)

- `learn.whatif.mutation_applied` `{ kind, isolationMode, caseId }`
- `learn.whatif.ribbon_scrub_committed` `{ variable, fromVal, toVal, crossedTippingPoint }`
- `learn.whatif.predict_first_checked` `{ predictedFlip, actualFlip }`
- `learn.whatif.snapshot_saved` `{ mutationCount, hasConflict }`

---

## 13. Component Acceptance Checklist (QA / E2E)

- [ ] Persistent simulation banner (`isPersistent: false`) visible across all breakpoints and scroll positions.
- [ ] Mutating `II-3` from `○` to `◌` immediately renders dotted ring + diagonal hatch — never looks like `○`.
- [ ] Baseline case version `v3` verified unchanged in backend after 20 successive mutations + page reload.
- [ ] Sensitivity Ribbon keyboard-scrubs via `ArrowLeft`/`ArrowRight`/`Home`/`End` and updates `aria-valuetext`.
- [ ] Screen-reader table toggle displays exact numeric confidence bands matching SVG plot.
- [ ] Debounce ensures dragging across 400px fires `<= 2` network calls (never per-frame HTTP spam).
- [ ] Crossing a tipping point announces flip once in `aria-live="polite"` without moving focus.
- [ ] Passing a non-synthetic family ID returns HTTP `403` cleanly with no leaked data.
- [ ] Reduced-motion mode removes ring pulses and ribbon transitions cleanly.

---

## 14. Anti-Patterns to Reject

- **Do NOT** allow What-If mutations to overwrite the baseline synthetic case — always show the sky-cyan simulation banner and enforce `isPersistent: false`.
- **Do NOT** display bare point probabilities (`"AD: 41%"`) without confidence bounds `[0.22–0.61]` — uncertainty widening is the #1 lesson of removing an observation.
- **Do NOT** auto-apply 4 simultaneous mutations by default; learners cannot attribute which change caused the flip unless Isolation Mode stays primary.
- **Do NOT** encode Sensitivity Ribbon bands by color hue alone — always combine stripe pattern, legend, inline labels, and tabular view.
- **Do NOT** issue an HTTP request per animation pixel while dragging the slider — decouple 60fps local scrubbing from debounced server verification.
- **Do NOT** silently drop tipping points inside narrow gaps; if the sweep step misses a sharp jump, flag `"Possible transition between 0.50 and 0.55"`.
- **Do NOT** permit real or Care-portal families into the Learn What-If Lab endpoint.
- **Do NOT** show ungrounded LLM narrative guesses inside `"Why it changed"` — always derive explanation strictly from the diff of `F050`/`F051`/`F053`/`F060` outputs.

---

*Cross-references:* [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) · [13_pedigree_builder_and_live_r1_r9_linter.md](./13_pedigree_builder_and_live_r1_r9_linter.md) · [16_concepts_encyclopedia_and_interactive_glossary.md](./16_concepts_encyclopedia_and_interactive_glossary.md) · [19_notebook_saved_explanations_and_export.md](./19_notebook_saved_explanations_and_export.md)
