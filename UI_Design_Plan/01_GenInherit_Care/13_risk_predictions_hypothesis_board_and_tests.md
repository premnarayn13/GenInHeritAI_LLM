# 13 — Risk, Predictions, Hypothesis Board & Recommended Tests

```text
==============================================================================================================
 DOCUMENT : 13_risk_predictions_hypothesis_board_and_tests.md
 PORTAL   : GenInherit Care (Clinician Mode — /care/families/:id/risk)
 IDEOLOGY : "The Case Room" — competing hypotheses, bounded probabilities, falsifiers, minimum next test.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : F047–F060, F067, F072, F083–F087, F089, F092, F093, F097 | Intents T03, T04, T05, T11
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Design Stance

The **Risk & Tests** workspace (`/care/families/:id/risk`) is the clinical reasoning core of **GenInherit Care**. It unites three interlocking questions every geneticist or family physician asks in a case conference:

1. **What explanations survive the evidence?** → **Hypothesis Board** powered by the deterministic MOI falsification lattice (`F050`), ploidy resolver (`F048`), and chromosome-class gate (`F047`). Shows competing modes side-by-side with explicit **Impossible / Strained / Compatible** badges, **falsifier chips**, **escape cost**, and the **decision margin** between the top two hypotheses. When margin is below threshold, a calm, prominent **`UNRESOLVED`** banner prevents premature closure.
2. **How sure are our probabilities — and why?** → **Predictions Panel** rendering carrier posteriors (`F051`), obligate carriers (`F052`), age-and-penetrance conditioning (`F053`), recurrence risk (`F060`), and Kaplan-Meier onset curves (`F072`). **Never renders a bare percentage** — every probability uses a **`ConfidenceBand`** (point estimate + lower/upper interval + assumptions checklist + `Inferred` half-filled glyph).
3. **What is the smallest test that settles this?** → **Next Best Test Panel** (`F084`, `F085`, `F086`, `F083`) ranking concrete laboratory tests and relatives by **information gain** — explicitly displaying *which competing hypotheses each test separates*, *its assay scope limits*, and *cascade testing order*.

A persistent **`What Would Change This`** strip spans across the bottom/top so clinicians immediately see the exact missing facts that would flip the leading hypothesis before making any clinical communication.

---

## 2. Route, Shell Integration & Bento Layout Architecture

- **Primary Route:** `/care/families/:familyId/risk`
- **Query Parameters:**
  - `version=<int>` (strictly version-locked to Ledger)
  - `locus=<locus_id>` (filters hypothesis lattice & predictions when multiple genes exist)
  - `panel=all|hypotheses|predictions|tests`
  - `target=<individual_id>` (focuses recurrence / carrier posterior calculation)
  - `scenario=<open>` (opens Doc 14 *Tune / What-If* spring side panel)
- **Density Mode:** Care Compact (`14px` body, `tabular-nums` strictly enforced on all probabilities, CIs, margins, escape costs, and ages).

### 2.1 High-Fidelity ASCII Wireframe — Desktop (1440px)

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [FAM-042 Smith-Cohort v] [v7 · a91f0c] [Locus: LMNA chr1 v] [SYNTHETIC DATA]         |
+------------+-----------------------------------------------------------------------+-----------------------+
| SIDEBAR    | RISK & TESTS — Hypotheses, Bounded Predictions & Next Best Test       | CONTEXT DRAWER (380px)|
|            | --------------------------------------------------------------------- | [X] Close             |
| Family     | +- UNRESOLVED / MARGIN STATUS BANNER --------------------------------+|                       |
|  Overview  | | ⚠ UNRESOLVED (Margin Δ = 0.14 < 0.25)   Top 2: AD vs. De Novo       || HYPOTHESIS: AD        |
|  Pedigree  | | Assumptions: penetrance 0.72 (0.55–0.86) · build GRCh38 · 4 unk.    || Status: COMPATIBLE    |
|  Ledger    | |                         [⊞ Tune What-If (Simulation)] [Ask Copilot] || Escape cost: 0        |
|  Insights  | +---------------------------------------------------------------------+| --------------------- |
| >Risk      |                                                                       | SPECIAL MECHANISMS    |
|  Timeline  | +- 1. HYPOTHESIS BOARD (F050 · F097) — Horizontal Bento Cards -------+| • De novo gate: OPEN  |
|  Reports   | | [AD · LEADING]     | [De Novo]        | [AR]         | [X-Linked]   ||   (F054: II-2 untest.)|
|            | | ● Compatible       | ◑ Strained       | ✕ Impossible | ✕ Impossible || • Mosaicism: 2–6%     |
|            | | Margin: +0.14      | Escape: 1        | Falsified:   | Falsified:   ||   (F055: somatic unk) |
|            | | Inferred: ◐ 58%    | Inferred: ◐ 44%  | [♂→♂ n/a]    | [Chr 1 auto.]|| • UPD/Imprint: LOW    |
|            | | [███░░ 42–71%]     | [██░░░ 29–58%]   | [1 hom/het]  | [F047 gate]  || • CNV homozyg.: CLEAR |
|            | | Falsifiers: 0      | Needs: II-2 neg. | 2 violations | 1 hard rule  ||                       |
|            | | [Inspect] [Tune]   | [Inspect] [Tune] | [Why?]       | [Why?]       || SUPPORTING EVIDENCE   |
|            | +--------------------+------------------+--------------+--------------+| [● I-1] [● III-1]     |
|            |                                                                       | [P01] [P02] [P09]     |
|            | +- 2. PREDICTIONS (F051–F060, F072) ---+ +- 3. NEXT BEST TEST (F084)-+|                       |
|            | | Target: III-1 Future Child           | | #1 ★ BEST SEPARATOR        || [Compare AD vs DeNovo]|
|            | | Recurrence (ConfidenceBand):         | | Test: Targeted LMNA Seq    || [Add to Report]       |
|            | |  ◐ 36.0%  [ 27.5% ───●─── 43.0% ]    | | Who : ◌/// II-3 (mother)   ||                       |
|            | |  Reason: 50% transm. × 0.72 pen.     | | Separates: AD vs De Novo   ||                       |
|            | |  [Adjust: ⊞ Tune penetrance/age]     | | Info Gain: 0.78 bits       ||                       |
|            | |                                      | | Assay limit: No CNV/del    ||                       |
|            | | Untested Relatives (Peeling F051):   | | [Add to Order Plan] [Why?] ||                       |
|            | |  ◌/// II-3  ◐ 48% [31–64%] · Obl? No | | -------------------------- ||                       |
|            | |  ◌/// IV-1  ◐ 24% [14–35%] · Age 6y  | | #2 Cascade: II-2 + III-2   ||                       |
|            | |                                      | | #3 CNV/MLPA (F059 guard)   ||                       |
|            | | [ChartFrame: Penetrance KM (F092)]   | | #4 Surveillance (F087) ->  ||                       |
|            | |  100%|         ╭──────────           | +----------------------------+|                       |
|            | |   50%|    ╭────╯  (95% CI ribbon)    |                               |                       |
|            | |    0%|────╯                          | +- WHAT WOULD CHANGE THIS ---+|                       |
|            | |      0   20   40   60   80 age       | | • If ◌/// II-3 tests ● HET:||                       |
|            | | [Data Table] [Provenance] [Export]   | |   AD jumps to 94% (+0.88)  ||                       |
|            | +--------------------------------------+ | • If ◌/// II-2 tests ○ WT: ||                       |
|            |                                          |   De Novo/Mosaic rises.    ||                       |
|            |                                          | [Simulate either -> Tune]  ||                       |
|            |                                          +----------------------------+|                       |
+------------+-----------------------------------------------------------------------+-----------------------+
```

### 2.2 Secondary Visual Sub-Views Inside Predictions Card
- **Recurrence Breakdown Bar (`F093`)**: Stacked visual separating *affected carrier*, *unaffected carrier (non-penetrant)*, and *non-carrier* probabilities with interval whiskers — never collapses risk into one ambiguous slice.
- **Carrier Posterior Table (`F051`, `F052`, `F053`)**: Lists every non-genotyped relative with `Obligate?` badge (`F052`), unadjusted Mendelian prior, age-conditioned posterior (`F053`), and `ConfidenceBand`.
- **Special Mechanism Drawer Chips**: Explicit badges evaluated deterministically so subtle inheritance scenarios are never silently ignored:
  - `F054` **De novo gate** (checks parental verification & `VERIFIED_ABSENT` requirement)
  - `F055` **Mosaicism assessor** (parental germline recurrence floor)
  - `F056` **UPD / Imprinting assessor** (parent-of-origin check)
  - `F057` **Mitochondrial heteroplasmy module** (variable load caveat)
  - `F058` **Compound-het phase resolver** (in-cis vs in-trans)
  - `F059` **CNV apparent homozygosity check** (flags hidden exon deletion risk)
  - `F074` **Phenocopy assessor** (accounts for non-genetic phenocopies)

---

## 3. Signature Visual Grammar, Exact CSS & Tailwind Specs

### 3.1 Hypothesis Status Tokens & Visual Rules

| Status | Visual Badge | Card Border / Surface | Meaning |
| :--- | :--- | :--- | :--- |
| **Compatible (Leading)** | `● Compatible` (`#0D9488` / `#1252B8` pill) | `1.5px solid #1252B8`, subtle `#F2F7FE` header band | Zero hard falsifications; highest posterior |
| **Compatible (Tied / Close)** | `● Compatible` + `UNRESOLVED` amber chip | `1px solid #D97706`, `#FFFCF5` tint | Margin Δ `< 0.25` (configurable threshold) |
| **Strained** | `◑ Strained` (`#92400E` on `#FEF6E7`) | `1px solid rgba(217,119,6,0.45)`, escape cost shown | Requires auxiliary event (non-penetrance, mosaicism, phenocopy) |
| **Impossible** | `✕ Impossible` (slate `#4A5A70` + diagonal hatch footer) | `1px dashed #CBD5E1`, `#F8FAFD` surface, `75%` opacity | Hard biological/chromosomal falsification (clickable falsifier chips) |

> **Design Rule:** Impossible hypotheses are **never deleted or hidden**. Clinicians must be able to show a colleague or patient *why* X-linked or AR was ruled out (via `F097` lattice falsifier chips).

### 3.2 Exact CSS Styles

```css
/* Risk, Predictions & Hypothesis Board */
.confidence-band-track {
  position: relative;
  height: 8px;
  border-radius: 999px;
  background: #EBF3FF;
  border: 1px solid #DCE5F1;
  width: 100%;
}

.confidence-band-range {
  position: absolute;
  top: 0;
  bottom: 0;
  background: rgba(47, 123, 234, 0.35);
  border-radius: 999px;
}

.confidence-band-point {
  position: absolute;
  top: 50%;
  width: 10px;
  height: 10px;
  transform: translate(-50%, -50%);
  border-radius: 50%;
  background: #1252B8;
  border: 2px solid #FFFFFF;
  box-shadow: 0 0 0 1px #0A2A5E;
}

.hypothesis-card--leading {
  background: #FFFFFF;
  border: 1.5px solid #1252B8;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(18, 82, 184, 0.08);
}

.hypothesis-card--strained {
  background: #FFFCF5;
  border: 1px solid rgba(217, 119, 6, 0.45);
  border-radius: 10px;
}

.hypothesis-card--impossible {
  background: #F8FAFD;
  border: 1px dashed #CBD5E1;
  border-radius: 10px;
  opacity: 0.78;
}

.inferred-glyph {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 1.5px solid #1252B8;
  background: linear-gradient(90deg, #1252B8 50%, #FFFFFF 50%);
  display: inline-block;
  flex-shrink: 0;
}

.unresolved-banner {
  background: #FEF6E7;
  border: 1px solid rgba(217, 119, 6, 0.4);
  border-left: 4px solid #D97706;
  border-radius: 10px;
}

.what-changes-strip {
  background: linear-gradient(180deg, #F2F7FE 0%, #FFFFFF 100%);
  border: 1px solid #C9DEFB;
  border-radius: 10px;
}
```

### 3.3 Tailwind Utility Recipes

| Component | Classes |
| :--- | :--- |
| Confidence Percentage | `text-[20px] font-semibold text-[#0F1B2D] tabular-nums tracking-[-0.02em]` |
| Confidence Bounds Label | `text-[12px] text-[#4A5A70] tabular-nums font-mono` |
| Falsifier Chip | `inline-flex items-center gap-1 px-2 py-0.5 rounded-[6px] bg-[#FEF2F2] border border-[#DC2626]/25 text-[#991B1B] text-[11.5px] font-medium` |
| Escape Cost Badge | `font-mono text-[11px] px-1.5 py-0.5 rounded bg-[#FEF6E7] text-[#92400E] tabular-nums` |
| Next Best Test #1 Card | `bg-[#EBF3FF]/60 border border-[#2F7BEA] rounded-[10px] p-3.5` |
| Info Gain Pill | `font-mono text-[11.5px] font-semibold px-2 py-0.5 rounded-full bg-white border border-[#C9DEFB] text-[#0A2A5E] tabular-nums` |
| What-Would-Change Row | `flex items-center justify-between gap-3 py-2 border-b border-[#DCE5F1] last:border-b-0 text-[13px]` |

---

## 4. TypeScript Prop & Data Contracts

```ts
export type HypothesisStatus = 'COMPATIBLE' | 'STRAINED' | 'IMPOSSIBLE';

export type InheritanceMode =
  | 'AD'
  | 'AR'
  | 'XLD'
  | 'XLR'
  | 'YL'
  | 'MITO'
  | 'DE_NOVO'
  | 'MOSAIC'
  | 'IMPRINTING_UPD'
  | 'DIGENIC';

export interface ConfidenceBandDTO {
  point: number;            // 0..1
  lower: number;            // 0..1
  upper: number;            // 0..1
  reason: string;           // plain explanation of bound width
  basis: 'ANALYTICAL' | 'PENETRANCE_BOUND' | 'AGE_ADJUSTED' | 'CALIBRATED_MODEL';
  assumptions: string[];
}

export interface FalsifierDTO {
  id: string;
  rule_code: string;        // e.g., "F047_CHR_CLASS", "R_MALE_TO_MALE"
  label: string;            // short chip label
  explanation: string;
  evidence_ids: string[];
  severity: 'HARD' | 'SOFT';
}

export interface HypothesisCardDTO {
  mode: InheritanceMode;
  label: string;
  status: HypothesisStatus;
  is_leading: boolean;
  posterior: ConfidenceBandDTO | null;
  escape_cost: number;      // 0 = pure compatible; >=1 auxiliary events
  escape_mechanism?: string;
  margin_vs_runner_up: number | null;
  falsifiers: FalsifierDTO[];
  supporting_evidence_ids: string[];
  special_gate_flags: {
    de_novo_gate: 'OPEN' | 'CLOSED_PARENTAL_CARRIER' | 'NEEDS_PARENT_TESTING';
    mosaicism_considered: boolean;
    upd_imprinting_flag: boolean;
    cnv_apparent_hom_risk: boolean;
  };
}

export interface CarrierPosteriorRow {
  individual_id: string;
  pedigree_label: string;
  age: number | null;
  is_obligate_carrier: boolean;
  epistemic_state: 'STRICT_UNKNOWN' | 'VERIFIED_PRESENT' | 'VERIFIED_ABSENT';
  prior_probability: number;
  age_adjusted_posterior: ConfidenceBandDTO;
  penetrance_used: number;
}

export interface RecommendedTestDTO {
  rank: number;
  target_individual_id: string;
  target_pedigree_label: string;
  test_type: string;        // e.g., "Targeted LMNA SNV/indel Sequencing"
  gene_panel_suggestion?: string;
  separates_modes: [InheritanceMode, InheritanceMode];
  information_gain_bits: number;
  assay_limitations: string[];
  possible_outcomes: Array<{
    outcome_label: string;  // "HET (Present)"
    resulting_leading_mode: InheritanceMode;
    resulting_margin: number;
  }>;
  cascade_priority: 'INDEX_PARENT' | 'FIRST_DEGREE' | 'SECOND_DEGREE' | 'CONFIRMATORY';
}

export interface WhatWouldChangeItem {
  id: string;
  condition_label: string;  // "If II-3 tests HET (Present)"
  target_individual_id: string;
  hypothetical_state: 'VERIFIED_PRESENT' | 'VERIFIED_ABSENT';
  flip_summary: string;     // "AD margin rises from +0.14 to +0.88 (RESOLVED)"
  magnitude: 'FLIPS_LEAD' | 'RESOLVES_TIE' | 'NARROWS_CI';
}

export interface RiskAndTestsViewProps {
  familyId: string;
  ledgerVersion: number;
  locusId?: string;
  onOpenTunePanel: (preset?: { targetId?: string; state?: string }) => void;
  onOpenLedgerEvidence: (evidenceId: string) => void;
  onAddToReport: (blockType: 'hypotheses' | 'predictions' | 'tests', payload: unknown) => void;
  onAskCopilot: (prompt: string, entityChips: string[]) => void;
}
```

---

## 5. Interaction Flows

### 5.1 Inspecting Falsifiers & Competing Margin
1. Clicking a **`Falsifier`** chip opens a glassmorphic `ProvenancePopover` naming the exact individual(s), chromosome/ploidy rule (`F047`/`F048`), and source evidence tier (`T1`/`T2`).
2. Clicking **`Compare Top 2`** locks two `HypothesisCard` items side-by-side inside the Context Drawer, highlighting diverging expectations (e.g., *Predicted recurrence for sibling: AD 36% vs De Novo germline mosaic floor 2–6%*).
3. When `margin_vs_runner_up < 0.25`, **`UNRESOLVED`** cannot be dismissed or hidden; clinicians can record their own clinical judgment via **`Record Decision`** (Decision Journal entry, Doc 17).

### 5.2 Exploring ConfidenceBands & Penetrance Curve (`ChartFrame`)
1. Every percentage renders inside `<ConfidenceBand />` — hovering or pressing `Enter` displays the exact formula reason, penetrance assumptions (`F053`), and model calibration state (`F067`).
2. Toggle **`Data Table`** on the Kaplan-Meier penetrance curve (`F072`, `F092`) switches smoothly to an accessible numeric table showing age bin, cumulative penetrance, 95% CI, and number-at-risk (`tabular-nums`).
3. Clicking **`⊞ Tune`** on any prediction or hypothesis opens the **What-If Simulation Side Panel** (Doc 14) pre-focused on that exact parameter or untested relative, running non-persistent counterfactuals via `F089`.

### 5.3 Acting on "Next Best Test" & "What Would Change This"
1. Clicking any row in **`What Would Change This`** offers a 1-click button **`Simulate →`** opening Doc 14 with that hypothetical genotype applied to a scratch copy of the ledger.
2. Clicking **`Add to Order Plan`** / **`Add to Report`** stages the ranked test (`F084`), assay limitations, and cascade plan (`F086`) as a draft block inside Reports Composer (Doc 16) — **never** placing a real lab order or releasing to the family automatically.
3. Optional **`Surveillance Guidance`** link (`F087`) fetches published guideline references clearly marked `"Reference only — not clinical order or prescription"`.

---

## 6. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Loading** | Shimmer skeleton preserving 4 HypothesisCard slots, ConfidenceBand bar tracks, KM chart rectangle (`aspect-[16/9]`), and 3 ranked test rows. | Stream-friendly: cards populate individually as backend completes (`step.completed`). |
| **Empty (No Locus / Needs Data)** | Calm card: *"Insufficient verified genetic or pedigree structure to evaluate inheritance hypotheses."* Lists `mvc_missing` items (`F024`). | **`Add data via Ingestion`** or **`Open Ledger`** |
| **Degraded (Model Offline)** | Top calm blue bar: *"Deterministic mode: F050–F060 calculations and bounds are live; narrative phrasing uses verified templates (`F101`)."* | Zero loss of numeric precision; no retry panic. |
| **No Test Needed (Resolved)** | When margin `>= 0.90` and zero actionable unknowns remain: Next Best Test shows subtle green-teal `#0D9488` card: *"No additional discriminating test required for mode separation; review cascade testing (`F086`)."* | **`View Cascade Plan`** |
| **Error (RFC 9457)** | `E_TIER1` / `E_DATA` / `E_TIMEOUT` inline panel with `X-Request-ID`. Never renders partial numbers without uncertainty bounds. | **`Retry run`** / **`Inspect Ledger`** |
| **Offline** | Cached last computed bundle renders with `Offline · Snapshot v7` pill; **`Tune`** simulation controls disabled with tooltip explaining server calculation requirement. | Auto-revalidates on reconnect. |
| **Reduced Motion** | Instant tab/drawer visibility, zero ConfidenceBand elastic animations, static KM line drawing (no SVG stroke-dashoffset sweep). | Honors `prefers-reduced-motion`. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `H` | Scroll/focus Hypothesis Board | Outside inputs |
| `P` | Scroll/focus Predictions & ConfidenceBands | Outside inputs |
| `T` | Scroll/focus Next Best Test panel | Outside inputs |
| `W` | Open **What-If / Tune** simulation panel (Doc 14) | Outside inputs |
| `←` / `→` | Step focus across Hypothesis cards | Hypothesis Board |
| `Enter` / `Space` | Inspect focused Hypothesis or open falsifier popover | Card focused |
| `D` | Toggle `Data Table` view on focused `ChartFrame` | Chart focused |
| `R` | Stage selected block as draft in Reports Composer | Block focused |
| `Escape` | Close Context Drawer / Popover / Tune panel | Page global |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Uncertainty Read-Aloud Contract:** `<ConfidenceBand />` exposes `role="group"` with complete accessible name, e.g., `"Recurrence risk 36.0 percent, interval 27.5 to 43.0 percent, inferred using penetrance 0.72 and age adjustment"`.
2. **No Bare Color Status:** Hypotheses pair symbols (`●`, `◑`, `✕`) + uppercase status word (`COMPATIBLE`, `STRAINED`, `IMPOSSIBLE`) + distinct border styles (solid / warning tint / dashed).
3. **ChartFrame Compliance:** Every KM penetrance curve (`F092`), recurrence bar (`F093`), and lattice chart (`F097`) supplies: concise alt summary, visible **`Data Table`** toggle, axis unit labels (`Years`, `Probability %`), and print-safe monochrome-friendly line styles (solid vs dashed CI).
4. **Contrast:** `UNRESOLVED` amber badge uses `#7C3F00` text on `#FEF6E7` (`7.3:1`); `Impossible` falsifier chips use `#991B1B` on `#FEF2F2` (`7.0:1`); primary blue CTAs `#FFFFFF` on `#1252B8` (`6.4:1`).
5. **Keyboard Trap Prevention:** Tune side panel uses focus trap when modal on `<1024px`, and non-modal landmark region on desktop so clinicians can inspect the pedigree/board while adjusting sliders.

---

## 9. Backend API & Function Registry Mapping

| UI Panel / Component | Backend Function(s) / Route | Role Restrictions |
| :--- | :--- | :--- |
| Hypothesis Board & Falsifiers | `F047` `chromosome_class_gate`, `F048` `ploidy_resolver`, `F050` `moi_falsification_lattice`, `F097` `render_hypothesis_lattice` | `CLINICIAN`, `STUDENT` (hidden in Family mode) |
| Carrier Posteriors & Obligates | `F049` `mendelian_probability_calculator`, `F051` `genotype_peeling`, `F052` `obligate_carrier_finder` | `CLINICIAN`, `STUDENT` |
| Age/Penetrance & Recurrence | `F053` `penetrance_age_conditioner`, `F060` `recurrence_risk_calculator`, `F093` `render_recurrence_chart` | `CLINICIAN`, `STUDENT` (`F093` gated in Family) |
| Special Mechanism Gates | `F054` de novo, `F055` mosaicism, `F056` UPD/imprinting, `F057` mtDNA, `F058` compound het, `F059` CNV homozygosity, `F074` phenocopy | `CLINICIAN`, `STUDENT` |
| Calibration & KM Curve | `F067` `confidence_calibrator`, `F072` `kaplan_meier_penetrance_curve`, `F092` `render_penetrance_curve` | `F072`/`F092` also `RESEARCHER` |
| Next Best Test & Cascade | `F083` `gene_panel_recommender`, `F084` `minimal_discriminating_test`, `F085` `test_gap_report`, `F086` `cascade_testing_plan`, `F087` `surveillance_guideline_lookup` | `F083`/`F086`/`F087` `CLINICIAN` only |
| Uncertainty & Provenance | `F102` `citation_attacher`, `F103` `uncertainty_language_enforcer`, `GET /v1/claims/{id}/provenance` | All roles |
| What-If Trigger | `F089` `scenario_engine` (non-persistent copy; detailed in Doc 14) | `CLINICIAN`, `STUDENT` |

---

## 10. Anti-Patterns (Strictly Forbidden)

1. **NEVER display a bare percentage (e.g., `"36%"`) without a `ConfidenceBand` (bounds + basis + assumptions).**
2. **NEVER hide `IMPOSSIBLE` hypotheses from the board.** Seeing *why* modes were falsified is essential for defensible clinical interpretation.
3. **NEVER suppress the `UNRESOLVED` flag when top-two margin is below threshold** — confident wording on a close call is a patient-safety defect.
4. **NEVER present `F084` Next Best Test or `F087` surveillance guidance as a binding medical order or diagnosis.** Always frame as decision support for a qualified clinician.
5. **NEVER release predictions or probabilities into Family mode automatically** — clinician must explicitly approve blocks in Release Centre (Doc 16).
6. **NEVER confuse `Inferred` (`◐` half-filled blue-white gradient) with `Verified present` (`●` solid blue).**
7. **NEVER allow parameter tweaks in the Prediction card to mutate the Ledger directly.** All counterfactuals route through non-persistent What-If Simulation (Doc 14).
8. **NEVER render Kaplan-Meier curves without confidence ribbons and number-at-risk counts** (or table fallback).
9. **NEVER let LLM prose override deterministic `F050`–`F060` outputs.** Audit pass (`F065`) and uncertainty enforcer (`F103`) govern wording.
10. **NEVER omit the `What Would Change This` strip** on deduction or prediction views.

---

## 11. Special Inheritance Mechanisms Matrix (`F054`–`F059`, `F074`)

To prevent routine Mendelian tunnel vision, the **Context Drawer** and compact status pills beneath the Hypothesis Board surface deterministic checks for all 7 subtle mechanisms:

| Function | Mechanism | Trigger Condition Shown in UI | Clinical Caveat Displayed |
| :--- | :--- | :--- | :--- |
| `F054` | **De novo gate** | Affected child with untested/negative parents | Parent germline mosaicism leaves residual recurrence floor (not `0%`). |
| `F055` | **Mosaicism assessor** | Apparent de novo or somatic allele imbalance | Standard blood panel may miss low-VAF somatic or gonadal mosaicism. |
| `F056` | **UPD / Imprinting** | Parent-of-origin phenotype asymmetry | Chromosome class gate flags known imprinted loci (e.g., 11p15, 15q11). |
| `F057` | **mtDNA heteroplasmy** | Strictly maternal lineage (`P06`) | Variable tissue heteroplasmy widens recurrence severity bounds. |
| `F058` | **Compound-het phase** | Two variants in same recessive gene | Without parental/long-read phasing, *cis* vs *trans* stays `UNRESOLVED`. |
| `F059` | **CNV apparent hom.** | Single-allele apparent homozygosity | Always recommends deletion/duplication assay before declaring `HOM`. |
| `F074` | **Phenocopy assessor** | Affected individual `VERIFIED_ABSENT` (`P11`) | Accounts for background sporadic incidence in general population. |

---

## 12. Sample Visual Spec Contract (`F097` Lattice & `F093` Recurrence Bar)

```text
F093 RECURRENCE BREAKDOWN BAR (Stacked Horizontal + Interval Whiskers):
  Target: Future child of III-1 (using AD leading hypothesis, λ = 0.72)

  [■■■■■■■■■■■■■■■■■■ 36.0% ■■■■■■■■■■][▓▓▓▓▓ 14.0% ▓▓▓▓▓][░░░░░░░░░░░░░░ 50.0% ░░░░░░░░░░░░░░]
   ├───────── Affected carrier ───────┤├ Unaffected carr. ┤├──────── Non-carrier ─────────────┤
              [27.5% – 43.0%]             [7.0% – 22.5%]               (fixed 50% meiosis)

  Assumptions:  • Parental genotype: III-1 ● HET (EV-011, T1)    • Penetrance λ: 0.72 (0.55–0.86)
                • Partner status: ◌/// Unassayed (assumed WT)    • Residual de novo/mosaic: noted
```

```json
{
  "run_id": "run_01j8x_risk",
  "ledger_version": 7,
  "decision_margin": 0.14,
  "unresolved": true,
  "hypotheses": [
    {
      "mode": "AD",
      "status": "COMPATIBLE",
      "escape_cost": 0,
      "posterior": { "point": 0.58, "lower": 0.42, "upper": 0.71, "basis": "PENETRANCE_BOUND" },
      "falsifiers": []
    },
    {
      "mode": "DE_NOVO",
      "status": "STRAINED",
      "escape_cost": 1,
      "posterior": { "point": 0.44, "lower": 0.29, "upper": 0.58, "basis": "PENETRANCE_BOUND" },
      "falsifiers": [{ "rule_code": "F054_PARENT_UNTESTED", "severity": "SOFT", "label": "II-3 untested" }]
    }
  ]
}
```

### 12.1 Mobile & Tablet Reflow (`<1024px`)
- Horizontal Hypothesis Board becomes a horizontally snap-scrolling card strip (`scroll-snap-type: x mandatory`) with subtle peek of the adjacent card and pagination dots (`AD · De Novo · AR · X-Linked`).
- Predictions and Next Best Test stack cleanly vertically: `UNRESOLVED Banner → Hypotheses → Next Best Test → Predictions & KM Curve → What Would Change This`.
- Every `ChartFrame` keeps full touch-zoom or accessible numeric `Data Table` toggle.

### 12.2 QA & Clinical Safety Acceptance Checklist
- [ ] Zero bare percentages appear anywhere on `/care/families/:id/risk` (every % uses `<ConfidenceBand />`).
- [ ] `UNRESOLVED` banner renders whenever `margin_vs_runner_up < 0.25` and cannot be dismissed.
- [ ] `IMPOSSIBLE` hypotheses remain visible with clickable falsifier chips pointing to verified evidence.
- [ ] Every Next Best Test row specifies *which two modes it separates*, *information gain (bits)*, and *assay limitations*.
- [ ] `Add to Report` stages blocks strictly as `CLINICAL_ONLY` (never auto-releases to Family mode).
- [ ] Degraded mode (`MODEL_MODE` unavailable) keeps exact deterministic math live via `F101`.

### 12.3 Component Hierarchy (React / Next.js Reference)
```text
<RiskAndTestsPage>
  ├── <UnresolvedMarginBanner margin={0.14} threshold={0.25} />
  ├── <HypothesisBoardGrid>
  │     └── <HypothesisCard /> × N  (with <FalsifierChip /> + <ProvenancePopover />)
  ├── <PredictionsBentoPanel>
  │     ├── <RecurrenceStackedBarChartFrame />  (F093 + Data Table toggle)
  │     ├── <CarrierPosteriorTable />           (F051–F053 + Obligate badges)
  │     └── <PenetranceKmChartFrame />          (F072/F092 + 95% CI ribbon)
  ├── <NextBestTestPanel />                     (F084–F087 + Add to Report)
  ├── <WhatWouldChangeStrip />                  (1-click Simulate -> Doc 14)
  └── <SpecialMechanismsDrawer />               (F054–F059, F074)
```

---

*Next specification: [14_what_if_simulation_and_tune_panel.md](./14_what_if_simulation_and_tune_panel.md)*
