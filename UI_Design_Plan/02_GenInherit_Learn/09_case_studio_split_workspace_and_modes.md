# GenInherit Learn — 09. Case Studio: Split Workspace, Modes & Clue Tokens

```text
================================================================================
 DOCUMENT   : 09_case_studio_split_workspace_and_modes.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/cases/:caseId (flagship learning workspace!)
 DATA SCOPE : SYNTHETIC DATA ONLY (immutable synthetic ledger)
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Commit to a hypothesis and confidence BEFORE seeing the engine.
               Reveal hidden family facts deliberately using Clue Tokens."
================================================================================
```

## 1. Workspace Concept — "The Split Dojo Studio"

Case Studio is the **heart of GenInherit Learn**: a calm, distraction-free
split workspace placing an interactive **Pedigree Canvas** on the left (52%
default, resizable `38%–68%`) and the structured **5-Step Reasoning Worksheet**
on the right (48%).

### 1.1 Three Learning Modes (Top Segmented Switch)

| Mode | Purpose | Hints | Clue Tokens | Confidence Gate | Graded? |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`Explore`** | Free sandbox inquiry; inspect all clues & ask Socratic Tutor freely | Unlimited (no token cost) | All revealed free | Optional | No |
| **`Predict-then-Reveal`** *(Default)* | Core dojo loop: commit prediction + confidence *before* engine trace reveals | Hint Ladder (1–3, uses Hint Budget) | Limited starting budget (e.g., 3 tokens to test hidden relatives) | **Required** before check | Yes (updates mastery & calibration) |
| **`Exam`** | Simulation of formal assessment / Mastery Check | **Locked (0 hints)** | Fixed clinical packet (no extra buys) | **Required** (locked on submit) | Yes (high weight) |

> **Mid-session mode switch rule:** Switching from `Predict-then-Reveal` ->
> `Explore` shows a gentle confirm (*"Switching to Explore unlocks all clues
> and skips grading for this attempt"*). Switching `Explore` -> `Exam` resets
> the case cleanly to a fresh variant so answers cannot be previewed.

---

## 2. ASCII Wireframes

### 2.1 Full Split Workspace (`Predict-then-Reveal` Mode, Desktop `>= 1280px`)

```text
+--------------------------------------------------------------------------------------------+
| <- Cases | SYN-014 "Silent Branch"  [SYNTHETIC] | Mode: [Explore | ● Predict | Exam]       |
|          | Clue tokens: [◆ ◆ ◇  2/3]            | [Hints: ●●○ 2/3]  [Reset]  [Save draft]  |
+------------------------------------------------+--+----------------------------------------+
| PEDIGREE CANVAS (Resizable 52%)                |::| REASONING WORKSHEET (48%)              |
| Overlay: [Evidence●] [Clues?] [Ghost: hide]    |::| Autosaved 18:22 · Ledger v3            |
| Zoom: [- 100% +] [Fit] [Legend ?]              |::|                                        |
|                                                |::| [1] WHICH LOCUS CLASS?                 |
|             (I-1 ●)====[]====(I-2 ◌///)        |::|     [ X non-PAR        v ]  [?]        |
|                     |                          |::|                                        |
|         +-----------+-----------+              |::| [2] WHICH MODES REMAIN COMPATIBLE?     |
|         |           |           |              |::|     [x] AD   [ ] AR   [x] XLD  [ ] XLR |
|      [II-1 ●]*   (II-2 ◌///)  [II-3 🔒]        |::|     [ ] Y-linked  [ ] Mitochondrial    |
|      (proband)    (untested)  [Reveal: 1 ◆]    |::|                                        |
|                                                |::| [3] RULE OUT WITH A FALSIFIER          |
|  * Click any person to inspect or reveal.      |::|     Eliminate: [ AR v ]                |
|  * Selected: II-3 (Hidden assay)               |::|     Drag/pick evidence node:           |
|  +------------------------------------------+  |::|     +--------------------------------+ |
|  | SELECTED: II-3 (Uncle, age 44)           |  |::|     | [ EV: I-1● -> II-1● ]   [x]    | |
|  | Phenotype: Mild symptom (self-reported)  |  |::|     | "Click a node on the pedigree  | |
|  | Assay: [🔒 Hidden in Predict mode]       |  |::|     |  to attach another clue..."    | |
|  |                                          |  |::|     +--------------------------------+ |
|  | [ Test & Reveal Assay (-1 Clue ◆) ]      |  |::|                                        |
|  | Note: Reveal order is part of reasoning! |  |::| [4] BEST EXPLANATION & CONFIDENCE      |
|  +------------------------------------------+  |::|     (o) AD (incomplete penetrance)     |
|                                                |::|     ( ) XLD (maternal carrier)         |
|                                                |::|     Confidence: [65%] ───●──── 50-100% |
|  CertaintyStrip: [● 2 | ◌/// 2 | 🔒 1]         |::|                                        |
|  [ Ask Tutor about II-2 ]  [ Open What-if ]    |::| [5] MINIMUM NEXT TEST TO RESOLVE       |
|                                                |::|     [ Test II-2 (sister)       v ]     |
|                                                |::|     Why? [ Separates AD vs XLD...    ] |
|                                                |::|                                        |
|                                                |::| +------------------------------------+ |
|                                                |::| | [ Check my reasoning ] [Hint 1/3]  | |
|                                                |::| +------------------------------------+ |
+------------------------------------------------+--+----------------------------------------+
```

### 2.2 Hidden Clue-Token Node Reveal Animation (Before -> After)

```text
BEFORE (Locked clue node on Pedigree):
  + . . . . +
  : [🔒] 1◆ :   <- Soft cyan dotted ring + small amber lock chip
  :  II-3   :
  + . . . . +
  Click -> Popover: "Test II-3's genotype assay? Costs 1 Clue Token (2 left).
  Tip: Good clinicians test the relative who separates the MOST hypotheses."
  [ Reveal II-3 (-1 ◆) ]   [ Cancel ]

AFTER REVEAL (Smooth 380ms flip + ink bloom -> epistemic state appears!):
  +---------+
  |   ███   |   <- Verified Present ● (or Verified Absent ○ / Unknown ◌///)
  |  II-3   |      with provenance drawer: "Tier 1 Panel · het c.841G>A"
  +---------+      + tiny note: "Added to worksheet evidence picker!"
```

### 2.3 Exam Mode Visual Shift (Quiet Focused Framing)

- Top bar switches subtle accent hairline from `#0EA5E9` to calm slate-cobalt `#0A2A5E`.
- `Hint Ladder` button replaced by locked pill: `[ 🔒 Exam · No hints ]`.
- Socratic Tutor dock collapses into read-only **Glossary lookup only** (`"Coaching disabled during Exam mode"`).
- Optional soft elapsed counter (non-threatening, hidable via `"Hide clock"`).

### 2.4 Tablet & Mobile Segmented View (`< 1024px`)

```text
+------------------------------------+
| [ (o) Pedigree  |  Worksheet (3/5) ] | <- Sticky segmented switch
+------------------------------------+
| Full-height active pane            |
| (Selecting evidence bounces neatly |
|  with chip confirmation toast!)    |
+------------------------------------+
| [ Check my reasoning ]   [Hint 1]  | <- Sticky bottom action bar
+------------------------------------+
```

---

## 3. Exact CSS / Tailwind Specs

```css
/* styles/case-studio.css */
.studio-split {
  display: grid;
  grid-template-columns: var(--split-left, 52%) 8px minmax(340px, 1fr);
  height: calc(100vh - 56px - 52px); /* topbar + studio subbar */
  background: #F2F7FE;
  overflow: hidden;
}

.studio-resizer {
  background: transparent;
  cursor: col-resize;
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
}
.studio-resizer::before {
  content: '';
  width: 2px;
  height: 44px;
  border-radius: 9999px;
  background: #B9CBE3;
  transition: background 140ms ease, height 140ms ease;
}
.studio-resizer:hover::before,
.studio-resizer:focus-visible::before {
  background: #0EA5E9;
  height: 72px;
}

.pedigree-stage {
  position: relative;
  background-color: #FFFFFF;
  background-image:
    linear-gradient(to right, #F2F7FE 1px, transparent 1px),
    linear-gradient(to bottom, #F2F7FE 1px, transparent 1px);
  background-size: 28px 28px;
  overflow: hidden;
  border-inline-end: 1px solid var(--line);
}

.worksheet-pane {
  overflow-y: auto;
  padding: 20px 24px 96px;
  background: #F6FAFF;
  overscroll-behavior: contain;
}

.worksheet-step-card {
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: 12px;
  padding: 16px 18px;
  transition: border-color 160ms ease, box-shadow 160ms ease;
}
.worksheet-step-card[data-active="true"] {
  border-color: #0B6B9E;
  box-shadow: 0 0 0 3px #E8F6FD;
}
.worksheet-step-card[data-verdict="right"] {
  border-color: #0D9488;
  background: #F0FDFA;
}
.worksheet-step-card[data-verdict="unsupported"] {
  border-color: #D97706;
  background: #FFFBEB;
}

/* Clue Token Reveal Transition */
@keyframes clueRevealPop {
  0%   { transform: scale(0.88); opacity: 0.4; }
  65%  { transform: scale(1.06); opacity: 1; }
  100% { transform: scale(1);    opacity: 1; }
}
.node-clue-revealed {
  animation: clueRevealPop 380ms var(--ease-emphasized) 1;
}

/* Mode Segmented Switch */
.mode-switch {
  display: inline-flex;
  padding: 3px;
  border-radius: 10px;
  background: #E8F6FD;
  border: 1px solid #BAE6FD;
}
.mode-switch button[aria-pressed="true"] {
  background: #FFFFFF;
  color: #0B6B9E;
  font-weight: 600;
  box-shadow: 0 1px 3px rgba(10, 42, 94, 0.12);
}

@media (prefers-reduced-motion: reduce) {
  .node-clue-revealed { animation: none; }
}
```

---

## 4. TypeScript Props & Data Contracts

```ts
// types/case-studio.ts
import type { CertaintyCounts, EpistemicState } from './epistemic';

export type StudioMode = 'explore' | 'predict' | 'exam';
export type LocusClass = 'autosomal' | 'x_non_par' | 'y_non_par' | 'par' | 'mitochondrial';
export type InheritanceMode = 'AD' | 'AR' | 'XLD' | 'XLR' | 'YL' | 'MT' | 'DE_NOVO';

export interface StudioPedigreeNode {
  id: string;                      // e.g. "II-3"
  generation: number;
  sex: 'male' | 'female' | 'unknown';
  ageYears?: number;
  isProband?: boolean;
  isGhost?: boolean;
  phenotypeStatus: 'affected' | 'unaffected' | 'unknown' | 'mild';
  // Genotype hidden until revealed if isClueLocked === true!
  genotypeState: EpistemicState | 'hidden_clue';
  isClueLocked: boolean;
  clueTokenCost?: number;          // default: 1
  assayLabel?: string;             // returned ONLY once revealed
  assayScope?: string;
  tier?: 1 | 2 | 3;
  x: number;
  y: number;
}

export interface FalsifierDraft {
  id: string;
  ruledOutMode: InheritanceMode;
  evidenceNodeIds: string[];       // e.g. ["I-1", "II-1"]
  evidenceLabel: string;
  studentNote?: string;
}

export interface ReasoningWorksheetDraft {
  caseId: string;
  attemptId: string;
  mode: StudioMode;
  step1LocusClass: LocusClass | null;
  step2CompatibleModes: InheritanceMode[];
  step3Falsifiers: FalsifierDraft[];
  step4BestMode: InheritanceMode | null;
  step4ConfidencePercent: number;  // 50..100
  step5MinimumTestNodeId: string | null;
  step5Rationale: string;
  revealedClueNodeIds: string[];
  updatedAtIso: string;
}

export interface CaseStudioProps {
  caseId: string;
  title: string;
  ledgerVersion: number;
  mode: StudioMode;
  clueTokensRemaining: number;
  clueTokensMax: number;
  hintBudgetRemaining: number;
  nodes: StudioPedigreeNode[];
  edges: Array<{ from: string; to: string; kind: 'partner' | 'parent_child' | 'consang' }>;
  worksheet: ReasoningWorksheetDraft;
  certainty: CertaintyCounts;
  isChecking: boolean;
  checkResultAvailable: boolean;
  onModeChange: (nextMode: StudioMode) => void;
  onRevealClue: (nodeId: string) => Promise<void>;
  onUpdateWorksheet: (patch: Partial<ReasoningWorksheetDraft>) => void;
  onSubmitReasoning: () => Promise<void>;
  onOpenReasoningReplay: () => void;
  onOpenWhatIf: () => void;
}
```

---

## 5. Interaction Flows & State Machine

```text
  [ DRAFTING ]  --(click locked node)-->  [ CONFIRM CLUE (-1 ◆) ] --(POST reveal)--> [ REVEALED ]
       |                                                                                   |
       |  (autosave 1.5s debounce -> IndexedDB + PATCH /draft)                             |
       v                                                                                   |
  [ READY TO SUBMIT ]  (Steps 1, 2, 4 + confidence filled!)  <-----------------------------+
       |
       v  [ Check my reasoning ]
  [ CHECKING ]  (PonderingPanel: "Mapping your step" -> "Checking the lattice")
       |
       v
  [ REVIEWED ]  --> Right pane shifts into Step-by-Step Lattice Feedback (Doc 10!)
                --> Unlocks CTA: [ Reveal the engine's reasoning (Replay) -> ]
                --> Shows Calibration update + Misconception drill if triggered
```

### 5.1 Evidence Picker Linking (Canvas <-> Worksheet Magic)

1. In Worksheet Step 3 (`Rule out with a falsifier`), clicking **`+ Pick from pedigree`** switches the Pedigree Canvas cursor to a gentle sky-cyan crosshair and puts a slim pill at top: `"Click 1 or 2 relatives to cite as falsifier evidence · Esc to cancel."`
2. Clicking `I-1` then `II-1` draws a sleek temporary `#0EA5E9` arc connecting them and attaches `[ EV: I-1● -> II-1● ]` directly inside Step 3.
3. If the learner accidentally tries to cite an **Unknown (`◌///`)** or **Ghost (`⬚`)** node as a hard falsifier, the UI shows a non-blocking coaching whisper: *"Heads up — `II-2` is Unknown (`◌///`). Are you sure it can rule out a mode?"* (Allows submission in `Predict` so the learning moment stays authentic!)

### 5.2 Autosave & Draft Recovery

- Every edit saves locally within `250ms` (`IndexedDB`) and syncs remotely every `1.5s` debounce.
- Returning to an unfinished case restores exact zoom, pan, revealed clues, and worksheet fields with subtle toast: `"Draft restored from 18:22."`

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | UI Behaviour |
| :--- | :--- |
| **Loading** | Split frame renders immediately: faint node-skeleton inside Pedigree Canvas + 5 crisp step skeletons inside Worksheet. |
| **Empty (Fresh Case)** | Steps 1–5 empty with welcoming prompt line `"Start with Step 1: which chromosome class fits this pedigree?"`; Step 3 shows friendly drag/click hint. |
| **Validation Gap (Incomplete Submit)** | Clicking `[ Check my reasoning ]` early highlights missing required steps (`1`, `2`, `4`) with calm amber focus scroll — never silently disabled without telling why! |
| **Error (Clue reveal 500 / Check 500)** | Clue token **not deducted**; clear inline alert + `Request ID` + `[ Retry ]`. |
| **Offline** | Draft editing & local worksheet autosave continue seamlessly; Clue reveal and `Check my reasoning` show `"Reconnect to query the engine"`. |
| **Reduced Motion** | Instant split resize, node clue reveal swaps cleanly with sky-cyan border highlight instead of `clueRevealPop` scale; evidence-pick arc appears static. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `1` – `5` | Focus Worksheet Step 1 through Step 5 (when not typing in text input) |
| `E` | Enter/exit Pedigree Evidence Picker mode |
| `Shift+R` | Reset pedigree zoom to Fit |
| `+` / `-` | Zoom pedigree canvas in / out |
| `Arrow keys` | Navigate between relatives inside Pedigree Canvas |
| `Space` / `Enter` | Inspect selected relative (or open Clue Token confirm if locked) |
| `Ctrl+Enter` | Submit **`Check my reasoning`** |
| `H` | Open Hint Ladder (disabled in Exam mode) |
| `Ctrl+[` / `]` | Resize split pane left / right (`4%` increments) |
| `Alt+1` / `2` / `3` | Switch mode (`Explore` / `Predict` / `Exam`) |

---

## 8. WCAG 2.2 AA Rules

- **Resizable separator (SC 2.1.1 / ARIA `separator`):** The draggable split handle is keyboard-focusable with `role="separator"`, `aria-orientation="vertical"`, `aria-valuenow="52"`, `aria-valuemin="38"`, `aria-valuemax="68"`.
- **Keyboard-operable Evidence Picker:** Never require drag-and-drop! Selecting relatives via Tab + `Enter` attaches evidence chips identically to mouse click (SC 2.5.7 Dragging Movements).
- **Color-independent verdicts:** Right steps show `✓ Supported` (teal), divergent steps show `⚑ Unsupported` (amber), with distinct icons and labels.
- **Clue lock semantics:** Locked node exposes `aria-label="II-3, male uncle, age 44. Hidden assay clue. Costs 1 clue token to reveal."`
- **Minimum touch target:** Mobile pedigree zoom buttons & worksheet checkboxes meet `44x44px` minimum hit area.

---

## 9. Backend API & Function Mapping

| Action | Endpoint / Backend Function | Notes |
| :--- | :--- | :--- |
| Fetch synthetic case workspace | `GET /api/learn/v1/cases/{id}/studio` | Returns `PedigreeSpec` (`F091`) with locked clues stripped server-side! |
| Reveal hidden clue node | `POST /api/learn/v1/attempts/{id}/reveal-clue` | Atomically deducts 1 clue token; returns verified assay + provenance |
| Save worksheet draft | `PATCH /api/learn/v1/attempts/{id}/draft` | Optimistic versioned save |
| Check my reasoning | `POST /api/learn/v1/attempts/{id}/check` | Triggers orchestrator run: `F050` lattice + `F097` falsifiers + `F084–F086` minimum test + `LEARN_STEP_COMPARE` |
| Spend Hint 1–3 | `POST /api/learn/v1/hints/consume` | Blocked in `Exam` mode (`403 E_EXAM_NO_HINTS`) |
| Open What-if clone | `POST /api/learn/v1/whatif/fork` | Forks non-persistent copy for `F089` scenario tuning |

---

## 10. Sample Clue-Reveal API Contract & Worksheet Validation Rules

### 10.1 Reveal Clue Request / Response (`POST /api/learn/v1/attempts/{id}/reveal-clue`)

```json
// Request (with Idempotency-Key header!)
{ "nodeId": "II-3" }

// 200 OK
{
  "nodeId": "II-3",
  "clueTokensRemaining": 1,
  "revealedNode": {
    "id": "II-3",
    "genotypeState": "present",
    "assayLabel": "Tier 1 Targeted Panel · SNV/indel (het c.841G>A)",
    "assayScope": "Coverage 118x; excludes large exon deletions",
    "tier": 1,
    "ledgerVersion": 3
  },
  "addedToEvidencePicker": true,
  "auditNote": "Clue revealed before submission (order #1)."
}
```

### 10.2 Worksheet Step Validation Matrix (Before Submit)

| Step | Required in `Predict` / `Exam`? | Required in `Explore`? | Gentle Validation Message |
| :-: | :-: | :-: | :--- |
| **1. Locus class** | Yes | No | "Pick a locus class (e.g., Autosomal or X non-PAR) to anchor Step 1." |
| **2. Compatible modes** | >= 1 checked | No | "Select at least one inheritance mode still compatible with the pedigree." |
| **3. Falsifiers** | Optional (rewarded!) | No | "Tip: citing 1 falsifier chip boosts your reasoning score by 30%." |
| **4. Best mode + Conf.** | Yes (`50–100%`) | No | "Commit to a best explanation and slide how confident you feel." |
| **5. Minimum test** | Recommended | No | "Optional, but choosing the highest-value next test trains clinical judgment." |

### 10.3 Overlay Switcher Bar Inside Pedigree Canvas

```text
  [ (o) Evidence ]  [ ( ) Locked Clues ]  [ ( ) Phenotype ]  [ Ghost: Hide | Show ]
```
- **Evidence (Default):** Shows epistemic symbols (`●`, `○`, `◌///`, `◐`, `⬚`).
- **Locked Clues:** Softly spotlights remaining `🔒 1◆` purchasable assays so learners quickly spot which relatives still have unrevealed lab results.
- **Phenotype:** Displays age-of-onset labels & mild vs severe clinical tags beneath each symbol (purely synthetic!).
- **Ghost Toggle:** Shows/hides unverified anecdotal hearsay (`⬚`) with reminder pill *"Anecdotes are never Tier 1 proof."*

### 10.4 Pedigree Toolbar Controls & Safe Pan/Zoom Limits

- Zoom bounds: `50%` – `240%`, mouse wheel with `Ctrl` or `+`/`-` buttons (`44px` hit targets).
- `Fit` button computes bounding box with `36px` safe margin inside the left pane so no generation roman numeral (`I`, `II`, `III`) clips against the splitter!
- `Legend ?` opens a compact floating `glass-overlay` cheat sheet showing all 6 epistemic states side-by-side (`Unknown` hatch prominently starred!).

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **No Sending Locked Clue Genotypes in Network Payload:** Students inspecting DevTools should never see hidden `II-3` genotypes before spending a clue token!
2. **No Auto-Filling Worksheet from Socratic Tutor:** Coaching chat may guide and highlight, NEVER silently fill in Step 2 or Step 4 answers for the student.
3. **No Drag-Only Evidence Selection:** Click AND keyboard Tab+Enter must always work alongside optional drag.
4. **No Tiny Cramped Pedigree Canvas:** Never squeeze the pedigree below `38%` width on desktop; collapse Context Drawer instead.
5. **No Disabling Submit Without Explanation:** Always explain which step is missing when learner clicks `[ Check my reasoning ]`.
6. **No Losing Draft on Accidental Refresh:** Dual IndexedDB + server autosave protects every keystroke.
7. **No Revealing Hint 3 in Exam Mode:** Enforced strictly on BOTH server and UI.
8. **No Overriding Unknown (`◌///`) With Solid Lock Visual:** Locked clues (`🔒`) represent *unrevealed* tests available to purchase; `Unknown` (`◌///`) means *nobody in the family was tested*. Use totally distinct badges!
9. **No Destructive Mode Reset Without Confirm:** Switching to `Exam` clears hints/clues — always confirm clearly first.
10. **No Auto-Zoom Jump During Editing:** Keep student's pan/zoom steady when adding falsifier evidence chips.

---

## 12. QA & Verification Checklist

- [ ] Network inspection confirms locked clue node `II-3` carries NO genotype until `POST .../reveal-clue`.
- [ ] Split pane handle resizes smoothly via BOTH mouse drag AND keyboard `ArrowLeft`/`ArrowRight`.
- [ ] Switching mode to `Exam` locks Hint Ladder, disables Tutor coaching, and applies slate-cobalt hairline.
- [ ] Picking an `Unknown (◌///)` node as a falsifier triggers the gentle coaching whisper without blocking submission.
- [ ] Refreshing browser mid-attempt restores exact worksheet draft, revealed clues, and confidence slider value.
- [ ] Mobile `< 1024px` switches cleanly between `Pedigree` and `Worksheet (n/5)` with sticky submit bar.
- [ ] `Fit` zoom frames all generations cleanly with `36px` margin across `1280px` and `1920px` displays.
