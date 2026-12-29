# GenInherit Learn — 05. Thinking States, Pondering & Coaching Loaders

```text
================================================================================
 DOCUMENT   : 05_thinking_states_pondering_and_coaching_loaders.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: Socratic Tutor Dock, Case Studio Reveal, Lattice Checker, Replay
 DATA SCOPE : SYNTHETIC DATA ONLY
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Even waiting is a lesson. Every pondering step teaches how
               an expert geneticist reasons — never a black-box spinner."
================================================================================
```

## 1. Philosophy of Coaching Waiting States

Generic AI products show a hypnotizing pulsing orb and hide what the system
is doing. In GenInherit Learn, the thinking state is a **transparent,
coaching-toned execution trace** powered directly by the backend's persist-first
SSE stream (`GET /runs/{run_id}/events`). When the learner watches
`Checking the lattice` or `Peeling posteriors`, they are absorbing the exact
scientific method — and every row includes a **`Why this step?`** expandable
rationale that turns latency into micro-instruction.

### 1.1 The 12 Locked Coaching Pondering Words

Every backend SSE event (`plan.created`, `step.started`, `step.completed`,
`narration.delta`) maps deterministically to one of the **12 coaching-tone
pondering phrases**:

| # | Pondering Phrase | Orchestrator Trigger / Function Family | Coaching Meaning Shown in "Why this step?" |
| :-: | :--- | :--- | :--- |
| 1 | **`Listening`** | Run accepted (`202`), session context loaded | Reading your question, mode, and current worksheet draft before reacting. |
| 2 | **`Tracing clues`** | Entity extraction (`entities.py`, graph lookups) | Linking `@III-2`, `#LMNA`, and revealed pedigree facts you pointed to. |
| 3 | **`Parsing`** | Intent classification & query validation | Checking whether you want a hint, a step check, a hunt, or a what-if simulation. |
| 4 | **`Honing your hint`** | Hint-ladder selector (`Explore` vs `Predict`) | Choosing the smallest nudge that keeps *you* doing the deduction. |
| 5 | **`Weighing hypotheses`** | Planner selects AD / AR / XLD / XLR / Mito set | Listing every inheritance mode still in contention before eliminating any. |
| 6 | **`Checking the lattice`** | `F050` falsification lattice execution | Testing each hypothesis against hard transmission laws (rules R1–R9). |
| 7 | **`Eliminating impossibilities`** | Falsifier extraction (`F097`) | Isolating the single observed fact that breaks an impossible mode. |
| 8 | **`Peeling posteriors`** | Elston-Stewart / likelihood peeling (`F051`, `F053`, `F060`) | Propagating evidence across untested (`◌///`) relatives to update odds. |
| 9 | **`Mapping your step`** | Learning State comparator (`student` vs `engine`) | Finding the exact step where your worksheet diverged from the lattice. |
| 10 | **`Framing feedback`** | Misconception matcher & tone filter | Connecting any gap to its named skill (e.g., `Unknown ≠ Absent`) kindly. |
| 11 | **`Composing check question`** | Socratic prompt builder | Drafting one short question to confirm the rule clicked before moving on. |
| 12 | **`Polishing explanation`** | Narration streaming & `EvidenceChip` audit (`F102`/`F103`) | Attaching provenance chips and checking reading level before showing you. |

---

## 2. ASCII Wireframes

### 2.1 Collapsed Live `PonderingPanel` Header (While Streaming)

```text
+------------------------------------------------------------------------------+
|  [ (◌->◉) ]  Checking the lattice…          2.4 s   Step 4/7   [v Show steps]|
|  ━━━━━━━━━━━━━━━━━━━━━━░░░░░░░░░░░░░░░░░░░░░░░░░░░  (sky-cyan sweep bar)    |
+------------------------------------------------------------------------------+
   Left: Breathing sky-cyan epistemic ring glyph (never harsh rainbow spinner).
   Middle: Cross-fading active coaching word (tabular-nums elapsed clock).
   Right: Deterministic progress count + expand toggle + subtle [Cancel] link.
```

### 2.2 Expanded `PonderingPanel` with `"Why this step?"` Expandable Rationales

```text
+------------------------------------------------------------------------------+
|  [●] Reasoned in 3.8 s · 7 functions · Lattice mode         [^ Hide steps]   |
+------------------------------------------------------------------------------+
|  ✓ 0.2s  Listening                   Linked case SYN-014 (v3) & worksheet    |
|                                      [ Why this step? v ]                    |
|  ✓ 0.3s  Tracing clues               Found I-1●, II-1●, II-2◌///             |
|                                      [ Why this step? v ]                    |
|  ✓ 0.5s  Weighing hypotheses         Loaded 5 candidate modes (AD/AR/XL/Mt)  |
|                                      [ Why this step? v ]                    |
|  ✓ 1.1s  Checking the lattice        F050 tested rules R1–R9 on 3 trios      |
|  +------------------------------------------------------------------------+  |
|  | [^] WHY THIS STEP?                                          [Beginner] |  |
|  | Before computing percentages, an expert checks hard yes/no laws first. |  |
|  | A single impossible transmission rules out a whole mode cleanly!       |  |
|  | Related concept: [ Falsification Lattice -> ]      [ Save to Notebook ]|  |
|  +------------------------------------------------------------------------+  |
|  ✓ 0.6s  Eliminating impossibilities Ruled out XLD (male-to-male I-1 -> II-1)|
|  ✓ 0.8s  Peeling posteriors          Updated II-2 carrier posterior to 66.7% |
|  ◎ 0.3s  Polishing explanation…      Attaching EvidenceChips [F102/F103]     |
|                                      [ Cancel run ]                          |
+------------------------------------------------------------------------------+
```

### 2.3 Hint-Generation Pulse (Context Drawer / Case Studio)

```text
When student clicks [ Hint 1 of 3 · -1 token ]:

+--------------------------------------------------+
|  [ ✦ ]  Honing your hint…                0.9 s   |
|  ░░░░░░░░░░░░░░░░░░░░░░░░░░░░ (soft cyan shimmer)|
|  Picking a nudge without spoiling the mode.      |
+--------------------------------------------------+
  Transitions smoothly (220ms) into:
+--------------------------------------------------+
|  HINT 1 · NUDGE                       [Unlocked] |
|  Look closely at the sex of affected parent I-1  |
|  and affected child II-1. Which locus class      |
|  forbids that exact arrow?                       |
|  [ Was this enough? ]  [ Still stuck -> Hint 2 ] |
+--------------------------------------------------+
```

### 2.4 Shimmer Skeletons (Pedigree, Hypothesis Card, Answer Body)

```text
ANSWER BODY SHIMMER (before first word-group arrives):
+------------------------------------------------------------------------------+
|  [▓▓▓▓▓▓▓▓▓ 96px]  [▓▓▓▓▓▓▓▓▓▓▓ 120px]                  [▓▓▓▓▓ 64px]         |
|  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ (80% width, 20px H)      |
|  [▓▓▓▓▓▓▓▓▓ | ▓▓▓▓▓▓ | ▓▓▓▓///]   (CertaintyStrip skeleton, hatched unk!)    |
|  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ (96%)              |
|  ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓ (68%)                                 |
+------------------------------------------------------------------------------+

PEDIGREE CANVAS LOADING SKELETON:
  Faint rounded nodes + dashed connecting lines gently pulsing in #E8F6FD
  -> Cross-fades smoothly into actual SVG PedigreeSpec on ready.
```

### 2.5 Word-Group Streaming Rhythm

Instead of jittery character-by-character typewriter blinking, coaching replies
stream in **natural 2–4 word syntactic groups** with a soft fading arrival edge:

```text
Frame 1:  "Look closely at"
Frame 2:  "Look closely at the father-to-son"
Frame 3:  "Look closely at the father-to-son transmission [EV: I-1● -> II-1●]."
          ^^^^^^^^^^^^^^^^^^^                  ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
          already settled (opacity 1.0)        freshly arrived (140ms fade-in)
```

---

## 3. Exact Animation Curves, CSS & Tailwind Specs

### 3.1 Named Motion Curves (Locked)

| Curve Name | Cubic-Bezier / Spring | Duration | Used For |
| :--- | :--- | :--- | :--- |
| `ponder-word-swap` | `cubic-bezier(0.22, 1, 0.36, 1)` | `260ms` | Vertical cross-fade between pondering words (`y: 6px -> 0`) |
| `shimmer-sweep` | `linear` (infinite while pending) | `1600ms` | Cool ice-blue shimmer across skeletons (`#F2F7FE -> #E8F6FD -> #F2F7FE`) |
| `hint-pulse` | `cubic-bezier(0.4, 0, 0.2, 1)` | `1400ms` | Gentle radial ring breathing on hint-generation icon |
| `rationale-expand` | `cubic-bezier(0.16, 1, 0.3, 1)` | `240ms` | `"Why this step?"` accordion drawer height + opacity |
| `word-group-in` | `cubic-bezier(0.2, 0, 0, 1)` | `140ms` | Streaming word-group arrival fade |
| `replay-step-focus` | `cubic-bezier(0.16, 1, 0.3, 1)` | `420ms` | Reasoning Replay timeline marker advance & pedigree highlight |
| `replay-elim-stamp` | `cubic-bezier(0.34, 1.32, 0.64, 1)` | `300ms` | Subtle settled strike/badge when lattice eliminates a mode |

### 3.2 Production CSS Keyframes

```css
/* styles/pondering.css */
@keyframes learnShimmer {
  0%   { background-position: -220% 0; }
  100% { background-position: 220% 0; }
}

.skeleton-learn {
  background: linear-gradient(
    90deg,
    #EEF5FC 20%,
    #E0F2FE 45%,
    #F2F7FE 55%,
    #EEF5FC 80%
  );
  background-size: 220% 100%;
  animation: learnShimmer 1.6s linear infinite;
  border-radius: 6px;
}

/* Epistemic breathing ring (NOT a dizzying fast spinner) */
@keyframes hintBreath {
  0%, 100% { transform: scale(1);   box-shadow: 0 0 0 0 rgba(14, 165, 233, 0.32); }
  50%      { transform: scale(1.06); box-shadow: 0 0 0 7px rgba(14, 165, 233, 0); }
}

.hint-pulse-dot {
  width: 10px;
  height: 10px;
  border-radius: 9999px;
  background: #0EA5E9;
  animation: hintBreath 1.4s cubic-bezier(0.4, 0, 0.2, 1) infinite;
}

/* Pondering word vertical transition */
@keyframes ponderWordIn {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: translateY(0); }
}
.ponder-word {
  display: inline-block;
  animation: ponderWordIn 260ms cubic-bezier(0.22, 1, 0.36, 1) both;
}

/* Streaming word-group reveal */
@keyframes wordGroupFade {
  from { opacity: 0.15; filter: blur(1px); }
  to   { opacity: 1;    filter: blur(0); }
}
.stream-word-group {
  animation: wordGroupFade 140ms cubic-bezier(0.2, 0, 0, 1) both;
}

/* Indeterminate top progress hairline inside PonderingPanel */
@keyframes skySweep {
  0%   { transform: translateX(-100%); }
  100% { transform: translateX(260%); }
}
.ponder-progress-sweep::after {
  content: '';
  display: block;
  width: 38%;
  height: 2px;
  background: linear-gradient(90deg, transparent, #0EA5E9, #0B6B9E, transparent);
  animation: skySweep 1.3s cubic-bezier(0.4, 0, 0.2, 1) infinite;
}

/* Reduced motion override: calm static cues, zero sweeps */
@media (prefers-reduced-motion: reduce) {
  .skeleton-learn,
  .hint-pulse-dot,
  .ponder-word,
  .stream-word-group,
  .ponder-progress-sweep::after {
    animation: none !important;
    filter: none !important;
    transform: none !important;
  }
  .skeleton-learn { background: #E8F6FD; }
}
```

---

## 4. TypeScript Props & Data Contracts

```ts
// types/pondering.ts
export type CoachingPonderVerb =
  | 'Listening'
  | 'Tracing clues'
  | 'Parsing'
  | 'Honing your hint'
  | 'Weighing hypotheses'
  | 'Checking the lattice'
  | 'Eliminating impossibilities'
  | 'Peeling posteriors'
  | 'Mapping your step'
  | 'Framing feedback'
  | 'Composing check question'
  | 'Polishing explanation';

export type StepStatus = 'pending' | 'running' | 'completed' | 'skipped' | 'failed';

export interface PonderStep {
  id: string;
  seq: number;
  verb: CoachingPonderVerb;
  functionId?: string;          // e.g. "F050"
  summary: string;              // concise factual line
  status: StepStatus;
  durationMs?: number;
  whyThisStep: {
    beginner: string;
    intermediate: string;
    advanced: string;
    conceptSlug?: string;       // links to /learn/concepts/:slug
  };
  evidenceIds?: string[];
  degradedReason?: string;      // e.g. "Model unavailable; deterministic check ran"
}

export interface PonderingPanelProps {
  runId: string;
  steps: PonderStep[];
  activeVerb: CoachingPonderVerb;
  elapsedMs: number;
  status: 'streaming' | 'completed' | 'degraded' | 'failed' | 'cancelled';
  readingLevel: 'beginner' | 'intermediate' | 'advanced';
  defaultExpanded?: boolean;
  onCancel?: () => void;
  onSaveRationaleToNotebook?: (step: PonderStep) => void;
  onOpenConcept?: (slug: string) => void;
}

export interface StreamedChunk {
  id: string;
  text: string;                 // 2-4 words per chunk
  isEvidenceChip?: boolean;
  evidenceId?: string;
}

export interface HintPulseLoaderProps {
  hintLevel: 1 | 2 | 3;
  elapsedMs: number;
  phaseVerb: Extract<CoachingPonderVerb, 'Listening' | 'Checking the lattice' | 'Honing your hint' | 'Polishing explanation'>;
}
```

### 4.1 Mapping Real Backend SSE Events to Pondering Words

```ts
export function mapSseEventToVerb(
  eventType: string,
  payload: Record<string, unknown>
): CoachingPonderVerb {
  if (eventType === 'run.accepted') return 'Listening';
  if (eventType === 'entities.resolved') return 'Tracing clues';
  if (eventType === 'intent.classified') return 'Parsing';
  if (eventType === 'plan.created') return 'Weighing hypotheses';

  if (eventType === 'step.started' || eventType === 'step.completed') {
    const fnId = String(payload.function_id ?? '');
    if (fnId === 'F050') return 'Checking the lattice';
    if (fnId === 'F097') return 'Eliminating impossibilities';
    if (['F051', 'F053', 'F060'].includes(fnId)) return 'Peeling posteriors';
    if (fnId === 'LEARN_STEP_COMPARE') return 'Mapping your step';
    if (fnId === 'LEARN_HINT_SELECT') return 'Honing your hint';
    if (fnId === 'LEARN_FEEDBACK_FRAME') return 'Framing feedback';
    if (fnId === 'LEARN_CHECK_Q') return 'Composing check question';
    if (['F102', 'F103'].includes(fnId)) return 'Polishing explanation';
  }
  return 'Tracing clues';
}
```

---

## 5. Interaction Flows & Edge Cases

### 5.1 Live Verb Pacing (Anti-Flicker Rule)

Fast local functions can finish in `18ms`. If the UI switched words on every
tiny event, the header would strobe unreadable gibberish.
- **Minimum dwell time:** Keep each displayed headline verb visible for at least **`650ms`** unless the run finishes (`completed`) — queue intermediate verbs while writing every single step row immediately into the expanded trace.
- **Long step honesty:** If a single step runs `> 4.0s`, show `"Still checking the lattice (4.2 s) — complex consanguinity loop"` with an always-visible `[Cancel]` button.

### 5.2 Reconnection & `Last-Event-ID` Replay

Because the backend persists SSE events before streaming (`SequencedSink` in
`app/orchestrator/events.py`):
- On network drop, reconnect to `/runs/{run_id}/events` with `Last-Event-ID: <lastSeq>`.
- Deduplicate strictly by `seq` so **no step row ever duplicates**.
- Show subtle inline status dot: `"Reconnecting trace…"` -> clears silently once caught up.

### 5.3 Partial Failure / Degraded Mode Inside Trace

- If an optional coaching step fails (e.g., narrator timeout), mark that row amber `◐ skipped: model unavailable`, display deterministic lattice output cleanly, and let the learner continue without losing their attempt.
- If a **required** step fails (`F050`), never show half-baked conclusions — replace answer body with a clean error card + `Request ID` + `[Retry check]`.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual & Behavioural Spec |
| :--- | :--- |
| **Idle (Before run)** | No empty PonderingPanel shown. Only subtle prompt chip ready in Tutor dock. |
| **Loading (`< 120ms`)** | Immediately render `Listening` pill; delay full answer skeleton `120ms` to prevent flash on cached replays. |
| **Slow Run (`> 10s`)** | Offer `"Taking longer than usual — you can cancel and try Quick mode."` |
| **Error (`run.failed`)** | Step row turns `#DC2626` tinted `#FEE2E2` with plain human reason, `Request ID`, and `[Retry]`. |
| **Offline** | Cancel active SSE cleanly after 3 backoff attempts; display cached steps already received with badge `Trace paused — offline`. |
| **Reduced Motion** | Instant verb text swap, flat `#E8F6FD` static skeleton blocks, solid sky-cyan dot instead of breathing pulse, instant accordion toggle. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action | Context |
| :--- | :--- | :--- |
| `Alt+T` | Expand / collapse active `PonderingPanel` trace | Global (when reply visible) |
| `Enter` / `Space` | Toggle `"Why this step?"` rationale on focused step row | Expanded trace |
| `ArrowUp` / `ArrowDown` | Move between step rows inside trace | Expanded trace |
| `Ctrl+.` | Cancel active streaming run | While run streaming |

---

## 8. WCAG 2.2 AA Rules

- **Polite live-region throttling (SC 4.1.3):** Do NOT announce every `100ms` timer tick or every word-group delta! Use an `aria-live="polite"` region that announces **only phase milestones** (e.g., `"Checking the lattice"`, `"Hint 1 unlocked"`, `"Reasoning complete in 3.8 seconds."`).
- **Disclosure semantics:** Both the `PonderingPanel` header and each `"Why this step?"` trigger use `<button aria-expanded="..." aria-controls="...">`.
- **Contrast of shimmer & muted step times:** Step timestamps use `ink-600` (`#4A5A70`, 7.0:1) rather than faint gray; completed checkmark uses `#0F766E` (`5.4:1`).
- **Pause/no-flash compliance (SC 2.3.1):** Zero blinking faster than 1 Hz; shimmer sweep moves softly over `1.6s`.

---

## 9. Backend API & Streaming Integration

| Feature | Endpoint / Event | Notes |
| :--- | :--- | :--- |
| Start coaching/check run | `POST /conversations/{id}/runs` | Requires `Idempotency-Key` header; returns `202` + `run_id` |
| Stream pondering events | `GET /runs/{run_id}/events` | SSE with `Last-Event-ID` & `after_seq`; client disconnect never cancels server run |
| Cancel running check | `POST /runs/{run_id}/cancel` | Emits terminal `run.cancelled` event |
| Fetch rationale copy per level | `GET /api/learn/v1/rationales/{functionId}` | Returns `beginner`/`intermediate`/`advanced` explanations (New Learning State Service #3) |
| Check step result persistence | `POST /api/learn/v1/attempts/{id}/check` | Maps student steps to `LEARN_STEP_COMPARE` events |

---

## 10. Concrete SSE Event Frame Examples & Reading-Level Rationale Matrix

### 10.1 Sample SSE Stream (`GET /runs/run_01JF9/events`)

```text
id: 1
event: run.accepted
data: {"run_id":"run_01JF9","mode":"predict","case_id":"SYN-014","ledger_version":3}

id: 2
event: plan.created
data: {"intent":"check_reasoning","functions":["F050","F097","F060","LEARN_STEP_COMPARE","F102"],"estimated_ms":3200}

id: 3
event: step.started
data: {"step_id":"s3","function_id":"F050","label":"Checking the lattice"}

id: 4
event: step.completed
data: {"step_id":"s3","function_id":"F050","duration_ms":1084,"summary":"Tested R1-R9 on 3 trios; eliminated XLD/XLR"}

id: 5
event: step.started
data: {"step_id":"s4","function_id":"F060","label":"Peeling posteriors"}

id: 6
event: narration.delta
data: {"chunk_id":"c12","text":"Father-to-son transmission rules out","is_final":false}

id: 7
event: run.completed
data: {"run_id":"run_01JF9","elapsed_ms":3812,"degraded":false}
```

### 10.2 Example `"Why this step?"` Copy Across All 3 Reading Levels

| Level | Copy Rendered for `Peeling posteriors` (`F060`) |
| :--- | :--- |
| **Beginner** | "Some relatives were never tested (`◌///`). We carefully pass probability clues from tested family members to figure out the odds for untested ones." |
| **Intermediate** | "Likelihood peeling propagates Mendelian transmission probabilities across untested nodes so we get a valid carrier posterior **range** instead of a wild guess." |
| **Advanced** | "Elston-Stewart likelihood peeling sums over unobserved genotype configurations conditioned on the surviving lattice hypotheses, penetrance curve, and age priors." |

### 10.3 Skeleton Timing & Anti-Flash Policy

```text
0ms   – 119ms  : Render immediate cached view or quiet "Listening" pill (NO giant shimmer!)
120ms – 3999ms : Show cool ice-blue .skeleton-learn + active pondering word (650ms min dwell)
4000ms – 9999ms: Append calm elapsed explanation ("Complex loop — still checking...")
>= 10000ms     : Show gentle escape hatch: "[ Cancel & try Quick mode ]"
```

### 10.4 Error State Card Inside Tutor Dock (`run.failed`)

```text
+----------------------------------------------------------------------+
| [!] Could not finish checking this step              Req: req_9a4f2c |
|                                                                      |
| Reason: The reasoning engine timed out while peeling a large loop.   |
| Your worksheet draft and hint tokens are untouched!                  |
|                                                                      |
| [ Retry check ]   [ Switch to Quick mode ]   [ Copy Request ID ]     |
+----------------------------------------------------------------------+
```

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **No Fake Theatrical Delays:** Never artificially sleep `3 seconds` on a `50ms` deterministic check just to look "smart." Dwell only on the displayed headline word *if* animating transitions, never block the answer!
2. **No Generic Spinners Alone:** Never render a bare spinning wheel with `"Loading..."` when we know the exact step name.
3. **No Jittery 1-Character Typewriter:** Always group into `2–4` word chunks to keep reading smooth and prevent layout thrash.
4. **No Screen-Reader Spam:** Never bind `aria-live="assertive"` to streaming text deltas.
5. **No Hidden Cancel Control:** Users can abort any run exceeding `1s` with one click.
6. **No Technical Stack Traces in Coaching Copy:** Never write `"Executing asyncpg pool query / pydantic validation"`; translate to `"Tracing clues"` and `"Checking the lattice"`.
7. **No Playful Joke Loading Lines:** Avoid `"Reticulating splines..."` or `"Asking the DNA gods..."` — keep tone warm, scholarly, and grounded in genetics.
8. **No Auto-Expanding Huge Traces by Default:** Keep `PonderingPanel` collapsed cleanly to 1 header line during normal chat so answers remain scannable, remembering user's expand preference.
9. **No Duplicate Steps on SSE Reconnect:** Deduplicate strictly by monotonic `seq`.
10. **No Clipped `"Why this step?"` Content:** Animate accordion via `grid-template-rows: 0fr -> 1fr`, never hardcoded `max-height: 120px`.

---

## 12. QA & Verification Checklist

- [ ] All 12 locked coaching words render correctly from mapped SSE events with zero typos.
- [ ] Rapid `20ms` mock runs still settle smoothly without flickering unreadable verb swaps.
- [ ] Expanding `"Why this step?"` respects the student's `readingLevel` (`beginner`/`intermediate`/`advanced`).
- [ ] Simulated SSE disconnect mid-stream reconnects using `Last-Event-ID` with zero duplicated step rows.
- [ ] `prefers-reduced-motion: reduce` turns off shimmer sweeps, breathing dot, and word blur completely.
- [ ] Screen reader announces start, major phase shift, and completion cleanly without reading every timer digit.
- [ ] `run.failed` card leaves learner's hint budget and worksheet draft completely intact.
