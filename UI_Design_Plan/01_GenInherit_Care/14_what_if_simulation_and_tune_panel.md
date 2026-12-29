# 14 — What-If Simulation & Tune Panel

```text
==============================================================================================================
 DOCUMENT : 14_what_if_simulation_and_tune_panel.md
 PORTAL   : GenInherit Care (Clinician Mode — Drawer/Overlay + /care/families/:id/risk?scenario=open)
 IDEOLOGY : "The Case Room" — stress-test assumptions on a non-persistent sandbox copy, zero record mutation.
 THEME    : Calm clinical-grade blue & white | Simulation Accent: Teal-Blue Striped Frame (#0D9488 / #1252B8)
 BACKEND  : F089 scenario_engine | F050 lattice | F051 peeling | F053 penetrance | F060 recurrence
            Intent T12 | Note: Parameter sweeps (grid API) noted as Phase-3+ backend extension
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Safety Guarantee

The **What-If Simulation & Tune Panel** brings the assistant's **`Tune`** verb directly into Care workflows. Before ordering an invasive test or counseling a family about recurrence risk, clinicians naturally ask:

- *"What if the mother (`II-3`) tests negative next week?"*
- *"How much does future-child risk move if penetrance is `0.50` instead of `0.85`?"*
- *"Does our leading AD conclusion survive if `II-1` and `II-2` share a consanguineous loop?"*
- *"What happens if the proband's sibling is re-evaluated as affected at age 18?"*

### 1.1 The Non-Persistent Sandbox Guarantee (Visual Safety Contract)
The single greatest UX risk of a clinical simulator is **mode confusion** — a clinician accidentally believing a simulated "tested negative" toggle updated the real chart, or reading a screenshot later without knowing it was hypothetical. Therefore, the UI enforces **four unmistakable simulation signifiers**:

1. **Persistent Diagonal Striped Top Banner:** Full-width teal-amber hairline banner anchored whenever ≥1 parameter differs from `baseline v7`:
   `🧪 SIMULATION MODE — Non-persistent copy of v7 (2 overrides active). Real ledger is UNCHANGED.`
2. **Dashed Border Framing:** Simulated cards, delta badges, and modified pedigree nodes wear a crisp `1.5px dashed #0D9488` outline (`#F0FDFA` soft tint), visually distinct from solid blue verified records.
3. **Side-by-Side Before → After Diff:** Never overwrite baseline numbers in place. Always render `Baseline v7 → Simulated` (e.g., `AD 58% → 94% (+36 pp)`).
4. **Zero-Save-to-Ledger Control:** No "Commit Simulation" or "Apply to Record" button exists anywhere in the panel. The only record-changing pathway is explicitly labeled **`Discard Simulation`** or **`Draft Lab Hypothesis Note`** (into Decision Journal, tagged `SIMULATED`).

---

## 2. Entry Points, Layout Modes & Responsive Anatomy

- **Primary Entry Points:**
  1. **`⊞ Tune`** button inside any HypothesisCard, Prediction card, or `What Would Change This` row (Doc 13).
  2. Typing **`/tune`** or `"what if..."` in Case Copilot (Doc 17, Intent `T12`).
  3. Clicking **`Simulate`** inside the Pedigree Studio context drawer for any untested individual.
  4. Keyboard shortcut `W` from Risk & Tests or Pedigree Studio.
- **Presentation Mode:**
  - Desktop (`≥1280px`): Right-docked spring **Tune Panel (`440px` wide)** alongside dimmed live view (Risk & Tests or Pedigree Studio) showing live delta highlights directly on affected cards/nodes.
  - Tablet / Split (`768px–1279px`): Collapsible drawer (`400px`) with Backdrop blur toggle so user can peek at baseline.
  - Full Expanded View: Optional **`⤢ Expand Matrix`** modal for multi-parameter sensitivity sweep visualization.

### 2.1 High-Fidelity ASCII Wireframe — Tune Panel Docked Right

```text
+---------------------------------------------------------------+--------------------------------------------+
| RISK & TESTS (Baseline v7 — live diff overlays active)        | ⊞ WHAT-IF & TUNE PANEL               [⤢][X]|
| ╔═══════════════════════════════════════════════════════════╗ | ╔════════════════════════════════════════╗ |
| ║ 🧪 SIMULATION — Record v7 NOT modified · 2 overrides      ║ | ║ Base: FAM-042 · Ledger v7 · a91f0c     ║ |
| ║ [Compare Baseline]  [Reset All (2)]  [Copy Summary]       ║ | ║ Overrides: 2 active    [Reset All]     ║ |
| ╚═══════════════════════════════════════════════════════════╝ | ╚════════════════════════════════════════╝ |
|                                                               |                                            |
| HYPOTHESIS BOARD (Before → After)                             | 1. QUICK SCENARIO PRESETS                  |
| +- [AD · COMPATIBLE] ---------------------------------------+ | [Mother ○ WT] [Mother ● HET] [No Pen.]     |
| | Baseline v7 : ◐ 58%  [42–71%]                             | | [Add Consang.] [Flip Onset Age]            |
| | Simulated   : ◐ 94%  [86–98%]   ▲ +36 pp  (RESOLVED!)     | |                                            |
| +-----------------------------------------------------------+ | 2. RELATIVE STATUS OVERRIDES (Copy Only)   |
| +- [De Novo · IMPOSSIBLE (was STRAINED)] -------------------+ | ◌/// II-3 (Mother) · [Reset]               |
| | Baseline v7 : ◑ 44%  [29–58%]                             | |  ( )Baseline (●)HET  ( )WT  ( )Unknown     |
| | Simulated   : ✕  0%  Falsifier: [II-3 carrier]            | |  Phenotype: [Unaffected v]  Age: [48 y]    |
| +-----------------------------------------------------------+ |                                            |
|                                                               | ◌/// II-2 (Maternal Uncle)                 |
| RECURRENCE RISK (III-1 Future Child)                          |  (●)Baseline ( )HET  ( )WT  ( )Unknown     |
|  Baseline  : ◐ 36.0% [27.5–43.0%]                             |  [+ Add another relative override...]        |
|  Simulated : ◐ 42.5% [37.0–47.5%]   ▲ +6.5 pp                 |                                            |
|                                                               | 3. ASSUMPTION SLIDERS                      |
| MINI SENSITIVITY RIBBON (Penetrance 0.30 → 1.00)              | Penetrance (λ)               0.85 [was .72]|
|  Risk %                                                       | 0.30 ├─────────────────●────┤ 1.00         |
|   50% |                                ╭──────● (0.85)        | Consanguinity loop (F)              0.0000 |
|   35% |                   ╭────○───────╯ (base 0.72)          | [ ] Assume F = 0.0625 (1st-cousin loop)    |
|   20% |      ╭────────────╯                                   | Phenocopy baseline rate              0.010 |
|    5% |──────╯                                                | 0.00 ├─●────────────────────┤ 0.10         |
|       0.3   0.45   0.6   0.72  0.85   1.0  (λ)                |                                            |
|  Tipping point: AD flips below De Novo if λ < 0.38            | [⟳ Auto-run: ON]  [Run F089 Snapshot]      |
|                                                               | ------------------------------------------ |
|  [Add Simulation Snapshot to Notes] [Ask Copilot /tune]       | Compute: 42ms · Non-persistent Copy #S-19  |
+---------------------------------------------------------------+--------------------------------------------+
```

### 2.2 Expanded Multi-Parameter Sensitivity Sweep (Future-Ready UI Contract)

```text
+------------------------------------------------------------------------------------------------------------+
| ⊞ SENSITIVITY SWEEP MATRIX (Penetrance λ × II-3 Prior Status)           [⚠ Sweep Preview · Non-Persistent] |
+------------------------------------------------------------------------------------------------------------+
| Leading Mode & Recurrence Risk across grid (capped ≤ 25 evaluations, runtime ≤ 3s):                        |
|                                                                                                            |
|  Penetrance λ │  II-3 = Untested (◌)  │  II-3 = Tested ○ WT    │  II-3 = Tested ● HET   │  Flip Margin    |
|  ─────────────┼───────────────────────┼────────────────────────┼────────────────────────┼────────────────  |
|   0.30        │  UNRES (AD 41/DN 52)  │  De Novo (78%)         │  AD (89%)  · 15% risk  │  Fragile!       |
|   0.50        │  UNRES (AD 49/DN 46)  │  De Novo (72%)         │  AD (92%)  · 25% risk  │  Fragile!       |
|   0.72 (base) │  UNRES (AD 58/DN 44)  │  De Novo (66%)         │  AD (94%)  · 36% risk  │  Current v7     |
|   0.85 (sim)  │  AD (64%)             │  De Novo (61%)         │  AD (95%)  · 42% risk  │  AD leads       |
|   0.95        │  AD (71%)             │  De Novo (58%)         │  AD (97%)  · 47% risk  │  Strong AD      |
+------------------------------------------------------------------------------------------------------------+
| Legend: Subtle teal tint = AD leads (margin ≥0.25) · Amber tint = UNRESOLVED · Slate = De Novo leads       |
| Note: Multi-cell sweep calls sequential/batched scenario engine (see Phase-3+ backend extension note §9).  |
+------------------------------------------------------------------------------------------------------------+
```

---

## 3. Exact CSS Tokens & Tailwind Styling

### 3.1 Simulation Visual Isolation Styles

```css
/* What-If Simulation & Tune Panel — Distinct from Verified Ledger */
:root {
  --sim-accent: #0D9488;
  --sim-soft:   #F0FDFA;
  --sim-border: rgba(13, 148, 136, 0.45);
  --sim-stripe: repeating-linear-gradient(
    -45deg,
    #F0FDFA,
    #F0FDFA 8px,
    #E6F7F5 8px,
    #E6F7F5 16px
  );
}

.sim-mode-banner {
  background: var(--sim-stripe);
  border: 1px dashed var(--sim-accent);
  border-radius: 10px;
  color: #0F3D39;
  padding: 10px 14px;
}

.sim-card-modified {
  border: 1.5px dashed var(--sim-accent) !important;
  background: linear-gradient(180deg, #FFFFFF 0%, #F7FDFC 100%);
}

.sim-panel-shell {
  background: rgba(255, 255, 255, 0.97);
  backdrop-filter: blur(12px);
  border-left: 1px solid #DCE5F1;
  box-shadow: -10px 0 32px rgba(10, 42, 94, 0.10);
}

.sim-slider-track {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 6px;
  border-radius: 999px;
  background: linear-gradient(90deg, #C9DEFB 0%, #2F7BEA 100%);
  outline: none;
}

.sim-slider-track::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #FFFFFF;
  border: 2.5px solid #0D9488;
  box-shadow: 0 2px 6px rgba(10, 42, 94, 0.18);
  cursor: grab;
}

.sim-slider-track:active::-webkit-slider-thumb {
  cursor: grabbing;
  transform: scale(1.08);
}

.sim-delta-up {
  background: #EBF3FF;
  color: #0A2A5E;
  border: 1px solid #C9DEFB;
  font-variant-numeric: tabular-nums;
}

.sim-delta-down {
  background: #FEF6E7;
  color: #92400E;
  border: 1px solid rgba(217, 119, 6, 0.35);
  font-variant-numeric: tabular-nums;
}

.sim-baseline-marker {
  width: 2px;
  height: 14px;
  background: #4A5A70;
  opacity: 0.7;
}
```

### 3.2 Tailwind Utility Recipes

| Component | Classes |
| :--- | :--- |
| Override Count Pill | `font-mono text-[11px] font-semibold px-2 py-0.5 rounded-full bg-[#0D9488] text-white tabular-nums` |
| Preset Chip | `px-2.5 py-1 rounded-[8px] border border-[#DCE5F1] bg-white hover:border-[#0D9488] hover:bg-[#F0FDFA] text-[12px] font-medium text-[#0F1B2D] transition-colors` |
| Relative Override Card | `bg-[#F8FAFD] border border-[#DCE5F1] rounded-[10px] p-3 space-y-2.5` |
| Active Override Card | `bg-[#F0FDFA] border border-dashed border-[#0D9488] rounded-[10px] p-3 space-y-2.5` |
| Delta Readout Pill | `inline-flex items-center gap-1 px-1.5 py-0.5 rounded font-mono text-[11.5px] font-semibold tabular-nums` |
| Tipping Point Alert | `bg-[#EBF3FF] border border-[#C9DEFB] rounded-[8px] px-3 py-2 text-[12.5px] text-[#0A2A5E]` |
| Reset Link | `text-[12px] font-medium text-[#1252B8] hover:underline focus-visible:outline-2 focus-visible:outline-[#2F7BEA]` |

---

## 4. TypeScript Prop & Data Contracts

```ts
export type SimulatedGenotypeState =
  | 'BASELINE'
  | 'VERIFIED_PRESENT'   // HET / HEMI carrier override
  | 'VERIFIED_ABSENT'    // WT negative override
  | 'STRICT_UNKNOWN';    // Treat existing verified as untested

export interface RelativeOverride {
  individual_id: string;
  pedigree_label: string;
  genotype_override: SimulatedGenotypeState;
  affected_override?: 'AFFECTED' | 'UNAFFECTED' | 'UNKNOWN';
  age_override?: number;
}

export interface AssumptionOverrides {
  penetrance: number;            // 0.05..1.00
  baseline_penetrance: number;
  consanguinity_f: number;       // 0.0000..0.2500
  baseline_consanguinity_f: number;
  phenocopy_rate: number;        // 0.000..0.200
  baseline_phenocopy_rate: number;
  assumed_assay_sensitivity: number; // 0.50..1.00 (models hidden CNV risk)
}

export interface ScenarioInputPayload {
  family_id: string;
  base_ledger_version: number;
  relative_overrides: RelativeOverride[];
  assumptions: AssumptionOverrides;
  locus_id?: string;
}

export interface ScenarioDeltaResult {
  scenario_id: string;           // ephemeral ID e.g. "SIM-19"
  base_version: number;
  computed_in_ms: number;
  persistent: false;             // literal false — compile-time safety contract
  hypothesis_diffs: Array<{
    mode: string;
    baseline_status: 'COMPATIBLE' | 'STRAINED' | 'IMPOSSIBLE';
    sim_status: 'COMPATIBLE' | 'STRAINED' | 'IMPOSSIBLE';
    baseline_prob: number;
    sim_prob: number;
    delta_pp: number;
    flipped: boolean;
    newly_falsified_by?: string[];
  }>;
  recurrence_diff: {
    target_label: string;
    baseline_point: number;
    baseline_bounds: [number, number];
    sim_point: number;
    sim_bounds: [number, number];
    delta_pp: number;
  };
  tipping_point_summary?: string;
  resolved_status_changed: boolean;
  baseline_unresolved: boolean;
  sim_unresolved: boolean;
}

export interface SensitivityPoint {
  param_value: number;
  leading_mode: string;
  margin: number;
  unresolved: boolean;
  recurrence_point: number;
}

export interface TunePanelProps {
  isOpen: boolean;
  familyId: string;
  ledgerVersion: number;
  availableRelatives: Array<{ id: string; label: string; current_state: string; age?: number }>;
  baselineAssumptions: AssumptionOverrides;
  initialPreset?: { targetId?: string; state?: SimulatedGenotypeState };
  onClose: () => void;
  onScenarioResult: (result: ScenarioDeltaResult | null) => void;
  onCopyToDecisionJournal: (summaryMarkdown: string) => void;
  onAskCopilotTune: (prompt: string) => void;
}
```

---

## 5. Interaction Flows

### 5.1 Live Debounced Slider Re-computation
1. Clinician drags **Penetrance (λ)** slider from `0.72` → `0.85`.
2. Track shows subtle tick notch marking baseline `0.72` so user never loses original anchor.
3. While dragging, numeric readout updates at 60fps (`tabular-nums`); backend `scenario_engine` (`F089`) call debounces at **`180ms`** (with `AbortController` canceling stale in-flight requests).
4. Once returned, modified `HypothesisCard` and `Recurrence` cards cross-fade dashed `#0D9488` border overlays and flash a subtle delta pill (`▲ +6.5 pp`, no distracting bounce).
5. If user flips **`Auto-run`** off (for slow connections or multi-relative setup), an explicit **`Run Simulation Snapshot`** primary button queues edits cleanly.

### 5.2 Quick Scenario Presets
Presets accelerate standard genetic counseling checks without manual clicking:
- **Mother Tested Negative (`○ WT`)** / **Mother Tested Carrier (`● HET`)** — targets maternal relative from `P12` testing gap.
- **Assume Incomplete Penetrance (`λ = 0.50`)** — checks fragility of skipped-generation conclusions (`P02`).
- **Assume Consanguinity (`F = 0.0625`)** — checks autosomal recessive uplift (`F028`, `P05`).
- **Treat Existing Weak Lab (`T3`) as Unknown** — tests sensitivity to anecdotal or low-tier evidence.

### 5.3 Copying & Annotating a Simulation Safely
When clinician clicks **`Copy Summary`** or **`Add Simulation Snapshot to Notes`**:
- Output text is automatically watermarked at the top:
  `[SIMULATION — Non-persistent copy of FAM-042 v7 · Overrides: II-3=HET, λ=0.85 · Real ledger unchanged]`
- Prevents accidental copy-pasting of hypothetical numbers into external EHR notes without clear provenance.

### 5.4 Closing With Active Overrides
If clinician clicks `X` or hits `Escape` while overrides are active, a lightweight non-scary confirmation toast/popover offers:
- **`Keep Highlights Open (Minimize)`** (keeps Simulation banner visible on canvas)
- **`Discard & Return to Baseline v7`** (clears all overrides instantly)

---

## 6. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Idle (0 Overrides)** | Clean calm state: *"Adjust any relative's status or assumption slider below to stress-test `v7` on a scratch copy."* Banner reads `No active overrides — showing Baseline v7`. | Click any Quick Preset chip. |
| **Computing (`F089`)** | Subtle `2px` indeterminate teal progress bar directly under Tune Panel header; previous simulated values remain visible at `70%` opacity with `"Updating…"` micro-label. | Never blanks numbers mid-drag. |
| **Empty (No Untested Relatives)** | Relative override section shows: *"All documented relatives have verified results; use assumption sliders (penetrance, phenocopy, consanguinity) below."* | Focus shifts to sliders. |
| **Error (Grid Cap / RFC 9457)** | `E_TIMEOUT` / `E_BUDGET` / `E_TIER1`: displays calm amber box *"Simulation exceeded runtime cap (3s). Reduce grid density or disable extra overrides."* | **`Revert last change`** button |
| **Base Version Advanced** | If real ledger commits `v8` while simulating on `v7`: banner turns amber — *"Real ledger updated to v8. This simulation is still branched from v7."* | **`Re-base onto v8`** or **`Keep v7`** |
| **Offline** | Slider controls disabled with crisp caption: *"What-if recalculation requires backend engine (`F089`). Reconnect to simulate."* Existing cached scenario summary remains readable. | Auto-enables when online. |
| **Reduced Motion** | Instant border swap (zero pulse/glow on dashed frame), instant drawer open/close, instant delta readout change. | Honors `prefers-reduced-motion`. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `W` | Open / toggle **What-If & Tune** panel | Care workspace |
| `ArrowLeft` / `ArrowRight` | Adjust focused slider by `±0.01` (`Shift` = `±0.05`) | Slider focused |
| `Home` / `End` | Jump focused slider to min / max | Slider focused |
| `Alt+R` | Reset focused parameter to baseline value | Panel focused |
| `Alt+Shift+R` | Reset **all** overrides to Baseline `vN` | Panel focused |
| `Enter` | Run simulation snapshot (when Auto-run is OFF) | Panel focused |
| `M` | Toggle expanded **Sensitivity Sweep Matrix** | Panel open |
| `Escape` | Minimize or prompt discard if overrides active | Panel focused |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Accessible Sliders:** Native `<input type="range">` with linked `<label>`, `aria-valuemin`, `aria-valuemax`, `aria-valuenow`, and dynamic `aria-valuetext="0.85 penetrance, up from baseline 0.72"`.
2. **Mode Announcement:** Entering or exiting Simulation Mode announces once via `aria-live="polite"`: *"Simulation mode active. Overrides affect only a temporary copy of version 7."*
3. **Non-Color Simulation Cue:** Simulation uses **diagonal striped banner** + **dashed border** + explicit `SIMULATED` text badge alongside teal `#0D9488` accent.
4. **Contrast:** `#0F3D39` banner ink on `#F0FDFA` (`11.4:1`); `#92400E` delta-down ink on `#FEF6E7` (`6.7:1`); reset button `#1252B8` on `#FFFFFF` (`6.4:1`).
5. **High-Precision Alternative Input:** Every range slider pairs with an inline editable numeric spinbox (`12px JetBrains Mono`, `tabular-nums`) for motor accessibility and exact clinical entry.

---

## 9. Backend API & Function Registry Mapping

| Feature | Endpoint / Function | Implementation Notes |
| :--- | :--- | :--- |
| Single Counterfactual Scenario | `F089` `scenario_engine` (invoked via Run intent `T12`: `POST /v1/conversations/{id}/runs`) | Non-persistent copy of ledger; returns before/after diffs |
| Re-evaluating Hypotheses | `F050` `moi_falsification_lattice` | Runs deterministically inside scenario branch |
| Re-evaluating Posteriors | `F051` `genotype_peeling`, `F053` `penetrance_age_conditioner` | Updates carrier odds for untested relatives |
| Re-evaluating Recurrence | `F060` `recurrence_risk_calculator`, `F093` `render_recurrence_chart` | Updates child recurrence & bounds |
| Consanguinity Override | `F028` `compute_inbreeding` | Recomputes loop impact |
| Parameter Sweep / Grid Matrix | **Backend Extension Required** (per UX Plan §12 item #2) | Capped grid size (`≤25` points) & runtime budget (`≤3s`); UI gracefully shows preview notice until enabled |
| Fixed Calculation Alternative | Doc 17 Calculation Cards | Standalone formula calculators (no free-form Python) |

---

## 10. Anti-Patterns (Strictly Forbidden)

1. **NEVER provide a "Save Simulation to Ledger" or "Overwrite Record" button.** Real records evolve exclusively through verified Ingestion commits (Doc 15).
2. **NEVER hide baseline values once a slider moves.** Always show `Baseline → Simulated` side-by-side so clinicians grasp magnitude of change.
3. **NEVER allow a screenshot of Simulation Mode to look identical to the live verified chart.** Striped banner + dashed border + `SIMULATION` watermark prevent dangerous downstream misreading.
4. **NEVER auto-release simulated scenarios to Family mode.** Only clinician-verified, released blocks enter the family portal.
5. **NEVER trigger un-debounced API calls on every mousemove pixel.** Always debounce (`180ms`) and cancel superseded requests via `AbortController`.
6. **NEVER allow unbounded parameter sweeps that exhaust server budget.** Enforce hard grid caps and clear `E_BUDGET` fallback messaging.
7. **NEVER drop the baseline tick notch from sliders.** Users must always see where `v7` lives.
8. **NEVER permit `T3` anecdotal ghost edits to silently flip `VERIFIED_PRESENT` without labeling the override tier.**
9. **NEVER hide the `"Tipping point"` caution** when a small penetrance shift flips the leading hypothesis (ties directly to `P14` fragile inference).
10. **NEVER use red `#DC2626` for ordinary simulation deltas** — reserve red for hard biological errors or system failures.

---

## 11. Concurrency, Debounce & Race-Condition Sequence Diagram

When a clinician drags a penetrance slider smoothly or clicks two presets rapidly, stale responses **must never** overwrite newer slider positions:

```text
User Action (Slider λ)     Tune Panel State         AbortController          Backend (F089)
──────────────────────     ────────────────         ───────────────          ──────────────
drag λ: 0.72 → 0.78        setLocal(0.78)
  (wait 180ms debounce)    ...
drag λ: 0.78 → 0.85        setLocal(0.85)           timer reset (180ms)
  (180ms idle)             setComputing(true)       create controller #1 ──► POST /runs (T12, λ=0.85)
drag λ: 0.85 → 0.90        setLocal(0.90)           ABORT controller #1!
  (180ms idle)                                      create controller #2 ──► POST /runs (T12, λ=0.90)
                                                                         ◄── 200 (req #2, 42ms)
                           verify seq === latest
                           apply ScenarioDelta #2
                           setComputing(false)
```

### 11.1 Simulation State Machine

```text
  [BASELINE_CLEAN] ──(edit override / preset)──► [SIM_DIRTY_DEBOUNCING]
         ▲                                                │
   (Reset All / Discard)                            (180ms timer)
         │                                                ▼
  [SIM_ACTIVE_DIFF] ◄────(200 ScenarioDelta)──── [SIM_COMPUTING]
         │                                                │
  (Ledger -> v8)                                    (timeout/error)
         ▼                                                ▼
  [SIM_STALE_BASE]                               [SIM_ERROR_KEEP_LAST]
```

### 11.2 Edge-Case Behavior Matrix

| Edge Case | Deterministic UI Handling |
| :--- | :--- |
| User sets **both** `II-3 = HET` AND `II-2 = WT` creating impossible Mendelian trio | Displays calm amber banner inside Tune Panel: *"These hypothetical overrides contradict standard Mendelian transmission — `AD` & `AR` both falsified; consider de novo/mosaicism/sample swap (`F054`/`F055`)."* |
| User sets `Age Override < Onset Age` on already affected individual | Inline validation prevents impossible biological age (`R2` guard mirrors Doc 15). |
| User navigates away from Risk to Pedigree while Simulation active | Persistent minimized teal pill stays visible at top right: **`🧪 Sim active (2 overrides) · [Re-open] [Discard]`** so mode confusion never leaks across tabs. |
| User attempts **`Export FHIR`** during Simulation Mode | Export menu explicitly locks FHIR bundle export with tooltip: *"FHIR exports require committed Ledger records — discard Simulation or save summary as note."* |
| Clipboard copy (`Copy Summary`) | Prepends mandatory watermark header (see §11.3 below). |

### 11.3 Exact Clipboard Watermark Template

```text
[GENINHERIT SIMULATION — NON-PERSISTENT COPY]
Base Record : FAM-042 · Ledger v7 (hash a91f0c) · REAL RECORD UNCHANGED
Overrides   : II-3 = VERIFIED_PRESENT (HET); Penetrance λ = 0.85 (base 0.72)
Result Diff : AD 58% -> 94% (+36 pp, RESOLVED) | Recurrence 36.0% -> 42.5% (+6.5 pp)
Caveat      : Hypothetical scenario only; do not copy into chart as verified test result.
```

### 11.4 Mobile & Tablet Adaptation (`<1024px`)
- Tune Panel opens as a full-height slide-over sheet (`92vw`, max `440px`) with a sticky **`🧪 SIM ACTIVE`** mini header bar and segmented **`Controls | Diff Results`** toggle so sliders and delta cards are both effortlessly readable without horizontal scrolling.

### 11.5 QA & Safety Acceptance Checklist
- [ ] Zero "Commit / Save to Ledger" controls exist inside the Tune Panel.
- [ ] Every simulated card displays **both** `Baseline vN` and `Simulated` values side by side.
- [ ] Diagonal striped banner + dashed teal border remain unmistakable in grayscale printouts.
- [ ] Dragging slider rapidly cancels in-flight stale requests cleanly (no out-of-order flicker).
- [ ] Numeric spinbox paired beside every range slider supports exact typing (`0.72`, `0.0625`).
- [ ] Closing panel with active overrides prompts **Minimize vs Discard** cleanly.
- [ ] Clipboard copy always embeds `[SIMULATION — NON-PERSISTENT COPY]` watermark.

---

*Next specification: [15_ingestion_wizard_validation_and_review_queue.md](./15_ingestion_wizard_validation_and_review_queue.md)*
