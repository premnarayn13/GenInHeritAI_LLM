# GenInherit Learn — 10. Reasoning Replay & Lattice Step Checker

```text
================================================================================
 DOCUMENT   : 10_reasoning_replay_and_lattice_step_checker.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/cases/:caseId/review  (and embedded pane after Check)
 DATA SCOPE : SYNTHETIC DATA ONLY
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Compare every step of YOUR reasoning against the engine's real
               falsification lattice — then watch the deduction replay live!"
================================================================================
```

## 1. Two Interlocking Signatures: Step Checker + Reasoning Replay

Once a student submits **`Check my reasoning`** in Case Studio, the right pane
and bottom timeline transform into Learn's crown-jewel teaching experience:

1. **Lattice Step Checker** — aligns the student's 5 worksheet steps directly
   beside the biology engine's deterministic `F050` lattice output, pinpointing
   the **exact step where reasoning diverged** and tagging any recurring
   misconception (`E-UNK-01`, `E-FALS-03`, etc.).
2. **Reasoning Replay Timeline** — an interactive, scrubbable step-by-step
   player driven by the **real execution trace** (`plan`, `F050`, `F097`,
   `F051–F060`, `F084–F086`). As the playhead advances, the **Pedigree Canvas**
   highlights the exact relatives involved, **Hypothesis Chips** cross out with
   falsifier arcs, and **ConfidenceBand** bars peel into place in real time.

---

## 2. ASCII Wireframes

### 2.1 Post-Check Verdict Banner + Side-by-Side Lattice Step Checker

```text
+------------------------------------------------------------------------------+
|  OUTCOME: 4 / 5 steps aligned · Calibration: ±7% (Well-calibrated ⚖)         |
|  CertaintyStrip: [ ● 3 Observed | ◑ 2 Inferred | ◌/// 2 Unknown ]            |
|  [ ▶ Watch Engine Reasoning Replay ]  [ Tune in What-if ]  [ Save Summary ]  |
+------------------------------------------------------------------------------+
|                                                                              |
|  STEP  | YOUR REASONING                     | ENGINE LATTICE (F050)  | STATE |
|  ------+------------------------------------+------------------------+-------|
|  1.    | Locus class: X non-PAR             | Autosomal              | ⚑ DIV |
|  Locus |                                    | (I-1● -> II-1● male-to |       |
|        |                                    |  male rules out X/Y!)  |       |
|  ------+------------------------------------+------------------------+-------|
|  2.    | Compatible: AD, XLD                | Compatible: AD         | ⚑ PAR |
|  Modes | Ruled out: AR, XLR, YL, MT         | Ruled out: XLD (+4)    |       |
|  ------+------------------------------------+------------------------+-------|
|  3.    | Falsifier: I-1● -> II-1●           | Exact match! Rules out | ✓ OK  |
|  Fals. | (cited correctly!)                 | X-linked transmission  |       |
|  ------+------------------------------------+------------------------+-------|
|  4.    | Best: AD (incomplete penetrance)   | Leading: AD (margin    | ✓ OK  |
|  Best  | Confidence: 65%                    | +0.61 over de novo)    |       |
|  ------+------------------------------------+------------------------+-------|
|  5.    | Min test: Test II-2 (sister)       | Rank #1: Test II-2     | ✓ OK  |
|  Test  |                                    | (Info gain: 0.72 bits) |       |
|                                                                              |
|  +------------------------------------------------------------------------+  |
|  | [⚑] COACHING NOTE · Misconception: Skipped Locus-Elimination Order     |  |
|  | You spotted the exact male-to-male arrow (Step 3 ✓!) but picked X      |  |
|  | non-PAR in Step 1. Remember: father-to-son rules OUT X-linked first.   |  |
|  | [ Practise 2-min drill: Locus vs Arrow ]   [ Why this step? v ]        |  |
|  +------------------------------------------------------------------------+  |
+------------------------------------------------------------------------------+
```

### 2.2 Animated Reasoning Replay Player (Synchronized Pedigree + Hypothesis Strip + Scrubber)

```text
+------------------------------------------------------------------------------+
| [▶/❚❚] [|<] [<]  Step 3 / 6 · "Eliminating impossibilities"  [>] [>|]  [1x v]|
| [●───────●───────◉────────○────────○────────○]  Scrubber (0.0s .. 3.8s)      |
|  1.Input 2.Locus 3.Falsify 4.Peel  5.Rank   6.MinTest                        |
+------------------------------------------------+-----------------------------+
| PEDIGREE CANVAS (SYNCED TO STEP 3!)            | HYPOTHESIS BOARD (F050)     |
|                                                |                             |
|        (I-1 ●)====[]====(I-2 ◌///)             |  AD   [✓ COMPATIBLE]        |
|            \                                   |       margin: leading       |
|             \  <-- pulsing #0EA5E9 arc!        |  AR   [✕ IMPOSSIBLE]        |
|              v     "R-XLD-1 violated"          |       via vertical I->II    |
|          [II-1 ●]*    (II-2 ◌///)              |  XLD  [✕ ELIMINATED STEP 3] |
|                                                |       [EV: I-1● -> II-1●]   |
|  Narration caption (word-group, readable):     |  XLR  [✕ IMPOSSIBLE]        |
|  "Because father I-1 passed the trait to son   |  MT   [✕ IMPOSSIBLE]        |
|   II-1, an X chromosome could not carry it —   |                             |
|   ruling out both XLD and XLR cleanly."        |  [ Why this step? v ]       |
|   [EV: I-1● -> II-1●]  [F050 · R-XLD-1]        |  +1 Compare to my Step 2!   |
+------------------------------------------------+-----------------------------+
|  [ Ask Socratic Tutor about Step 3 ]   [ Open in What-if Lab ]   [ Export ]  |
+------------------------------------------------------------------------------+
```

### 2.3 Replay Step Markers (All 6 Standard Frames)

| Step # | Marker Label | Pondering Word | Pedigree Visual Change | Hypothesis / Metric Change |
| :-: | :--- | :--- | :--- | :--- |
| **1** | `Input` | `Listening` & `Tracing clues` | Illuminates all observed `●`/`○` vs hatched `◌///` | Loads all 6 modes as `pending` |
| **2** | `Locus` | `Weighing hypotheses` | Tags proband chromosome class badge | Highlights testable modes |
| **3** | `Falsify` | `Checking the lattice` | Draws `#0EA5E9` / `#D97706` arc over violating pair | Strikes impossible modes with exact rule ID |
| **4** | `Peel` | `Peeling posteriors` | Fills untested nodes with `◑` inferred prob bars | `ConfidenceBand` sweeps smoothly into bounds |
| **5** | `Rank` | `Eliminating impossibilities` | dims rejected paths; spotlights leading model | Shows margin (`+0.61`) or `UNRESOLVED` flag |
| **6** | `MinTest` | `Polishing explanation` | Pulses highest-information-gain relative (`II-2`) | Shows information-gain bar (`0.72 bits`) |

### 2.4 Divergence Pinpoint Strip (Inline Under Step Checker)

```text
Student path:  [1 ⚑] ---> [2 ⚑] ---> [3 ✓] ---> [4 ✓] ---> [5 ✓]
Engine path :  [1 ●] ---> [2 ●] ---> [3 ●] ---> [4 ●] ---> [5 ●]
                 ^
                 First divergence! Click to jump Replay directly to Step 2.
```

---

## 3. Exact CSS / Tailwind Specs

```css
/* styles/reasoning-replay.css */
.step-check-row {
  display: grid;
  grid-template-columns: 84px 1fr 1fr 96px;
  gap: 14px;
  padding: 14px 16px;
  align-items: start;
  border-bottom: 1px solid var(--line);
  background: var(--surface);
  transition: background 160ms ease;
}
.step-check-row[data-status="aligned"] {
  border-inline-start: 3px solid #0D9488;
}
.step-check-row[data-status="partial"] {
  border-inline-start: 3px solid #0EA5E9;
  background: #F4FAFE;
}
.step-check-row[data-status="diverged"] {
  border-inline-start: 3px solid #D97706;
  background: #FFFBEB;
}
.step-check-row[data-first-divergence="true"] {
  box-shadow: inset 0 0 0 1.5px #D97706;
}

/* Replay Timeline Scrubber */
.replay-scrubber-bar {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 14px 20px;
  background: #FFFFFF;
  border: 1px solid var(--line);
  border-radius: 12px 12px 0 0;
}

.replay-track {
  position: relative;
  height: 6px;
  border-radius: 9999px;
  background: #DCE5F1;
}
.replay-track-fill {
  height: 100%;
  border-radius: 9999px;
  background: linear-gradient(90deg, #0B6B9E 0%, #0EA5E9 100%);
  transition: width 420ms cubic-bezier(0.16, 1, 0.3, 1);
}

.replay-marker {
  width: 14px;
  height: 14px;
  border-radius: 9999px;
  border: 2px solid #FFFFFF;
  background: #B9CBE3;
  cursor: pointer;
  transition: transform 200ms var(--ease-emphasized), background 200ms ease;
}
.replay-marker[data-visited="true"] { background: #0B6B9E; }
.replay-marker[data-active="true"] {
  background: #0EA5E9;
  transform: scale(1.3);
  box-shadow: 0 0 0 4px rgba(14, 165, 233, 0.25);
}

/* Hypothesis Elimination Stamp */
@keyframes elimStamp {
  0%   { opacity: 1; transform: scale(1); }
  45%  { opacity: 0.72; transform: scale(0.985); }
  100% { opacity: 0.78; transform: scale(1); }
}
.hypothesis-card[data-status="impossible"] {
  background: #F8FAFC;
  border: 1px dashed #B9CBE3;
  animation: elimStamp 300ms cubic-bezier(0.34, 1.32, 0.64, 1) 1;
}
.hypothesis-card[data-status="compatible"] {
  background: #F0FDFA;
  border: 1.5px solid #0D9488;
}
.hypothesis-card[data-status="strained"] {
  background: #FFFBEB;
  border: 1.5px solid #D97706;
}

/* SVG Animated Transmission Arc */
.replay-evidence-arc {
  stroke: #0EA5E9;
  stroke-width: 2.5;
  fill: none;
  stroke-dasharray: 6 4;
  animation: arcFlow 900ms linear infinite;
}
@keyframes arcFlow {
  to { stroke-dashoffset: -20; }
}

@media (max-width: 900px) {
  .step-check-row { grid-template-columns: 1fr; gap: 8px; }
}
@media (prefers-reduced-motion: reduce) {
  .replay-track-fill,
  .replay-marker,
  .hypothesis-card[data-status="impossible"],
  .replay-evidence-arc {
    animation: none !important;
    transition: none !important;
  }
}
```

---

## 4. TypeScript Props & Data Contracts

```ts
// types/reasoning-replay.ts
import type { CertaintyCounts, EvidenceRef } from './epistemic';
import type { CoachingPonderVerb } from './pondering';
import type { InheritanceMode } from './case-studio';

export type StepCheckVerdict = 'aligned' | 'partial' | 'diverged' | 'missing';

export interface StepComparisonRow {
  stepNumber: 1 | 2 | 3 | 4 | 5;
  stepTitle: string;
  studentValueText: string;
  engineValueText: string;
  verdict: StepCheckVerdict;
  isFirstDivergence: boolean;
  ruleId?: string;
  functionId: string;              // e.g. "F050"
  coachingNote?: string;
  misconceptionCode?: string;      // e.g. "E-LOCUS-ORDER"
  recommendedDrillId?: string;
  jumpToReplayStepIndex: number;
  evidenceRefs: EvidenceRef[];
}

export interface HypothesisSnapshot {
  mode: InheritanceMode;
  status: 'pending' | 'compatible' | 'strained' | 'impossible';
  falsifierRuleId?: string;
  falsifierEvidence?: EvidenceRef;
  escapeCost?: number;             // mutations/assumptions needed to rescue
  marginOverNext?: number;         // likelihood ratio / delta
  posteriorProbability?: number;   // 0..1
  posteriorBounds?: [number, number];
}

export interface ReplayFrame {
  index: number;
  id: string;
  shortLabel: string;              // "Input" | "Locus" | "Falsify" | "Peel" | "Rank" | "MinTest"
  ponderVerb: CoachingPonderVerb;
  functionId: string;              // real backend fn ID (e.g. F050, F097, F060, F084)
  durationMs: number;
  headline: string;
  narrationCaption: string;
  whyThisStep: {
    beginner: string;
    intermediate: string;
    advanced: string;
  };
  highlightNodeIds: string[];
  evidenceArcs: Array<{ fromId: string; toId: string; label: string; kind: 'support' | 'falsify' }>;
  revealedPosteriorOverlays: Record<string, { prob: number; bounds: [number, number] }>;
  hypotheses: HypothesisSnapshot[];
  evidenceRefs: EvidenceRef[];
}

export interface ReasoningReplayPayload {
  attemptId: string;
  caseId: string;
  ledgerVersion: number;
  overallScore: number;            // 0..100 (zero speed component!)
  alignedCount: number;
  calibrationGapPercent: number;
  certainty: CertaintyCounts;
  stepComparisons: StepComparisonRow[];
  replayFrames: ReplayFrame[];
  minimumTestSummary: {
    targetNodeId: string;
    infoGainBits: number;
    separatesModes: InheritanceMode[];
    assayNote: string;
  };
  isUnresolved: boolean;           // true when top 2 modes within margin epsilon
}

export interface ReasoningReplayPlayerProps {
  frames: ReplayFrame[];
  activeIndex: number;
  isPlaying: boolean;
  playbackSpeed: 0.5 | 1 | 1.5 | 2;
  readingLevel: 'beginner' | 'intermediate' | 'advanced';
  studentStepComparisons: StepComparisonRow[];
  onSeek: (index: number) => void;
  onTogglePlay: () => void;
  onSpeedChange: (speed: 0.5 | 1 | 1.5 | 2) => void;
  onAskTutorAboutStep: (frame: ReplayFrame) => void;
  onOpenWhatIfFromHere: () => void;
}
```

---

## 5. Interaction Flows & Edge Cases

### 5.1 Auto-Play Timing & Scrubber Ergonomics

- Default playback speed `1x`: each frame holds **`2.6s`** (adaptive: `+0.8s` for longer captions) so learners actually *read* the rule and inspect the glowing pedigree arc without frantic pausing.
- Hovering/dragging the scrubber pauses playback cleanly and previews frames immediately (`0ms` snap, `420ms` eased pedigree arc highlight).
- Clicking any row in the **Step Checker** with `⚑ DIV` jumps the replay directly to the frame that demonstrates the divergence (`Compare to my Step 2!`).

### 5.2 Handling `UNRESOLVED` Cases Honestly

When two modes remain compatible within the engine's margin threshold (e.g.,
`AD incomplete penetrance` vs `de novo germline mosaic`), the banner displays
an amber **`UNRESOLVED`** badge and teaches a vital real-world truth:
> *"Even the engine cannot separate these two with current data! Look at Step 6:
> testing `II-2` yields the highest information gain (`0.72 bits`)."*

### 5.3 Bridging Into What-if Lab & Notebook

- **`[ Tune in What-if ]`** clones the exact case at the current replay step into `/learn/whatif` with a one-click prompt: *"Try flipping `II-2` to Verified Absent (`○`) and watch AD vs XLD shift."*
- **`[ Save Summary ]`** saves a clean printable study card (Step Checker + falsifier + takeaway + replay link) to `/learn/notebook`.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | UI Behaviour |
| :--- | :--- |
| **Loading (Right after submit)** | Shows `PonderingPanel` live trace (`Mapping your step` -> `Checking the lattice` -> `Framing feedback`) before smoothly unveiling Step Checker rows. |
| **Empty (Skipped steps)** | Skipped steps render `"Not answered"` (`missing` verdict) with supportive note *"Try filling Step 5 next time to earn full calibration credit."* |
| **Error (Replay frame failed to load)** | Step Checker stays visible; Replay player shows fallback static summary cards + `Request ID` + `[ Retry replay ]`. |
| **Offline** | Completed attempts & replay frames cache automatically in IndexedDB so students can scrub & review offline! |
| **Reduced Motion** | Playback steps advance via crisp instant cross-fade; animated dashed arcs become solid `#0EA5E9` static connectors; scrubber updates without width slide. |

---

## 7. Keyboard Shortcuts (Full Player Accessibility)

| Shortcut | Action |
| :--- | :--- |
| `Space` | Play / Pause Reasoning Replay |
| `ArrowLeft` / `J` | Step backward 1 frame |
| `ArrowRight` / `L` | Step forward 1 frame |
| `Home` / `End` | Jump to Frame 1 (`Input`) or Final Frame (`MinTest`) |
| `W` | Toggle `"Why this step?"` rationale on active frame |
| `[` / `]` | Decrease / increase playback speed (`0.5x` – `2x`) |
| `C` | Scroll/toggle back to Lattice Step Checker table |
| `S` | Save current frame insight to Notebook |

---

## 8. WCAG 2.2 AA Rules

- **No auto-playing unexpected motion (SC 2.2.2):** Reasoning Replay NEVER auto-plays on page load; user clicks `[ ▶ Watch Engine Reasoning Replay ]` intentionally.
- **Step change announcements:** `aria-live="polite"` announces concise frame summary when paused or stepping manually (`"Step 3 of 6: Falsify. Father to son transmission rules out X-linked."`).
- **Accessible slider scrubber:** Native `<input type="range" min="0" max="5" step="1" aria-label="Reasoning replay step" aria-valuetext="Step 3 of 6: Eliminating impossibilities">`.
- **Responsive table reflow:** On mobile (`< 900px`), Step Checker transforms each row cleanly into a stacked `Your answer` / `Engine lattice` comparison card without horizontal table scrolling.
- **Colour-independent falsification:** Eliminated hypotheses show **`✕ ELIMINATED` text + dashed border + rule ID**, never red strikethrough alone.

---

## 9. Backend API & Function Mapping

| Feature | Endpoint / Backend Function | Notes |
| :--- | :--- | :--- |
| Run Step Checker comparison | `POST /api/learn/v1/attempts/{id}/check` | Calls `F050` lattice, `F097` falsifiers, `F051–F060` peel, `F084–F086` min test |
| Fetch replay frame bundle | `GET /api/learn/v1/attempts/{id}/replay` | Built directly from persisted orchestrator run events — NEVER fabricated! |
| Live trace provenance popover | `GET /runs/{run_id}/provenance` | Existing provenance endpoint (`F102`/`F103`) |
| Save study card to Notebook | `POST /api/learn/v1/notebook/items` | Stores snapshot, citations, and replay permalink |
| Launch targeted error drill | `GET /api/learn/v1/gym/drills/{drillId}` | Maps `misconceptionCode` to Reasoning Gym |
| Open What-if Lab fork | `POST /api/learn/v1/whatif/fork` | Non-persistent copy using `F089` scenario engine |

---

## 10. Sample Replay Frame Payload & Exportable Study Card Spec

### 10.1 Sample `ReplayFrame` JSON (`GET /api/learn/v1/attempts/{id}/replay`)

```json
{
  "index": 2,
  "id": "frame_falsify_x",
  "shortLabel": "Falsify",
  "ponderVerb": "Eliminating impossibilities",
  "functionId": "F050",
  "durationMs": 1084,
  "headline": "Male-to-male transmission eliminates X-linked modes",
  "narrationCaption": "Father I-1 passed the trait to son II-1. Because a father transmits his Y — not X — chromosome to sons, XLD and XLR are impossible.",
  "highlightNodeIds": ["I-1", "II-1"],
  "evidenceArcs": [
    { "fromId": "I-1", "toId": "II-1", "label": "R-XLD-1 violated", "kind": "falsify" }
  ],
  "hypotheses": [
    { "mode": "AD", "status": "compatible", "marginOverNext": 0.61 },
    { "mode": "XLD", "status": "impossible", "falsifierRuleId": "R-XLD-1", "escapeCost": 2 },
    { "mode": "XLR", "status": "impossible", "falsifierRuleId": "R-XLR-1", "escapeCost": 2 },
    { "mode": "AR", "status": "strained", "escapeCost": 1 }
  ]
}
```

### 10.2 Printable / Notebook Study Card Layout (`[ Save Summary ]`)

```text
+----------------------------------------------------------------------+
| SYNTHETIC STUDY CARD · SYN-014 "Silent Branch"         [Ledger v3]   |
| Score: 84/100  ·  Aligned: 4/5 steps  ·  Calibration: ±7% (Balanced) |
| Key Falsifier: I-1● -> II-1● eliminated XLD/XLR [F050 · R-XLD-1]     |
| Leading Model: AD (incomplete penetrance) · MinTest: II-2 (0.72 bit) |
| Personal takeaway: "Check male-to-male arrows BEFORE picking locus." |
+----------------------------------------------------------------------+
```

### 10.3 `escapeCost` Explanation Tooltip on Strained Hypotheses

When a `HypothesisSnapshot` is marked `strained` (not strictly `impossible`,
e.g. AR requiring carrier spouse from population), learners can hover or tap
**`Escape cost: 1`** to reveal:
> *"This mode isn't forbidden, but rescuing it requires 1 rare assumption
> (e.g., an untested married-in partner `I-2` carrying the same rare variant).
> Lower escape cost = more parsimonious explanation."*

### 10.4 Playback State Machine

```text
  [ READY (Frame 0) ]  --Play-->  [ PLAYING ]  --Frame == Last-->  [ ENDED ]
        ^                              |                              |
        |                              +--Pause / Scrub / Hover-------+
        +<------------------------- Replay From Start ----------------+
```

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **No Fabricated LLM Replay Steps:** Every replay frame MUST derive from actual persisted backend function outputs (`F050`, `F097`, `F060`, `F084`), never hallucinated prose steps!
2. **No Auto-Playing Immediately After Submit:** Let learners absorb their Step Checker verdict first, then press Play when ready.
3. **No Hiding `UNRESOLVED` Ambiguity:** Never force a fake single winner when top two inheritance modes tie within epsilon.
4. **No Showing Bare `AD = 72%`:** Every posterior in Frame 4–5 renders through `ConfidenceBand` with bounds and reason.
5. **No Unexplained `"Wrong"` Labels:** Every divergent row MUST name *why*, cite the exact rule/evidence chip, and offer one focused drill.
6. **No Ignoring Correct Sub-Steps:** If Step 3 (`Falsifier`) was right even though Step 1 (`Locus`) slipped, celebrate `✓ OK` on Step 3 explicitly!
7. **No Flashing Fast `250ms` Replay Frames:** Default `2.6s` dwell gives eyes time to trace pedigree arcs and captions comfortably.
8. **No Clipped Mobile Comparison Tables:** Always collapse 4-column table into readable vertical cards under `900px`.
9. **No Blocking Replay Behind Hint Tokens:** Reviewing the engine's reasoning *after* submitting an attempt is ALWAYS free.
10. **No Allowing Replay Peek in `Exam` Mode Pre-Submit:** Endpoint returns `403 E_ATTEMPT_OPEN` until exam attempt is locked.

---

## 12. QA & Verification Checklist

- [ ] First divergent step carries crisp amber highlight AND jumps Replay directly to matching frame on click.
- [ ] Playback `Space`, `J`/`L`, `Home`/`End`, and scrubber drag synchronize Pedigree arcs, Hypothesis cards, and captions accurately.
- [ ] `UNRESOLVED` synthetic case renders honest tie state and highlights highest information-gain `MinTest`.
- [ ] Every replay frame exposes `"Why this step?"` tailored to `beginner` / `intermediate` / `advanced`.
- [ ] Offline cache opens previously completed Step Checker + Replay cleanly.
- [ ] `prefers-reduced-motion: reduce` stops arc dash flow, stamp bounce, and smooth scrubber width slide.
- [ ] `escapeCost` tooltip renders clearly on `strained` hypotheses without obscuring adjacent rule IDs.
