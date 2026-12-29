# 05 — Thinking States, PonderingPanel & Loading UX (GenInherit Care)

> **Portal**: GenInherit Care (Clinician full trace & Family calm simplified progress)
> **Scope**: Signature live reasoning UX — all 21 stage-mapped thinking verbs (`Listening` through `Finalizing`), rotating micro-copy pools, orbital & pulse SVG indicators, `PonderingPanel` collapsed/expanded choreography, SSE persist-first step row morphing, shimmer skeleton system, elapsed & ETA timers, cancel/reconnect/replay UX, degraded-mode honesty, and reduced-motion parity.
> **Ideology**: Clinicians must **see the engine think without feeling anxious or misled**—every spinning dot corresponds to real deterministic SSE work (`step.started` / `step.completed`), never fake delay theater.
> **Backend anchor**: `POST /v1/conversations/{id}/runs`, `GET /v1/runs/{id}/events?after_seq=0`, `Last-Event-ID`, `POST /v1/runs/{id}/clarify`, `POST /v1/runs/{id}/cancel`, all **16 persist-first SSE events**, `F001–F105` real trace titles.

---

## 1. Visual Architecture of `PonderingPanel`

The `PonderingPanel` sits directly at the top of every streaming assistant answer (and collapses cleanly to a crisp single-line provenance strip once `run.completed` arrives).

### 1.1 Three Live Visual States

```text
STATE A — COLLAPSED (Live / Active)
+---------------------------------------------------------------------------------------------------+
| (◔)  Weighing inheritance patterns...                  [5/7 steps]   [03.4 s]  [Stop]  [Expand ▾] |
|      ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░  F050 · moi_falsification_lattice                       |
+---------------------------------------------------------------------------------------------------+

STATE B — EXPANDED (Live Trace with Step Row Morphing)
+---------------------------------------------------------------------------------------------------+
| (◔)  Peeling genotypes across pedigree...              [5/7 steps]   [04.8 s]  [Stop]  [Collapse▴]|
|---------------------------------------------------------------------------------------------------|
|  ✓  F003  Understanding what you are asking               0.08 s   Distilled                      |
|  ✓  F004  Identifying the people, genes and variants      0.11 s   III-1, LMNA · c.1621C>T        |
|  ✓  F013  Reading the verified family ledger              0.14 s   v7 · 14 members                |
|  ✓  F050  Weighing inheritance patterns against evidence  0.62 s   4 modes checked                |
|  ◉  F051  Estimating carrier probabilities (untested)     1.94 s   Peeling genotypes...  ← LIVE   |
|  ○  F063  Drafting structured deduction                      —     Queued                         |
|  ○  F065  Auditing the draft against genetics rules          —     Queued                         |
|  ○  F084  Choosing the smallest settling test                —     Queued                         |
|---------------------------------------------------------------------------------------------------|
|  [i] Live stream · seq #14 · persisted first (replay-safe)        Last heartbeat: 1.2s ago        |
+---------------------------------------------------------------------------------------------------+

STATE C — COMPLETED (Collapsed Calm Summary; click to expand full timing trace)
+---------------------------------------------------------------------------------------------------+
| [✓] Thought for 6.1 s · 7 functions · 0 violations · v7                 [Why this plan?] [Trace ▾]|
+---------------------------------------------------------------------------------------------------+
```

### 1.2 Family Mode Translation (Simplified & Warm)
In `PATIENT_MEDIATED` Family mode, **never** display F-numbers, `lattice`, `peeling`, or elapsed milliseconds. Replace with one serene card:

```text
+----------------------------------------------------------------------+
|  (◔)  Checking what your care team shared with you...                |
|       ▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░                              |
|       Usually takes just a few seconds.                              |
+----------------------------------------------------------------------+
```

---

## 2. The Complete 21-Word Thinking / Pondering Vocabulary

Every single word below is **strictly mapped** to real backend SSE phases and `F001–F105` functions—zero generic AI fluff like *"Summoning magic"* or *"Thinking deeply"*. Words cycle smoothly every **`2.4s`** *only* while that stage remains active (`opacity` + subtle `2px` vertical crossfade, zero jitter), giving clinicians rich, precise awareness of the real computation underway.

| # | Thinking Word | Pipeline Stage | SSE Event / Trigger | Mapped Backend Functions | Rotating Micro-Copy Pool (3 variants per verb) |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | **Listening** | Intake & Guard | `run.started` | `F001`, `F002`, `F007`, `F008` | • *"Listening to your question and checking workspace scope..."*<br>• *"Listening carefully — verifying role & consent rules..."*<br>• *"Listening while screening request boundaries..."* |
| 2 | **Distilling** | Intent Class | `phase.started` (`classify`) | `F003` (`classify_intent`) | • *"Distilling your question into an analysis intent..."*<br>• *"Distilling clinical focus and target outcome..."*<br>• *"Distilling whether this needs deduction, risk, or review..."* |
| 3 | **Parsing** | Entity Extraction | `entities.resolved` | `F004` (`extract_entities`) | • *"Parsing people, genes, variants, and phenotypes..."*<br>• *"Parsing HGVS notation and pedigree member labels..."*<br>• *"Parsing references against your current selection..."* |
| 4 | **Scoping** | Context & Consent | `phase.started` (`context`) | `F005`, `F010`, `F024`, `F099` | • *"Scoping strictly to family record and ledger version..."*<br>• *"Scoping visible records to your clinician permissions..."*<br>• *"Scoping admissibility gates before running analyses..."* |
| 5 | **Gathering** | Ledger Retrieval | `step.started` (`READ`) | `F013–F021`, `F076` | • *"Gathering verified ledger records and assay scopes..."*<br>• *"Gathering untested relatives and documented features..."*<br>• *"Gathering variant evidence tiers from the snapshot..."* |
| 6 | **Tracing** | Graph & Paths | `step.started` (`graph`) | `F017`, `F025`, `F029`, `F034` | • *"Tracing provenance chains across the family graph..."*<br>• *"Tracing relationship paths between selected relatives..."*<br>• *"Tracing local subpedigree around the proband..."* |
| 7 | **Indexing** | Normalization | `step.started` (`norm`) | `F035–F042`, `F082` | • *"Indexing variants to MANE Select reference transcripts..."*<br>• *"Indexing ClinVar, gnomAD, and HPO lookups..."*<br>• *"Indexing genome build coordinates and homology risks..."* |
| 8 | **Cross-checking** | Conflicts & Integrity | `step.started` (`VERIFY`) | `F022`, `F026`, `F032`, `F038` | • *"Cross-checking labs to separate notation from true conflicts..."*<br>• *"Cross-checking pedigree integrity rules (R1–R9)..."*<br>• *"Cross-checking parentage and look-alike gene regions..."* |
| 9 | **Honing** | Plan Selection | `plan.created` | `F012`, `F068`, `F090` | • *"Honing the smallest set of analyses to answer this..."*<br>• *"Honing the execution graph and chart selection..."*<br>• *"Honing parameters for the chosen model rung..."* |
| 10 | **Weighing** | Falsification Lattice | `step.started` (`F050`) | `F047`, `F048`, `F050`, `F054–F059` | • *"Weighing inheritance patterns against every fact..."*<br>• *"Weighing AD, AR, X-linked, and mitochondrial compatibility..."*<br>• *"Weighing de novo, mosaicism, and imprinting possibilities..."* |
| 11 | **Eliminating** | Rule-Out Pruning | `step.started` (`F050`, `F064`) | `F050`, `F064` (`decode_masks`) | • *"Eliminating modes ruled out by hard falsifiers..."*<br>• *"Eliminating unsupported claims via decode masks..."*<br>• *"Eliminating impossible transmissions from candidates..."* |
| 12 | **Peeling** | Genotype Peeling | `step.started` (`F051`) | `F027`, `F028`, `F051`, `F052` | • *"Peeling genotypes through loops to estimate carrier odds..."*<br>• *"Peeling marginal posteriors for untested relatives..."*<br>• *"Peeling obligate-carrier constraints across generations..."* |
| 13 | **Calibrating** | Risk & Age Bounds | `step.started` (`calib`) | `F049`, `F053`, `F060`, `F067`, `F072` | • *"Calibrating probabilities for age and penetrance..."*<br>• *"Calibrating recurrence intervals with explicit bounds..."*<br>• *"Calibrating confidence against evidence completeness..."* |
| 14 | **Drafting** | Tier-2 Structured Gen | `step.started` (`INFER`) | `F061`, `F062`, `F063` | • *"Drafting a structured deduction from the lattice..."*<br>• *"Drafting candidate explanations with the family adapter..."*<br>• *"Drafting concise reasoning anchored to verified nodes..."* |
| 15 | **Auditing** | Rule Verification | `step.started` (`F065`) | `F065` (`self_verify_audit`) | • *"Auditing the draft against genetics invariants..."*<br>• *"Auditing every claim for unsupported certainty..."*<br>• *"Auditing conclusions against the falsification lattice..."* |
| 16 | **Reconciling** | Repair Pass | `step.started` (`F066`) | `F066` (`repair_pass`), `F074` | • *"Reconciling draft conflicts with Tier-1 overrides..."*<br>• *"Reconciling edge discrepancies before composing..."*<br>• *"Reconciling non-genetic phenocopy considerations..."* |
| 17 | **Verifying** | Citation & Wording | `step.started` (`F102–F103`) | `F102`, `F103` | • *"Verifying every statement carries a source citation..."*<br>• *"Verifying wording matches the true certainty band..."*<br>• *"Verifying unknown is never phrased as negative..."* |
| 18 | **Composing** | Narrative Synthesis | `narrative.delta` (start) | `F088`, `F100`, `F101` | • *"Composing a concise, defensible clinical summary..."*<br>• *"Composing next-step discussion points from results..."*<br>• *"Composing de-identified narrative around key evidence..."* |
| 19 | **Framing** | Visual Rendering | `visual.ready` | `F091–F098` | • *"Framing the pedigree view and uncertainty overlays..."*<br>• *"Framing competing explanations and test rankings..."*<br>• *"Framing accessible charts with data-table twins..."* |
| 20 | **Polishing** | Formatting & Safety | `answer.ready` (prep) | `F006`, `F099`, `F103` | • *"Polishing plain-language headers and uncertainty chips..."*<br>• *"Polishing visual alignment and citation links..."*<br>• *"Polishing role-filtered wording before display..."* |
| 21 | **Finalizing** | Audit & Commit | `run.completed` (prep) | `F104`, `F105` (`audit_logger`) | • *"Finalizing the answer and logging the audit record..."*<br>• *"Finalizing run trace hashes and provenance links..."*<br>• *"Finalizing — ready to review..."* |

### 2.1 Verb Rotation Rules
- **Minimum dwell**: Never swap verbs faster than `1.4s` (even if 4 fast `READ` steps finish in `0.2s`!) to avoid frantic flashing text.
- **Priority override**: Higher-cognitive deterministic steps (`Peeling`, `Weighing`, `Auditing`, `Reconciling`) preempt generic `Gathering` immediately.
- **Deterministic honesty**: If `MODEL_MODE` degrades (`F063`/`F066`/`F100` skipped), never display `Drafting` or `Polishing`—skip straight to `Composing` with micro-copy *"Composing deterministic template summary (model offline)..."*.

---

## 3. Custom SVG Orbital & Pulse Indicators

All indicators stay strictly within the locked Care blue palette (`#1252B8`, `#2F7BEA`, `#C9DEFB`, `#EBF3FF`). No rainbow spinners!

### 3.1 Primary Orbital Indicator (`20×20px` SVG — Active Thinking)
An outer hairline orbit ring, a `#2F7BEA` primary orbital bead circling clockwise (`1.6s`), and a subtle inner core dot pulsing opacity gently (`0.55 → 1.0`).

```svg
<svg class="ponder-orbital" width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">
  <circle cx="10" cy="10" r="8" fill="none" stroke="#C9DEFB" stroke-width="1.5" />
  <g class="ponder-orbital__arm">
    <circle cx="10" cy="2" r="2.2" fill="#2F7BEA" />
    <path d="M 10 2 A 8 8 0 0 1 17.5 7.2" fill="none" stroke="#1252B8" stroke-width="1.8" stroke-linecap="round" />
  </g>
  <circle class="ponder-orbital__core" cx="10" cy="10" r="2.6" fill="#1252B8" />
</svg>
```

### 3.2 Step Row Status Micro-Glyphs (`16×16px`)

```text
  QUEUED           RUNNING (pulse)        COMPLETED           SKIPPED             FAILED
    ( )              (◉) + ripple           (✓)                 (–)                 (!)
  #DCE5F1           #2F7BEA halo           #0D9488             #7A8798             #DC2626
  ring only         solid #1252B8          teal check          dash + muted        amber/red mark
```

- **State morph**: When a step flips `running -> completed`, the `#2F7BEA` orbital ring shrinks seamlessly (`140ms`) and strokes draw the teal `#0D9488` checkmark via `stroke-dashoffset`.
- **Failure / degradation**: If a degradable step (`F039–F042`, `F063`, `F100`) fails or skips, morph to muted `–` (`step.skipped`) or amber `!` with plain one-line fallback note (*"Used template narrator"*).

---

## 4. Persist-First SSE Event Mapping (All 16 Event Types)

The backend emits **16 canonical event types** committed to `run_events(run_id, seq)` first under lock. The UI tracks `lastSeq` in memory for gap-free replay via `Last-Event-ID`.

| # | SSE Event | UI State Transition in `PonderingPanel` & Thread |
| :-: | :--- | :--- |
| 1 | `run.started` | Mounts `PonderingPanel`, starts `00.0s` timer, displays **Listening** verb, sets `Stop` active. |
| 2 | `phase.started` | Shifts primary verb pool (`Distilling` / `Scoping` / etc.) and updates subtle phase chip. |
| 3 | `entities.resolved` | Displays resolved chips (`@III-1`, `#LMNA`) directly under header bar; sets **Parsing** badge. |
| 4 | `clarification.requested` | Pauses timer, morphs panel to warm blue inline question card with **clickable option chips** (`POST /v1/runs/{id}/clarify`). |
| 5 | `plan.created` | Populates ordered step skeleton rows (`queued`), shows `N functions` meter and `PlanCard` hash. |
| 6 | `step.started` | Morphs matching row to **Running** (`pulse`), updates active verb, starts row stopwatch. |
| 7 | `step.completed` | Morphs row to teal `✓`, locks tabular duration (`0.62 s`), increments `completed/total` progress track. |
| 8 | `step.failed` | Marks row red `!` (or amber if degradable fallback exists); preserves safe redacted error code. |
| 9 | `step.skipped` | Marks row muted `–` (`Skipped — cache hit` or `Degraded mode fallback`); keeps trace honest. |
| 10 | `visual.ready` | Mounts `ChartFrame` skeleton-to-SVG slot smoothly inside Answer card; flashes **Framing** verb. |
| 11 | `narrative.delta` | Streams text **word-group by word-group** (`3–5` words, `160ms` opacity fade); auto-scrolls *only if user is within 80px of bottom*. |
| 12 | `answer.ready` | Unlocks full `CertaintyStrip`, `EvidenceChips`, and `What would change this` strip. |
| 13 | `run.completed` | Stops timer, flashes **Finalizing** (`250ms`), collapses `PonderingPanel` smoothly into calm `Thought for 6.1 s · 7 functions` bar. |
| 14 | `run.failed` | Halts orbital ring, shows calm RFC 9457 error panel with `request_id`, partial completed steps kept inspectable, and `Retry run` button. |
| 15 | `run.cancelled` | Stops timer, keeps completed step results marked `Cancelled at step 5/7`, shows `Re-run` action. |
| 16 | `heartbeat` | Silent keep-alive updating subtle `"Last heartbeat: Xs ago"` dot inside expanded panel; warns if `> 12s` silent. |

> **Security invariant**: Step rows **never** render raw function inputs or outputs—only `function_id`, redacted `trace_title`, `status`, and `duration_ms`, matching the backend's strict SSE redaction contract.

---

## 5. Exact CSS / Tailwind Specs (Motion, Shimmer & Timer)

```css
@keyframes ponder-spin {
  to { transform: rotate(360deg); }
}
@keyframes ponder-core-pulse {
  0%, 100% { opacity: 0.55; transform: scale(0.9); }
  50%      { opacity: 1;    transform: scale(1.08); }
}
@keyframes step-ripple {
  0%   { box-shadow: 0 0 0 0 rgba(47, 123, 234, 0.36); }
  100% { box-shadow: 0 0 0 6px rgba(47, 123, 234, 0); }
}
@keyframes skeleton-shimmer {
  0%   { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
@keyframes verb-swap-in {
  from { opacity: 0; transform: translateY(4px); }
  to   { opacity: 1; transform: translateY(0); }
}

.ponder-orbital__arm {
  transform-origin: 10px 10px;
  animation: ponder-spin 1.5s linear infinite;
}
.ponder-orbital__core {
  transform-origin: 10px 10px;
  animation: ponder-core-pulse 1.8s ease-in-out infinite;
}
.ponder-panel {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  overflow: hidden;
  transition: border-color var(--dur-base) var(--ease-clinical);
}
.ponder-panel[data-status="running"] {
  border-color: var(--brand-200);
  background: linear-gradient(180deg, #F8FBFF 0%, #FFFFFF 100%);
}
.ponder-verb {
  display: inline-block;
  color: var(--brand-900);
  font-weight: 600;
  animation: verb-swap-in 180ms var(--ease-clinical);
}
.ponder-progress-track {
  height: 2px;
  width: 100%;
  background: var(--brand-50);
  overflow: hidden;
}
.ponder-progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--brand-700), var(--brand-500));
  transition: width 240ms var(--ease-clinical);
}
.step-row[data-state="running"] .step-dot {
  background: var(--brand-700);
  animation: step-ripple 1.4s ease-out infinite;
}
.skeleton-block {
  background: linear-gradient(90deg, #EEF4FC 25%, #F8FBFF 50%, #EEF4FC 75%);
  background-size: 200% 100%;
  border-radius: 6px;
  animation: skeleton-shimmer 1.5s linear infinite;
}
.narrative-word-group {
  display: inline;
  animation: verb-swap-in 160ms var(--ease-clinical);
}
.elapsed-timer {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums lining-nums;
  font-size: 12px;
  color: var(--ink-600);
  min-width: 48px;
  text-align: end;
}

/* Full reduced-motion parity */
@media (prefers-reduced-motion: reduce) {
  .ponder-orbital__arm,
  .ponder-orbital__core,
  .step-row[data-state="running"] .step-dot,
  .skeleton-block,
  .ponder-verb,
  .narrative-word-group {
    animation: none !important;
  }
  .ponder-progress-fill {
    transition: none !important;
  }
  .skeleton-block {
    background: #EEF4FC;
  }
}
```

---

## 6. TypeScript Prop & Data Contracts

```ts
export type ThinkingVerb =
  | 'Listening' | 'Distilling' | 'Parsing' | 'Scoping' | 'Gathering'
  | 'Tracing' | 'Indexing' | 'Cross-checking' | 'Honing' | 'Weighing'
  | 'Eliminating' | 'Peeling' | 'Calibrating' | 'Drafting' | 'Auditing'
  | 'Reconciling' | 'Verifying' | 'Composing' | 'Framing' | 'Polishing'
  | 'Finalizing';

export type SseEventType =
  | 'run.started' | 'phase.started' | 'entities.resolved' | 'clarification.requested'
  | 'plan.created' | 'step.started' | 'step.completed' | 'step.failed' | 'step.skipped'
  | 'visual.ready' | 'narrative.delta' | 'answer.ready' | 'run.completed'
  | 'run.failed' | 'run.cancelled' | 'heartbeat';

export interface RunStepRow {
  functionId: string;                 // e.g. 'F050'
  traceTitle: string;                 // Server-provided redacted title from REGISTRY.md
  status: 'queued' | 'running' | 'completed' | 'failed' | 'skipped';
  startedAtMs?: number;
  durationMs?: number;
  note?: string;                      // Safe metadata only (e.g. 'cache hit' / 'fallback')
  degradable?: boolean;
}

export interface ClarificationPrompt {
  question: string;
  options: Array<{ id: string; label: string; hint?: string }>;
  allowCustomText: boolean;
}

export interface PonderingPanelProps {
  runId: string;
  status: 'connecting' | 'running' | 'awaiting_clarification' | 'cancelling' | 'completed' | 'failed' | 'cancelled';
  expanded: boolean;
  onToggleExpand: () => void;
  activeVerb: ThinkingVerb;
  activeMicroCopy: string;
  steps: RunStepRow[];
  resolvedEntities: Array<{ kind: 'person' | 'gene' | 'variant' | 'hpo'; label: string }>;
  elapsedMs: number;
  lastSeq: number;
  lastHeartbeatAtMs: number | null;
  connectionState: 'live' | 'reconnecting' | 'offline';
  clarification?: ClarificationPrompt;
  familyMode?: boolean;               // Hides F-numbers, ms, and technical verbs
  onCancel: () => void;
  onClarify: (choiceId: string) => void;
  onRetry: () => void;
}
```

### 6.1 Shimmer Skeleton Presets Matrix

| Surface | Skeleton Shape | Reserved Min-Height (`CLS = 0`) |
| :--- | :--- | :-: |
| Answer headline + `CertaintyStrip` | 1 pill (`72%`) + `8px` segmented bar | `58px` |
| Narrative paragraph block | 3 lines (`100%`, `94%`, `62%`) | `64px` |
| `ChartFrame` / Pedigree visual | Rounded `10px` box + faint node wireframe hint | `280px` |
| `HypothesisCard` pair | 2 side-by-side bento frames | `168px` |
| Step trace row (before `plan.created`) | 4 slim `24px` pill rows | `124px` |

---

## 7. Elapsed Timer, Cancel, Clarification & Reconnect UX

### 7.1 Elapsed Timer Thresholds (Honest Expectations)
- `0.0 – 8.0 s`: Normal blue progress, verb rotates every `2.4s`, timer counts `100ms` ticks (`03.4 s`).
- `8.0 – 20.0 s`: Subtle helper note appends inside expanded panel: *"Running thorough peeling / model verification — usually finishes in 10–20 s."*
- `> 20.0 s`: Switches timer pill to `#FEF3C7` soft amber tint + message *"Taking longer than usual — you can keep browsing other tabs; this run continues in the background."*

### 7.2 Cooperative Cancel Flow
1. User clicks **`Stop`** (or presses `Escape` while composer empty & panel focused).
2. Client calls `POST /v1/runs/{run_id}/cancel` with optimistic label swap to **`Stopping...`** (spinner disabled to prevent double clicks).
3. Server responds `cancelling` or `cancelled`, emits `run.cancelled` SSE.
4. Panel retains already-completed step rows with teal checkmarks, stamps remaining rows `Cancelled`, and shows `[Re-run question]`.

### 7.3 Disconnect & Seamless Gap-Free Replay
Because every backend SSE event is persisted in `run_events(run_id, seq)` first:
1. If network drops (laptop lid close, clinic Wi-Fi blip), `EventSource`/fetch reader enters **`reconnecting`** (`exponential backoff: 0.5s, 1s, 2s, 4s, max 10s`).
2. Inline subtle hairline strip reads: *"Connection hiccup — reconnecting & catching up from event #14..."* (does **not** wipe already streamed words!).
3. Reconnect sends `GET /v1/runs/{run_id}/events?after_seq=14` + `Last-Event-ID: 14`.
4. Missed events replay atomically in order, deduplicated by `seq` ID, resuming the live tail smoothly.
5. After 5 failed retries (or `navigator.onLine === false`), shows **`offline`** notice with manual `[Reconnect now]` button.

---

## 8. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Behaviour |
| :--- | :--- |
| **Connecting (`0–300ms`)** | Displays **Listening** with subtle orbital indicator and `Connecting...` before `run.started` arrives. |
| **Awaiting Clarification** | Freezes timer, replaces progress bar with soft `#EBF3FF` interactive prompt: *"Which relative do you mean?"* with pill options (`III-1 · male proband`, `III-2 · sister`). |
| **Degraded Mode Run** | Adds pill `Deterministic` beside verb; skipped LLM steps display muted `– Model unavailable · deterministic output used`. |
| **Hard Run Failure (`run.failed`)** | Preserves completed trace rows, highlights failing step in red, displays RFC 9457 `title` + `request_id` + `[Retry]` + `[Copy diagnostics]`. |
| **Reduced Motion** | Orbital freezes to crisp static concentric emblem (`●` inside `#C9DEFB` ring), progress fill jumps cleanly per completed step, shimmer skeletons render solid `#EEF4FC`, narrative appends cleanly per chunk without vertical slide. |

---

## 9. Keyboard Shortcuts

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| `Space` / `Enter` | Focused `PonderingPanel` header | Toggle expanded ↔ collapsed live trace |
| `Escape` | Active running `PonderingPanel` | Prompt / trigger cooperative cancel (`Stop`) |
| `1`–`5` | Clarification card focused | Select corresponding clarification option chip immediately |
| `Alt+T` | Global (inside Chat) | Toggle expand/collapse on the most recent `PonderingPanel` |

---

## 10. WCAG 2.2 AA Rules

- **Polite Live Region throttling**: Never attach `aria-live="polite"` to the `100ms` timer or individual `narrative.delta` chunks! Attach one `aria-live="polite"` announcer that speaks **only major transitions**: `"Analysis started"`, `"Weighing inheritance patterns, step 4 of 7"`, `"Clarification needed"`, `"Answer complete in 6.1 seconds"`, `"Run failed"`.
- **Progress semantics**: Progress bar carries `role="progressbar" aria-valuemin={0} aria-valuemax={totalSteps} aria-valuenow={completedSteps} aria-label="Analysis steps completed"`.
- **Focus stability**: Collapsing `PonderingPanel` automatically on `run.completed` must **never** yank focus away from a button or link the user clicked—keep focus inside the same toggle button if currently focused.
- **Stop button contrast & target**: Minimum `32px` hit area, `#991B1B` hover contrast on soft danger tint, clear `aria-label="Stop current analysis run"`.

---

## 11. Backend API & Function Mappings

| UX Mechanism | Exact Endpoint / Contract | Backend Guarantees |
| :--- | :--- | :--- |
| Start streaming run | `POST /v1/conversations/{id}/runs` + `Idempotency-Key` | Returns `202 {run_id, status, status_url, events_url, replayed}`; `422 E_IDEMPOTENCY` on body mismatch |
| Persist-first SSE replay | `GET /v1/runs/{run_id}/events?after_seq={n}` | Accepts `Last-Event-ID`; emits `run_events(run_id, seq)` in order + heartbeats |
| Clarification resume | `POST /v1/runs/{run_id}/clarify` (`{choice}`) | Resumes run from `awaiting_clarification` state |
| Cooperative cancel | `POST /v1/runs/{run_id}/cancel` | Transitions run to `cancelling` / `cancelled` cleanly |
| Fetch final bundle | `GET /v1/runs/{run_id}/answer` | Returns decrypted role-filtered `AnswerBundle` |
| Step labels | `GET /v1/registry` | Authoritative `Trace Title` column from `REGISTRY.md` (`F001–F105`) |

---

## 12. Anti-Patterns to Avoid

1. **NO fake artificial delays ("sleep 400ms per verb")**: Complete fast deterministic answers immediately; never manufacture wait time to look smart.
2. **NO whimsical / anthropomorphic copy**: Ban *"Brewing insights"*, *"Consulting my crystal ball"*, *"Thinking hard..."*. Use only the 21 clinical stage verbs.
3. **NO flashing word changes (`< 1.4s`)**: Hold the current thinking word steady enough to actually be read.
4. **NO wiping streamed words on SSE reconnect**: Always resume seamlessly from `lastSeq` using `Last-Event-ID`.
5. **NO `aria-live` spam on timers or token deltas**: Causes unusable screen-reader chatter during clinical work.
6. **NO auto-scrolling over a user reading upward**: Pause auto-scroll whenever scroll distance from bottom exceeds `80px`; display a subtle `"↓ New text"` pill instead.
7. **NO leaking inputs/outputs in trace step rows**: Display redacted trace titles, F-IDs, status, and duration only.
8. **NO hiding degraded mode behind normal verbs**: Never say *"Drafting with model"* when the backend actually fell back to `F101 template_narrator`.
9. **NO dropping `Idempotency-Key` on run submission**: Always attach a UUIDv4 key so double-clicks or flaky clinic Wi-Fi never spawn duplicate runs.
10. **NO showing `F051`/`04.8s`/millisecond noise in Family mode**: Keep invited family members' wait screen warm, calm, and plain-language.

---

## 13. Canonical Persist-First SSE Wire Trace Example

Below is an exact real-world streaming trace for *"How did III-1 inherit this?"* demonstrating `seq` IDs, redacted step payloads, and word-group streaming:

```text
id: 1
event: run.started
data: {"conversation_id":"cnv_01J8","run_id":"run_01J9","role":"CLINICIAN"}

id: 2
event: phase.started
data: {"phase":"classify","verb":"Distilling"}

id: 3
event: entities.resolved
data: {"entities":[{"kind":"person","label":"III-1"},{"kind":"gene","label":"LMNA"}]}

id: 4
event: plan.created
data: {"plan_hash":"sha256:c18e...4b22","steps":[{"function_id":"F013","trace_title":"Reading the verified family ledger"},{"function_id":"F050","trace_title":"Weighing inheritance patterns against the evidence"},{"function_id":"F051","trace_title":"Estimating carrier probabilities for untested relatives"},{"function_id":"F063","trace_title":"Asking the model to draft a structured deduction"},{"function_id":"F065","trace_title":"Auditing the draft against genetics rules"},{"function_id":"F084","trace_title":"Choosing the smallest test that would settle this"},{"function_id":"F091","trace_title":"Drawing the family tree"}]}

id: 5
event: step.started
data: {"function_id":"F050"}

id: 6
event: step.completed
data: {"function_id":"F050","duration_ms":620,"note":"4 modes evaluated"}

id: 7
event: step.started
data: {"function_id":"F051"}

id: 8
event: heartbeat
data: {"ts":"2026-12-29T18:14:09Z"}

id: 9
event: step.completed
data: {"function_id":"F051","duration_ms":1940,"note":"posteriors calibrated"}

id: 10
event: visual.ready
data: {"chart_type":"pedigree","function_id":"F091","spec_ref":"vis_ped_01"}

id: 11
event: narrative.delta
data: {"chunk":"X-linked recessive and autosomal dominant "}

id: 12
event: narrative.delta
data: {"chunk":"de novo remain compatible (UNRESOLVED, margin 0.09)."}

id: 13
event: answer.ready
data: {"bundle_ref":"ans_01J9","certainty":{"observed":6,"inferred":3,"unknown":2}}

id: 14
event: run.completed
data: {"duration_ms":6100,"audit_id":"aud_77f2"}
```

---

## 14. Reference Verb-Rotation Hook (`usePonderingVerb.ts`)

```ts
export function usePonderingVerb(
  serverVerb: ThinkingVerb,
  pool: string[],
  isRunning: boolean,
  minDwellMs = 1400,
  rotateEveryMs = 2400
): { verb: ThinkingVerb; microCopy: string } {
  const [displayed, setDisplayed] = React.useState(serverVerb);
  const [poolIndex, setPoolIndex] = React.useState(0);
  const lastSwapRef = React.useRef<number>(Date.now());

  React.useEffect(() => {
    if (!isRunning || serverVerb === displayed) return;
    const elapsed = Date.now() - lastSwapRef.current;
    const delay = Math.max(0, minDwellMs - elapsed);
    const id = window.setTimeout(() => {
      setDisplayed(serverVerb);
      setPoolIndex(0);
      lastSwapRef.current = Date.now();
    }, delay);
    return () => window.clearTimeout(id);
  }, [serverVerb, displayed, isRunning, minDwellMs]);

  React.useEffect(() => {
    if (!isRunning || pool.length <= 1) return;
    const id = window.setInterval(() => {
      setPoolIndex((i) => (i + 1) % pool.length);
    }, rotateEveryMs);
    return () => window.clearInterval(id);
  }, [pool, isRunning, rotateEveryMs]);

  return { verb: displayed, microCopy: pool[poolIndex] ?? `${displayed}...` };
}
```

### 14.1 QA / Verification Checklist (Thinking & Streaming UX)
- [ ] Verify every one of the **21 thinking words** maps cleanly to at least one real `F001–F105` function or SSE lifecycle event—no orphaned decorative verbs.
- [ ] Verify network kill mid-stream at `seq: 8` reconnects with `Last-Event-ID: 8`, keeps streamed text intact, and replays `9..14` with **zero duplicate words**.
- [ ] Verify clicking `Stop` sends `POST /v1/runs/{id}/cancel`, transitions row indicator gracefully, and keeps already-completed checkmarks visible.
- [ ] Verify `clarification.requested` freezes elapsed timer and lets user answer with keyboard `1`–`5`.
- [ ] Verify `prefers-reduced-motion: reduce` halts orbital rotation, pulse ripple, shimmer gradient sweep, and vertical word-swap slide.
- [ ] Verify degraded model fallback never shows `Drafting` or `Polishing`; shows `Deterministic` pill + `template_narrator` notice.
- [ ] Verify Family mode omits `F-numbers`, `plan_hash`, milliseconds, and technical verb jargon (`Peeling`, `Lattice`).

