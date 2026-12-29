# 11 — Reasoning Gym & Micro-Drills (`/learn/gym`)

```text
====================================================================================================
 DOCUMENT  : 11_reasoning_gym_micro_drills.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/gym  |  /learn/gym/:drillType  |  /learn/gym/session/:sessionId
 DATA MODE : SYNTHETIC DATA ONLY (persistent pill in top bar; no real patient records ever)
 DENSITY   : Comfortable (16px body default; tabular-nums for all scores, timers, probabilities)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Pedagogy & Placement in GenInherit Learn

The **Reasoning Gym** (`/learn/gym`) is the high-repetition tactical training ground inside GenInherit Learn. Whereas Case Studio (`/learn/cases/:id`) asks a student to solve an entire multi-step pedigree dossier, the Reasoning Gym isolates **one atomic cognitive skill** per 30-to-90-second micro-drill and ties every error directly to the **biology engine's error catalogue** (`ERR-*` codes from the deterministic falsification lattice `F050`, peeling engine `F051`, and pedigree integrity rules `R1–R9`).

### 1.1 The Six Core Drill Families

| Drill ID | Title | Target Cognitive Habit | Engine Binding | Avg. Duration |
| :--- | :--- | :--- | :--- | :---: |
| `unknown-vs-absent` | **Unknown or Absent?** | Never treat an untested (`◌`) relative as verified negative (`○`) | `F050` admissibility / epistemic guard | 30 s |
| `find-the-falsifier` | **Find the Falsifier** | Identify the single observed fact that eliminates a candidate MOI | `F050` falsification lattice | 45 s |
| `impossible-transmission` | **Spot the Impossible Transmission** | Flag biological rule breaks (e.g., male-to-male in X-linked, obligate violations) | `F050` + `R1–R9` | 40 s |
| `obligate-carrier` | **Who Must Be a Carrier?** | Deduce obligate heterozygotes vs probable vs unknown from pedigree topology | `F051` peeling & carrier rule | 60 s |
| `kinship-loop` | **Kinship in a Loop** | Trace shortest and secondary paths in consanguineous loops for $F$ and $\phi$ | `F053` kinship / inbreeding | 75 s |
| `age-and-penetrance` | **Age and Penetrance** | Re-weight carrier odds using age-dependent penetrance without binary collapse | `F060` penetrance conditioner | 65 s |

### 1.2 Pedagogical Guardrails

1. **Commit before reveal:** Submit remains disabled until the learner selects at least one answer *and* sets a confidence rating (50%–100% in 5% steps, or discrete 50/65/80/95% quick chips) so every drill feeds the Calibration Curve (`/learn/progress`).
2. **Reasoning accuracy over speed:** No countdown punishment bar. A calm elapsed timer counts *up* (hidden under Focus Mode toggle) solely for pacing telemetry.
3. **Unknown is never drawn like absent:** Untested nodes always carry the dotted ring + diagonal grey-blue hatch (`◌`), never a hollow blue ring (`○`).
4. **Adaptive difficulty ladder:** Each drill family adapts independently across Tiers 1 (`Foundations`), 2 (`Standard`), 3 (`Ambiguous / Incomplete`), 4 (`Edge Mechanisms: de novo, mosaic, imprinting`), and 5 (`Mastery Mixed`).
5. **Misconception loop closure:** Repeating the same `errorCode` twice inside 7 days surfaces a non-blocking **Targeted Remediation Banner** linking to `/learn/concepts/:slug` and inserting two spaced-repetition cards into `/learn/quiz`.

---

## 2. Locked Visual Design Tokens (Learn Sky-Cyan Accent Shift)

All Reasoning Gym components inherit the shared blue-white system with the Learn sky-cyan accent shift:

```css
/* Core Brand & Neutral Tokens */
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

/* Semantic Status Tokens */
--status-ok:     #0D9488;
--status-warn:   #D97706;
--status-danger: #DC2626;

/* Learn Portal Accent Shift (within blue family) */
--portal-accent:        #0B6B9E;
--portal-accent-bright: #0EA5E9;
--portal-soft:          #E8F6FD;

/* Drill-Specific Derived Surface Tokens */
--gym-hatch-stroke: #9FB0C4;
--gym-hatch-bg:     #F3F6FA;
--gym-correct-bg:   #ECFDF5;
--gym-correct-line: #0D9488;
--gym-wrong-bg:     #FEF2F2;
--gym-wrong-line:   #DC2626;
--gym-conflict-bg:  #FFFBEB;
--gym-conflict-line:#D97706;

/* Typography & Geometry */
--font-sans: "Inter", "IBM Plex Sans", system-ui, -apple-system, sans-serif;
--font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
--radius-card: 10px;
--radius-ctrl: 8px;
--body-size-learn: 16px;
```

### 2.1 Epistemic Vocabulary inside Drill Cards

| Epistemic State | Glyph | Fill / Hatch Pattern | Role in Micro-Drills |
| :--- | :---: | :--- | :--- |
| Verified present | `●` | Solid `#1252B8` | Confirmed affected or variant-positive node |
| Verified absent | `○` | `#FFFFFF` fill, 2px `#1252B8` ring | Confirmed tested-negative / unaffected |
| Unknown | `◌` | Dotted `#64748B` ring + 45° grey-blue hatch | Untested / unexamined — **NEVER** drawn like `○` |
| Conflicting | `◐` | Split circle + `#D97706` amber zigzag ring | Contradictory labs or notation mismatch |
| Inferred | ◑ | Linear gradient `#2F7BEA → #FFFFFF` + mini prob bar | Engine posterior or student candidate |
| Ghost | `⬚` | Dashed `#94A3B8` ring, 60% opacity | Unverified anecdote / reported relative |

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Gym Hub (`/learn/gym`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit Learn] [Path: Mendelian II v] [Hint Budget: 6/8] [Mastery 64%] [SYNTHETIC]  |
|          [Search / Cmd+K]                                              [Bell] [?] [Student: AK]  |
+----------+---------------------------------------------------------------------------+-----------+
| SIDEBAR  |  REASONING GYM                                    [Daily Mix: 5 drills]   | DRAWER    |
|          |  Short, sharp reps mapped to real biology-engine error codes.             |           |
| Learn    |  [All] [Weakest first] [Tier 1-5 v] [Show mastered: ON]                   | Active    |
|  Home    |                                                                           | Streak    |
|  Path    |  +--------------------------+  +--------------------------+               | 9 clean   |
| Practise |  | [o] Unknown or Absent?   |  | [!] Find the Falsifier   |               | reasoning |
|  Cases   |  | Mastery: [====----] 58%  |  | Mastery: [======--] 74%  |               | reps      |
| >Gym     |  | Weak tag: ERR_UNK_NEG    |  | Avg rep: 42 s  | Tier 3  |               |           |
|  What-if |  | 12 reps due              |  | [Start 5-rep set]        |               | Weakest   |
|  Builder |  | [Start Drill ->]         |  +--------------------------+               | Pattern   |
|  Quiz    |  +--------------------------+                                             |           |
| Build    |  +--------------------------+  +--------------------------+               | "Treated  |
|  Code    |  | [x] Impossible Transm.   |  | [?] Obligate Carrier     |               | untested  |
| Ref      |  | Mastery: [=======-] 82%  |  | Mastery: [===-----] 41%  |               | as absent"|
|  Concepts|  | Tier 4 unlocked          |  | ! Focus recommended      |               | (4x/wk)   |
| Me       |  | [Practice Tier 4]        |  | [Remediate 3 reps]       |               |           |
|  Progress|  +--------------------------+  +--------------------------+               | [Open     |
|  Notebook|  +--------------------------+  +--------------------------+               |  Concept] |
|          |  | [~] Kinship in a Loop    |  | [%] Age and Penetrance   |               |           |
|          |  | Mastery: [====----] 52%  |  | Mastery: [=====---] 63%  |               |           |
|          |  | 1 loop unlocked          |  | Curve preview ready      |               |           |
|          |  | [Start Drill ->]         |  | [Start Drill ->]         |               |           |
|          |  +--------------------------+  +--------------------------+               |           |
|          |  -----------------------------------------------------------------------  |           |
|          |  CUSTOM SET: [2 min] [5 min] [10 min]   Include: [x] Weak  [x] Conflicting|           |
|          |  [Launch Focused Session]                 Difficulty: ( )Ease (o)Adapt (+)|           |
+----------+---------------------------------------------------------------------------+-----------+
```

### 3.2 Active Drill Stage — Question State (`/learn/gym/find-the-falsifier`)

```text
+--------------------------------------------------------------------------------------------------+
| <- Exit Gym   Find the Falsifier  |  Rep 3 of 5   [●●◐○○]   Tier 3  |  00:24   [Focus] [SYNTH]   |
+------------------------------------------------------------------+-------------------------------+
| MINI PEDIGREE CANVAS (clickable nodes & transmission edges)      | DRILL PROMPT CARD             |
|                                                                  |                               |
|   Claim under test:  [ X-linked recessive (XLR) ]                | Click the ONE observed fact   |
|   Assay scope:       SNV/indel panel (excludes del/dup)          | that FALSIFIES this mode.     |
|                                                                  |                               |
|          [I-1]● ---------- (I-2)○                                | Selected evidence:            |
|            |                                                     |  [ Edge: I-1 -> II-2  (x) ]   |
|     +------+------+-------------+                                |                               |
|     |             |             |                                | Reasoning tag (optional):     |
|   [II-1]○       [II-2]●       (II-3)◌  (hatched = untested)     |  (o) Male-to-male transm.     |
|                   |                                              |  ( ) Affected mother rule     |
|                 (III-1)⬚ (anecdote)                              |  ( ) Skipped generation       |
|                                                                  |                               |
|  Legend: ● present  ○ absent  ◌ unknown(hatch)  ⬚ ghost          | How sure are you?  [required] |
|  [Zoom -/+] [Show Assay Scope] [Data Table Toggle]               |  [50%] [65%] [80%] [95%]      |
|                                                                  |  (Slider: -------o----- 80%)  |
|  Pondering: "Idle — awaiting your selection"                     |                               |
|                                                                  | [Submit Check]   [Hint 1/3]   |
+------------------------------------------------------------------+-------------------------------+
```

### 3.3 Active Drill Stage — Evaluated Feedback State

```text
+--------------------------------------------------------------------------------------------------+
| <- Exit Gym   Find the Falsifier  |  Rep 3 of 5   [●●●○○]   Tier 3  |  Correct & Calibrated      |
+------------------------------------------------------------------+-------------------------------+
| MINI PEDIGREE CANVAS (engine overlay active)                     | FEEDBACK & ENGINE CHECK       |
|                                                                  |                               |
|   Falsified mode:  [ X-linked recessive (XLR) ]  -- IMPOSSIBLE   | [OK] Right falsifier!         |
|                                                                  | Edge I-1 -> II-2 breaks XLR.  |
|          [I-1]● ---------- (I-2)○                                |                               |
|            ║  <-- [FALSIFIER: male-to-male]                      | CertaintyStrip:               |
|     +------+║-----+-------------+                                | [Obs 4 | Inf 1 | Unk 1]       |
|     |       v     |             |                                |                               |
|   [II-1]○       [II-2]●       (II-3)◌                            | Why the engine agrees:        |
|                                                                  |  Father passes Y, not X, to   |
|  Distractor check: (II-3)◌ is UNKNOWN — cannot falsify XLR.      |  II-2. Since both are ●       |
|                                                                  |  verified present, XLR is     |
|  > PonderingPanel: "Checking the lattice... 180 ms v"            |  eliminated (`F050`).         |
|    - step.lattice_eval  (F050)  112 ms  [done]                   |                               |
|    - step.check_attempt (L_EVAL) 68 ms  [done]                   | Calibration note:             |
|                                                                  |  80% confidence -> Correct    |
|  [Open in What-If Lab]  [Save to Notebook]                       |  (+0.04 Brier improvement)    |
|                                                                  |                               |
|  [Ask Socratic Tutor why]                       [Next Rep -> N]  | Shortcuts: Enter=Next H=Hint  |
+------------------------------------------------------------------+-------------------------------+
```

### 3.4 Session Summary Screen (`/learn/gym/session/:sessionId`)

```text
+--------------------------------------------------------------------------------------------------+
| SESSION COMPLETE: 5-Rep Mixed Set  |  Time: 03:48  |  Reasoning Score: 4 / 5  |  SYNTHETIC DATA  |
+--------------------------------------------------------------------------------------------------+
| METRICS STRIP:                                                                                   |
|  +------------------+  +------------------+  +------------------+  +------------------+          |
|  | Accuracy         |  | Calibration Gap  |  | Hint Tokens Used |  | Clean Streak     |          |
|  | 80%  (4 / 5)     |  | -4% (well-tuned) |  | 1 / 8 remaining  |  | 9 reps (+3)      |          |
|  +------------------+  +------------------+  +------------------+  +------------------+          |
|                                                                                                  |
| REP BREAKDOWN (table):                                                                           |
|  #  Drill Type              Tier   Result     Confidence   Error Tag             Action          |
|  1  Unknown or Absent?       2     [OK]       80%          —                     [Review]        |
|  2  Age and Penetrance       3     [OK]       65%          —                     [Review]        |
|  3  Find the Falsifier       3     [OK]       80%          —                     [Review]        |
|  4  Obligate Carrier         3     [MISS]     90%  (!)     ERR_CARRIER_SKIP      [Drill Again]   |
|  5  Kinship in a Loop        2     [OK]       70%          —                     [Review]        |
|                                                                                                  |
|  [!] Overconfidence Alert on Rep 4: 90% sure, incorrect. Added 1 card to Spaced Repetition.      |
|  [Practice Missed Pattern (2 reps)]      [Back to Gym Hub]      [Go to My Progress ->]           |
+--------------------------------------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Component Specifications

```css
/* Reasoning Gym Hub Grid */
.gym-hub-grid {
  @apply grid gap-5 grid-cols-1 md:grid-cols-2 xl:grid-cols-3;
}

.gym-drill-card {
  @apply bg-[var(--surface)] border border-[var(--line)] rounded-[10px] p-5
         flex flex-col gap-3 transition-colors duration-150
         hover:border-[var(--portal-accent-bright)] focus-within:ring-2
         focus-within:ring-[var(--brand-500)] focus-within:ring-offset-2;
}

/* Unknown Node Hatch Pattern (SVG + CSS fallback) */
.node-epistemic-unknown {
  fill: url(#geninherit-unknown-hatch);
  stroke: #5B6E86;
  stroke-width: 2;
  stroke-dasharray: 4 3;
}

/* Falsifier Highlight Edge */
.edge-falsifier-selected {
  stroke: var(--portal-accent-bright);
  stroke-width: 3.5;
  filter: drop-shadow(0 0 0 3px rgba(14, 165, 233, 0.2));
}

.edge-falsifier-verified {
  stroke: var(--status-ok);
  stroke-width: 4;
}

.edge-falsifier-invalid {
  stroke: var(--status-danger);
  stroke-width: 4;
  stroke-dasharray: 6 3;
}

/* Confidence Selector Chips */
.conf-chip {
  @apply h-10 px-3 rounded-[8px] border border-[var(--line)] bg-[var(--surface)]
         font-mono text-sm tabular-nums text-[var(--ink-900)]
         hover:bg-[var(--portal-soft)] hover:border-[var(--portal-accent)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}

.conf-chip[data-selected="true"] {
  @apply bg-[var(--portal-accent)] text-white border-[var(--portal-accent)];
}

/* Feedback Banner Variants */
.gym-feedback-ok     { @apply bg-[#ECFDF5] border-l-4 border-[var(--status-ok)] text-[#064E3B] p-4 rounded-r-[8px]; }
.gym-feedback-miss   { @apply bg-[#FEF2F2] border-l-4 border-[var(--status-danger)] text-[#7F1D1D] p-4 rounded-r-[8px]; }
.gym-feedback-partial{ @apply bg-[#FFFBEB] border-l-4 border-[var(--status-warn)] text-[#78350F] p-4 rounded-r-[8px]; }
```

### 4.1 Pondering Words (Gym Coaching Tone)

While the deterministic engine checks an attempt or generates a hint, the `PonderingPanel` cycles only through the approved Learn coaching phrases:
- `"Checking the lattice"` — running `F050` falsification evaluation
- `"Peeling posteriors"` — executing `F051` carrier / `F060` penetrance checks
- `"Mapping your step"` — diffing the student's selected edge/node against the lattice proof
- `"Framing feedback"` — composing concise misconception-aware rationale
- `"Honing your hint"` — generating a level 1/2/3 hint without leaking the answer
- `"Verifying against engine"` — confirming exact synthetic ground-truth match

---

## 5. TypeScript Prop & Data Contracts

```ts
export type DrillFamilyId =
  | 'unknown-vs-absent'
  | 'find-the-falsifier'
  | 'impossible-transmission'
  | 'obligate-carrier'
  | 'kinship-loop'
  | 'age-and-penetrance';

export type EpistemicState =
  | 'verified_present'
  | 'verified_absent'
  | 'unknown'
  | 'conflicting'
  | 'inferred'
  | 'ghost';

export type DrillTier = 1 | 2 | 3 | 4 | 5;

export interface DrillPedigreeNode {
  id: string;                 // e.g. "II-3"
  label: string;              // display ID (synthetic only)
  sex: 'M' | 'F' | 'U';
  epistemicState: EpistemicState;
  genotypeDisplay?: string;   // redacted until revealed
  ageYears?: number;
  posteriorProb?: number;     // 0..1 when inferred
  selectable: boolean;
  isProband?: boolean;
}

export interface DrillPedigreeEdge {
  id: string;                 // e.g. "I-1->II-2"
  fromId: string;
  toId: string;
  kind: 'parent_child' | 'partnership' | 'consanguineous';
  selectable: boolean;
}

export interface DrillItem {
  drillId: string;
  familyId: DrillFamilyId;
  syntheticFamilyId: string;  // e.g. "SYN-GYM-0412"
  tier: DrillTier;
  prompt: string;
  targetClaim?: string;       // e.g. "XLR"
  assayScopeNote: string;     // e.g. "SNV/indel panel (excludes del/dup)"
  nodes: DrillPedigreeNode[];
  edges: DrillPedigreeEdge[];
  interactionMode: 'select_node' | 'select_edge' | 'multi_choice' | 'numeric_input';
  options?: Array<{ id: string; label: string; rationaleTag?: string }>;
  hintCountMax: 3;
  engineFunctions: string[];  // e.g. ["F050", "F051"]
  dataBadge: 'SYNTHETIC_DATA';
}

export interface DrillSubmissionPayload {
  sessionId: string;
  drillId: string;
  selectedNodeIds: string[];
  selectedEdgeIds: string[];
  selectedOptionIds: string[];
  numericValue?: number;
  reasoningTag?: string;
  confidencePct: number;      // 50..100 integer
  hintsUsed: number;          // 0..3
  elapsedMs: number;
}

export interface DrillEvaluationResult {
  attemptId: string;
  outcome: 'correct' | 'partial' | 'incorrect';
  scoreDelta: number;
  brierDelta: number;
  calibrationNote: string;
  errorCode?: string;         // e.g. "ERR_UNK_NEG"
  misconceptionLabel?: string;// e.g. "Treated untested relative as negative"
  certaintyCounts: { observed: number; inferred: number; unknown: number };
  verifiedFalsifierEdgeIds: string[];
  verifiedNodeIds: string[];
  explanationShort: string;   // <= 3 sentences
  conceptSlug?: string;       // deep link to /learn/concepts/:slug
  queuedForSrs: boolean;
  traceSteps: Array<{ step: string; fnId: string; durationMs: number; status: 'done' | 'skipped' }>;
  whatIfPresetId?: string;    // deep link to /learn/whatif?preset=...
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Primary Micro-Drill Loop

```text
[Pick Drill / Daily Mix]
   --> GET /v1/learn/gym/sessions (returns 5 ordered DrillItems, NO answers)
   --> Render Pedigree Canvas + Prompt Card (Submit disabled)
   --> Learner clicks node/edge or enters numeric value
   --> Learner chooses confidence (50–100%, mandatory)
   --> Optional: Learner clicks [Hint k/3] -> deducts 1 Hint Token -> streams Coaching Hint
   --> Learner clicks [Submit Check]
   --> PonderingPanel ("Checking the lattice") -> POST /v1/learn/gym/attempts
   --> Engine returns DrillEvaluationResult:
         * highlights verified falsifier/node on mini pedigree
         * shows CertaintyStrip (Obs / Inf / Unk)
         * updates Hint Budget & Clean Reasoning Streak
         * logs calibration bin + Brier delta
         * if wrong: tags `errorCode`, links mini-lesson, optionally queues SRS card
   --> Learner presses [Enter] / [N] for next rep, OR clicks [Ask Socratic Tutor why]
```

### 6.2 Hint Ladder Behavior Inside a Drill

- **Hint 1 (Nudge, 1 token):** Directs attention to the relevant generation or epistemic symbol (`"Check whether II-3 has actually been tested before ruling anything out."`).
- **Hint 2 (Strategy, 1 token):** Names the governing inheritance rule (`"For X-linked recessive, trace where a son receives his Y chromosome."`).
- **Hint 3 (Partial Reveal, 1 token):** Highlights 2–3 candidate nodes/edges so the learner picks among narrowed options.
- **Token exhaustion:** When `hintTokens === 0`, Hint button remains visible (Learn exception to hidden-disabled rule) with tooltip `"Hint budget replenished after 3 independent attempts or tomorrow at 00:00"`.

### 6.3 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Loading** | Skeleton grid (6 pulsing cards at reduced-motion-safe flat opacity) on hub; pedigree SVG placeholder with `"Mapping your step..."` label inside active stage. |
| **Empty (no due reps)** | Friendly illustration + `"All caught up for this drill family"` + CTAs: `[Try Tier +1 Challenge]` and `[Start Custom Mixed Set]`. |
| **Error (API / engine)** | Inline card with status amber/red bar, plain statement (`"Could not verify this step against the engine"`), `request_id` in monospace, `[Retry Check]` button preserving student's selection and confidence. |
| **Offline** | Cached completed history stays readable; top banner `"Offline — practice history is read-only. Reconnect to verify new drills."`; Submit and Hint buttons disabled with clear label. |
| **Degraded mode** | If LLM coaching text is unavailable, banner reads `"Deterministic mode: engine verification is live; narrative coaching hints are limited."` Deterministic rule explanations still render! |
| **Reduced motion** | All edge pulse animations, progress bar slides, and card transitions drop to instant opacity/color swaps (`@media (prefers-reduced-motion: reduce)`). |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `Tab` / `Shift+Tab` | Global | Move focus across sidebar, pedigree nodes (sorted generation-left-to-right), options, confidence chips, actions |
| `Arrow Keys` | Mini Pedigree | Traverse family graph (`Up`=parents, `Down`=children, `Left/Right`=siblings/partners) |
| `Space` | Pedigree / Options | Toggle selection on focused node, edge, or multiple-choice option |
| `1` – `4` | Confidence row | Quick-select confidence presets (`50%`, `65%`, `80%`, `95%`) |
| `H` | Active Drill | Request next Hint Ladder level (announces token cost via `aria-live="polite"`) |
| `Ctrl+Enter` | Active Drill | Submit Check (when selection + confidence are present) |
| `Enter` / `N` | Post-Check | Advance to next rep in session |
| `T` | Post-Check | Toggle tabular data-table alternative for the mini pedigree |
| `W` | Post-Check | Open current drill family inside What-If Lab (`/learn/whatif`) |
| `Escape` | Active Drill | Open `"Leave session?"` confirm dialog (saves progress automatically) |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Color never carries meaning alone:** Every epistemic state uses a unique **shape + stroke/pattern + text label** (solid fill `●`, hollow ring `○`, diagonal hatch `◌`, zigzag amber `◐`, faded dashed `⬚`). Verification feedback pairs icon (`✓`, `!`, `×`) with text and left border bar.
2. **Contrast ratios:** Normal body (`#0F1B2D` on `#FFFFFF` = 16.9:1; `#4A5A70` on `#FFFFFF` = 6.9:1); Learn accent button (`#FFFFFF` on `#0B6B9E` = 5.9:1); focus ring `#2F7BEA` at 2px + 2px offset.
3. **Target size (WCAG 2.5.8):** All clickable pedigree nodes have an invisible `44×44px` hit target centered over the visible symbol; transmission edge hit paths are `18px` transparent stroke overlays.
4. **Screen-reader parity:** Every mini pedigree exposes a concise `aria-label` summary (`"3-generation synthetic family with 1 affected father, 1 affected son, 1 untested daughter"`) AND a one-click **Data Table Toggle** rendering rows `[ID | Sex | Generation | Epistemic State | Parents | Assay Scope]`.
5. **Live announcements:** `PonderingPanel` updates and feedback verdicts mount inside `role="status"` / `aria-live="polite"` without stealing focus from the Submit/Next controls.
6. **Zoom & reflow:** Works cleanly at 200% browser zoom and down to 320px width (pedigree stacks above prompt card, zero horizontal overflow except internal scrollable pedigree pane).

---

## 9. Backend API & Learning-Service Mappings

### 9.1 Existing Platform Endpoints Reused

| Endpoint | Role in Reasoning Gym |
| :--- | :--- |
| `GET /v1/families/{family_id}/pedigree` | Fetches synthetic `PedigreeSpec` (`F091`) structure & epistemic metadata |
| `GET /v1/families/{family_id}/ledger` | Supplies verified record attributes & assay scopes for provenance popovers |
| `POST /v1/runs/{run_id}/cancel` | Cancels an in-flight coaching hint or trace stream |
| `GET /v1/runs/{run_id}/events` | SSE stream driving `PonderingPanel` (`plan.created`, `step.started`, `step.completed`) |
| `GET /v1/claims/{claim_id}/provenance` | Opens source rule/record popover on engine explanation chips |
| `GET /v1/registry` | Resolves human-readable function metadata for `F050`, `F051`, `F053`, `F060` |

### 9.2 New Learning-Service Endpoints Required (UX Plan §12.3 & §12.4)

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/learn/gym/catalog` | Returns 6 drill families, user mastery %, due counts, unlocked tiers | Never returns solution keys |
| `POST /v1/learn/gym/sessions` | Generates ordered adaptive micro-drill set (body: `{ familyId?, tier?, durationMin?, focusWeakOnly }`) | Server hides ground truth until submission |
| `POST /v1/learn/gym/attempts` | Evaluates submitted selection + confidence against `F050`/`F051`/`F053`/`F060`; returns verdict, `errorCode`, Brier delta | Idempotent via `Idempotency-Key` header |
| `POST /v1/learn/gym/hints` | Issues next Hint Ladder level and decrements learner hint budget atomically | Blocked when budget = 0 |
| `GET /v1/learn/gym/sessions/{sessionId}/summary` | Aggregated session breakdown, calibration note, newly queued SRS items | Cached read-only for offline review |

---

## 10. Anti-Patterns to Reject

- **Do NOT** show a ticking red countdown timer that penalizes slow careful reasoning — speed pressure teaches guessing, not pedigree deduction.
- **Do NOT** let the student submit without declaring confidence — skipping calibration breaks the entire feedback loop of Learn.
- **Do NOT** draw an untested person (`◌`) with the same hollow circle as a verified negative (`○`), even in tiny thumbnails.
- **Do NOT** return ground-truth answers in the initial `POST /v1/learn/gym/sessions` payload (trivial browser-devtools spoiler).
- **Do NOT** reward raw login streaks or volume XP; only track **clean reasoning streaks** and **calibrated accuracy**.
- **Do NOT** auto-advance immediately after a wrong answer — force an intentional `Next Rep` click so the learner reads the misconception tag.
- **Do NOT** invent clinical recommendations or display real patient identifiers anywhere in a drill card.
- **Do NOT** replace deterministic engine errors (`F050`) with free-form LLM verdicts; the engine checks first, the AI coaches second.

---

*Cross-references:* [12_what_if_lab_and_sensitivity_ribbon.md](./12_what_if_lab_and_sensitivity_ribbon.md) · [14_quiz_review_and_spaced_repetition.md](./14_quiz_review_and_spaced_repetition.md) · [17_socratic_tutor_chat_and_hint_ladder.md](./17_socratic_tutor_chat_and_hint_ladder.md) · [18_my_progress_misconception_radar_and_calibration.md](./18_my_progress_misconception_radar_and_calibration.md) · [20_responsive_accessibility_states_and_backend_map.md](./20_responsive_accessibility_states_and_backend_map.md)
