# 05 — Thinking States, Pondering, and Computation UX

```text
====================================================================================================
 DOCUMENT  : 05_thinking_states_pondering_and_computation_ux.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 SCOPE     : Quantitative pondering words, k-anonymity pulse, bootstrap progress bars,
             SSE reconnect & cancel UX, shimmer skeletons, reduced-motion equivalents
 DENSITY   : Compact default (14px base, 12px mono timings, tabular-nums)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Philosophy: Calm, Quantitative Transparency

Researchers distrust theatrical "AI is thinking…" spinners and glowing chat bubbles. In **GenInherit Research**, every computation state communicates **exactly what deterministic operation is running, what dataset/privacy check is active, how long it has elapsed, and how to safely cancel or reconnect without losing server progress**.

Core rules:
1. **Use exact quantitative pondering vocabulary** — mapped deterministically to orchestrator `Op` categories and `function_id` values, never randomized fluff.
2. **Never hide the `k`-anonymity check.** Every cohort query and sandbox output passes through a visible, pulsing `Checking k-anonymity` step before any count renders.
3. **Elapsed time is always `tabular-nums`** (`0.4s`, `1.8s`, `14.2s`) so stacked step rows never horizontally jitter.
4. **Client disconnect never cancels a run** (matching `app/api/routers/runs.py`); only an explicit user click on `[Cancel run]` fires `POST /runs/:id/cancel`.
5. **Streaming never blocks the shell.** Researchers can inspect completed charts, toggle `RecipeCard`s, or switch sidebar tabs while a bootstrap or sweep streams.

---

## 2. Locked Quantitative Thinking / Pondering Vocabulary

| # | Pondering Phrase | Backend `Op` / Trigger | Typical `function_id` | Status Accent | Icon |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | **Scoping cohort** | `SEARCH` / `READ` | `f079_cohort_filter` | `#2D3A8C` | `Filter` |
| 2 | **Checking k-anonymity** | `VERIFY` | `pool_and_suppress(k=5)` | `#0D9488` | `ShieldCheck` |
| 3 | **Indexing snapshots** | `READ` | `knowledge_client` | `#2F7BEA` | `Database` |
| 4 | **Cross-checking licences** | `VERIFY` | licence/DUO policy check | `#4F46E5` | `FileCheck` |
| 5 | **Honing priors** | `INFER` | Bayesian prior conditioning | `#4F46E5` | `SlidersHorizontal` |
| 6 | **Bootstrapping** | `COMPUTE` | CI resampling (`B=2000..10000`) | `#2D3A8C` | `RefreshCw` |
| 7 | **Adjusting FDR** | `COMPUTE` | Benjamini-Hochberg / Holm | `#D97706` | `Scale` |
| 8 | **Sweeping thresholds** | `COMPUTE` | **NEW** parameter grid sweep | `#4F46E5` | `Activity` |
| 9 | **Auditing assumptions** | `VERIFY` | ascertainment / HWE / power | `#D97706` | `ClipboardCheck` |
| 10 | **Sealing recipe** | `COMPOSE` | `Plan.plan_hash` + SHA-256 | `#2D3A8C` | `Lock` |
| 11 | **Verifying hashes** | `VERIFY` | repro bundle integrity | `#0D9488` | `Hash` |
| 12 | **Composing methods** | `COMPOSE` | methods paragraph / report | `#2F7BEA` | `FileText` |

> **Rule:** Only display the pondering phrase corresponding to the **actual active step** emitted by `step.started`. Never cycle fake words on a timer.

---

## 3. Wireframes

### 3.1 `PonderingPanel` — Collapsed (Live Run Headline)

```text
+--------------------------------------------------------------------------------------------------+
| [◎] Checking k-anonymity…  (Step 3 of 7)      [====>            ]  2.4s  |  [v Trace]  [Cancel]  |
+--------------------------------------------------------------------------------------------------+
Border: 1px solid #C9DEFB | Bg: #F2F7FE | Accent pulse dot: #4F46E5 (static ring on reduced motion)
```

### 3.2 `PonderingPanel` — Expanded Quantitative Execution Trace

```text
+--------------------------------------------------------------------------------------------------+
| [v] EXECUTION TRACE  ·  Plan Hash: 7e1c94a0  ·  syn_cohort_v4.2             [Cancel run]  [2.8s] |
+--------------------------------------------------------------------------------------------------+
| [✓] 01  Scoping cohort               f079_cohort_filter       READ     142 rec        0.18s      |
| [✓] 02  Indexing snapshots           clinvar-2026.08          READ     3 tables       0.24s      |
| [✓] 03  Cross-checking licences      duo_licence_guard        VERIFY   CC-BY-4.0 OK   0.09s      |
| [◉] 04  Checking k-anonymity…        pool_and_suppress(k=5)   VERIFY   2 masked       0.31s…     |
| [○] 05  Bootstrapping                ci_resample_b2000        COMPUTE  queued           —        |
| [○] 06  Adjusting FDR                bh_fdr_correct           COMPUTE  queued           —        |
| [○] 07  Sealing recipe               recipe_hash_seal         COMPOSE  queued           —        |
+--------------------------------------------------------------------------------------------------+
| SSE Stream: ● Connected (seq #14) · Last-Event-ID replay enabled   |   [Copy trace JSON]         |
+--------------------------------------------------------------------------------------------------+
```

### 3.3 `k`-Anonymity Check Pulse (Dedicated Privacy Gate Visualization)

Shown whenever cohorts re-filter, charts stratify, or Code Studio outputs return tabular data.

```text
ACTIVE CHECK (duration typically 80-450ms):
+------------------------------------------------------------------+
|  ((( [Shield] )))   Checking k-anonymity…                        |
|                     Testing 12 strata against min_cell = 5       |
|                     + complementary subtraction guard            |
+------------------------------------------------------------------+
Outer concentric ring expands gently (opacity 0.45 -> 0, 1.4s ease-out).
Disabled automatically under prefers-reduced-motion: reduce.

RESOLVED — PASS (SAFE):
+------------------------------------------------------------------+
|  [ShieldCheck #0D9488]  k-anonymity PASS · All 12 bins k >= 5    |
+------------------------------------------------------------------+

RESOLVED — MASKED (CAUTION):
+------------------------------------------------------------------+
|  [AlertTriangle #D97706]  k-anonymity ENFORCED · 2 primary,      |
|                           1 complementary bin masked as <5       |
+------------------------------------------------------------------+

RESOLVED — BLOCKED (DIFFERENCING):
+------------------------------------------------------------------+
|  [Ban #DC2626]  BLOCKED · Delta of 2 records vs previous cohort  |
|                 would expose a hidden cell. Widen criteria.      |
+------------------------------------------------------------------+
```

### 3.4 Long-Running Bootstrap & Parameter Sweep Progress Bar

For computations expected to take `> 1.5s` (e.g., `B = 10,000` bootstrap resamples, mixed-model onset fits, or 2D penetrance threshold sweeps), show a **determinate** progress bar with honest ETA, throughput, and partial-result preview.

```text
+--------------------------------------------------------------------------------------------------+
| [RefreshCw] Bootstrapping — Age-of-Onset Difference (B = 10,000 resamples)          [Cancel job] |
+--------------------------------------------------------------------------------------------------+
| Progress  : [████████████████████████░░░░░░░░░░░░]  64%  (6,400 / 10,000 resamples)              |
| Elapsed   : 12.8s    |    Est. remaining: ~7.2s    |    Rate: 500 resamples/s    |   Seed: 42    |
| Interim   : Δ median = -6.4 yr (converging; CI band provisional until B=10,000)                  |
| Guardrail : [ExploratoryTag]  [i] Output remains marked provisional until Sealing recipe.        |
+--------------------------------------------------------------------------------------------------+
```

### 3.5 SSE Reconnect & Degraded Stream Banner

```text
RECONNECTING (transient network drop — server run continues untouched!):
+--------------------------------------------------------------------------------------------------+
| [WifiOff #D97706] Stream interrupted. Reconnecting from event #14 (attempt 2/5, in 2s)…          |
| Server run continues in background. No steps will be duplicated.      [Reconnect now] [Cancel]   |
+--------------------------------------------------------------------------------------------------+

MAX RETRIES EXHAUSTED (fallback poll option):
+--------------------------------------------------------------------------------------------------+
| [AlertCircle #DC2626] Live stream unavailable (request_id: req_77b12).                           |
| [ Check run status ]   [ Resume stream ]   [ View last saved trace ]                             |
+--------------------------------------------------------------------------------------------------+
```

### 3.6 Shimmer Skeletons (Exact Layout Parity — Zero CLS)

```text
CHARTFRAME SKELETON (matches 240px plot area + toolbar + recipe strip):
+--------------------------------------------------------------------------------------------------+
| [████████████████████]                                     [█████]  [████] [████] [████]         |
| [████████████]                                                                                   |
| +----------------------------------------------------------------------------------------------+ |
| |   ██       ██                                                                                | |
| |   ██  ██   ██   ██                                                                           | |
| |   ██  ██   ██   ██   ██   [////////]                                                         | |
| |   ───────────────────────────────────────                                                    | |
| +----------------------------------------------------------------------------------------------+ |
| [██████████████████████████████████████████████]                                                 |
+--------------------------------------------------------------------------------------------------+

DENSE TABLE SKELETON (5 rows × 32px height, 4px radius pills):
| [██████] | [██████████] | [█████] | [████████] | [////] | [████] |
| [██████] | [████████]   | [█████] | [████████] | [████] | [████] |
| [██████] | [██████████] | [█████] | [██████]   | [████] | [████] |
```

---

## 4. Exact CSS / Tailwind Animations & Reduced Motion Specs

```css
/* Quantitative k-anonymity radar pulse */
@keyframes gi-k-pulse {
  0% {
    transform: scale(0.92);
    opacity: 0.55;
  }
  70% {
    transform: scale(1.48);
    opacity: 0;
  }
  100% {
    transform: scale(1.48);
    opacity: 0;
  }
}

.gi-k-pulse-ring {
  position: absolute;
  inset: -4px;
  border-radius: 9999px;
  border: 2px solid var(--portal-accent-bright);
  animation: gi-k-pulse 1.4s cubic-bezier(0.2, 0.0, 0.0, 1.0) infinite;
  pointer-events: none;
}

.gi-k-pulse-ring[data-status="PASS"] {
  border-color: var(--status-ok);
  animation: none;
  opacity: 0;
}

.gi-k-pulse-ring[data-status="CAUTION"] {
  border-color: var(--status-warn);
  animation: none;
  opacity: 0;
}

.gi-k-pulse-ring[data-status="BLOCKED"] {
  border-color: var(--status-danger);
  animation: none;
  opacity: 0;
}

/* Shimmer skeleton (cool blue-grey sweep, subtle low-contrast) */
@keyframes gi-shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}

.gi-skeleton {
  background: linear-gradient(
    90deg,
    #EEF3FA 25%,
    #F8FAFE 50%,
    #EEF3FA 75%
  );
  background-size: 200% 100%;
  border-radius: var(--radius-cell);
  animation: gi-shimmer 1.6s ease-in-out infinite;
}

/* Determinate progress bar smooth interpolation */
.gi-progress-fill {
  height: 100%;
  border-radius: 9999px;
  background: linear-gradient(90deg, var(--portal-accent) 0%, var(--portal-accent-bright) 100%);
  transition: width 180ms var(--ease-standard);
}

.gi-progress-fill[data-provisional="true"] {
  background: repeating-linear-gradient(
    -45deg,
    var(--portal-accent),
    var(--portal-accent) 8px,
    var(--portal-accent-bright) 8px,
    var(--portal-accent-bright) 16px
  );
}

/* Indeterminate subtle sliding track for unknown total duration */
@keyframes gi-indeterminate {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(300%); }
}

.gi-progress-indeterminate {
  width: 33%;
  height: 100%;
  background: var(--portal-accent-bright);
  border-radius: 9999px;
  animation: gi-indeterminate 1.4s ease-in-out infinite;
}

/* MANDATORY Reduced-Motion Override */
@media (prefers-reduced-motion: reduce) {
  .gi-k-pulse-ring {
    animation: none;
    transform: scale(1.12);
    opacity: 0.45;
  }
  .gi-skeleton {
    animation: none;
    background: #EEF3FA;
  }
  .gi-progress-indeterminate {
    animation: none;
    width: 100%;
    opacity: 0.35;
  }
  .gi-progress-fill {
    transition: none;
  }
}
```

---

## 5. TypeScript Data & Event Stream Contracts

```ts
export type PonderingWord =
  | "Scoping cohort"
  | "Checking k-anonymity"
  | "Indexing snapshots"
  | "Cross-checking licences"
  | "Honing priors"
  | "Bootstrapping"
  | "Adjusting FDR"
  | "Sweeping thresholds"
  | "Auditing assumptions"
  | "Sealing recipe"
  | "Verifying hashes"
  | "Composing methods";

export type RunEventType =
  | "run.started"
  | "phase.started"
  | "entities.resolved"
  | "clarification.requested"
  | "plan.created"
  | "step.started"
  | "step.completed"
  | "step.failed"
  | "step.skipped"
  | "visual.ready"
  | "narrative.delta"
  | "answer.ready"
  | "run.completed"
  | "run.failed"
  | "run.cancelled"
  | "heartbeat";

export type StepStatus = "queued" | "running" | "completed" | "skipped" | "failed" | "cancelled";

export interface TraceStepRow {
  nodeId: string;
  order: number;
  ponderingLabel: PonderingWord;
  functionId: string;
  op: "READ" | "COMPUTE" | "INFER" | "VERIFY" | "SEARCH" | "RENDER" | "COMPOSE";
  status: StepStatus;
  summaryText?: string;          // e.g. "142 rec", "2 masked", "CC-BY-4.0 OK"
  elapsedMs?: number;
  errorCode?: string;
  degradable?: boolean;          // If true & failed, show amber "skipped"
  progress?: {
    current: number;
    total: number;
    unit: string;                // "resamples" | "grid points" | "families"
    ratePerSec?: number;
    etaSeconds?: number;
    provisionalEstimate?: string;
  };
}

export interface SseConnectionState {
  status: "idle" | "connecting" | "connected" | "reconnecting" | "exhausted" | "closed";
  lastEventId: number;           // Used for Last-Event-ID / after_seq replay
  attempt: number;
  maxAttempts: number;
  nextRetryInSec: number | null;
  lastHeartbeatUtc: string | null;
  dedupedEventCount: number;
}

export interface PonderingPanelProps {
  runId: string;
  planHash: string;
  datasetVersion: string;
  overallStatus: "running" | "awaiting_clarification" | "completed" | "failed" | "cancelled";
  steps: TraceStepRow[];
  elapsedMs: number;
  sse: SseConnectionState;
  defaultExpanded?: boolean;
  onCancel: (runId: string) => Promise<void>;
  onReconnect: (runId: string) => void;
  onCopyTraceJson: () => void;
}
```

### 5.1 Deterministic Function-to-Pondering Mapping

```ts
export const FUNCTION_PONDERING_MAP: Record<string, PonderingWord> = {
  f076_family_search: "Scoping cohort",
  f077_aggregate_carriers_by_generation: "Checking k-anonymity",
  f078_aggregate_variants_by_gene: "Checking k-anonymity",
  f079_cohort_filter: "Scoping cohort",
  f080_cohort_statistics: "Checking k-anonymity",
  f081_compare_families_deidentified: "Auditing assumptions",
  f082_literature_reference_lookup: "Indexing snapshots",
  f106_sandbox_run_cell: "Bootstrapping",
  sweep_threshold_grid: "Sweeping thresholds",
  fdr_benjamini_hochberg: "Adjusting FDR",
  recipe_seal: "Sealing recipe",
  repro_verify_hash: "Verifying hashes",
  compose_methods_paragraph: "Composing methods",
};
```

---

## 6. Interaction Flows & Edge-Case State Machine

### 6.1 SSE Lifecycle & Replay Flow (Matches `app/api/routers/runs.py`)

```text
POST /conversations/:cid/runs  (with Idempotency-Key header)
        |  202 Accepted { run_id }
        v
GET /runs/:id/events  (EventSource / fetch-stream with Last-Event-ID: 0)
        |
        +--> receives seq=1 run.started
        +--> receives seq=2 plan.created  (renders PlanCard + queued TraceStepRows)
        +--> receives seq=3 step.started  (transitions row -> "running" + pondering word)
        +--> receives seq=4 step.completed / step.skipped / step.failed
        +--> receives seq=N visual.ready  (mounts ChartFrame immediately while rest streams!)
        +--> receives heartbeat every N sec (resets watchdog timer)
        |
   [Network drop!]
        |
        v  Exponential backoff: 1s -> 2s -> 4s -> 8s -> 16s (jittered)
GET /runs/:id/events?after_seq=<lastEventId>  +  Header: Last-Event-ID: <lastEventId>
        |
        +-- Server replays persisted events > cursor (zero duplicate steps!)
        +-- Client guards `if (ev.seq <= lastSeq) return;` as belt-and-suspenders
        |
   [User clicks Cancel run]
        |
        v  POST /runs/:id/cancel  (button immediately shifts to "Cancelling…", disabled)
        +-- receives run.cancelled  -> keeps completed steps readable, tags rest "Cancelled"
```

### 6.2 Degradable vs. Required Step Failures

| Failure Type | Visual Rendering in `PonderingPanel` | Impact on Final Output |
| :--- | :--- | :--- |
| **Degradable step failed** (e.g., narrator/LLM timeout) | Row icon amber `[~]`, status reads `"Skipped: model unavailable"`, tooltip explains deterministic fallback | Calculations & `ChartFrame` still render; answer footer shows `"Deterministic mode"` notice |
| **Required step failed** (e.g., `pool_and_suppress` or `f080` error) | Row icon red `[✕]`, status reads `"Failed (E_POOLING)"`, expands inline error + `request_id` | Partial numbers are **NEVER** presented as a conclusion; entire answer replaced by error card + `[Retry]` |
| **Run cancelled by user** | Completed rows stay `[✓]`; active row becomes `[⊘] Cancelled at 64%`; queued rows dim to `Cancelled` | Banner offers `[Re-run with same plan]` and `[Edit plan]` |
| **Clarification requested** | Stream pauses on `clarification.requested`; panel shows calm indigo prompt `"Waiting for your choice"` | Renders option chips inline; clicking one posts to `/runs/:id/clarify` and resumes trace |

### 6.3 Streaming Narrative Rules
- Narrative tokens (`narrative.delta`) append smoothly by word-group (not jarring single-character flicker).
- Any factual number emitted inside a streaming narrative carries a lightweight pending badge until `answer.ready` seals its `ConfidenceBand` and `EvidenceChip` links.
- Under `prefers-reduced-motion`, append in larger ~120ms batched chunks with zero fade-in translation.

---

## 7. States: Empty, Loading, Error, Offline

| State | Behavior |
| :--- | :--- |
| **Idle (No Active Run)** | `PonderingPanel` unmounted; subtle caption `"Runs display live step traces and k-anonymity checks here."` |
| **First 150ms Latency** | Show compact skeleton bar immediately after click ONLY if request exceeds `150ms` (prevents flicker on fast cached queries). |
| **Long Job (> 30s)** | Add quiet note: `"You may switch tabs or navigate away — we will notify you when Sealing recipe completes."` |
| **Offline** | Pause SSE retries gracefully; display `"Offline — reconnect to resume live stream for run_id."` Preserve completed trace steps in IndexedDB/memory. |
| **Tab Backgrounded** | Continue consuming SSE or reconnect seamlessly on `visibilitychange` via `Last-Event-ID`; update `<title>` tab badge `(✓) Run ready`. |

---

## 8. Keyboard Shortcuts & Accessibility (WCAG 2.2 AA)

| Shortcut | Action |
| :--- | :--- |
| `Alt+T` | Expand / collapse `PonderingPanel` trace rows |
| `Ctrl+Shift+X` | Cancel active run (triggers non-blocking confirmation tooltip if > 50% done) |
| `ArrowUp` / `ArrowDown` | Navigate step rows inside expanded trace |
| `Enter` | Expand selected step's parameters, duration, and error details |

- **ARIA Live Region Discipline:** **Never** put `aria-live="polite"` on a 100ms elapsed timer or every bootstrap percentage tick (would spam screen readers). Instead announce only **meaningful phase transitions**:
  - Run start: `"Analysis started: 7 steps planned."`
  - Privacy step: `"Checking k-anonymity complete: 2 bins masked below 5."`
  - Progress milestones: announce at `25%`, `50%`, `75%`, `100%` only.
  - Terminal state: `"Analysis complete in 18.4 seconds. Recipe hash 7e1c94a0."`
- **Progressbar Semantics:** `<div role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="64" aria-label="Bootstrapping age-of-onset resamples">`.
- **Cancel Target:** Always visible, high contrast (`#991B1B` on `#FEF2F2` hover), minimum `32px` height, never hidden inside a collapsed dropdown.

---

## 9. Backend API & Event Mappings

| Capability | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| Create run (idempotent) | `POST /conversations/:cid/runs` (`Idempotency-Key` required, HTTP `202`) | Existing (`app/api/routers/runs.py`) |
| Poll run status | `GET /runs/:run_id` | Existing (`app/api/routers/runs.py`) |
| Persist-first SSE stream + replay | `GET /runs/:run_id/events?after_seq=` + `Last-Event-ID` header | Existing (`app/api/routers/runs.py`) |
| Cancel running job | `POST /runs/:run_id/cancel` | Existing (`app/api/routers/runs.py`) |
| Answer clarification prompt | `POST /runs/:run_id/clarify` | Existing (`app/api/routers/runs.py`) |
| Quantitative progress payload on `step.progress` | Sub-progress events for `B=10000` bootstrap / sweeps | **NEW** SSE event extension |
| Background job notification chime | `GET /research/notifications` when long job finishes | **NEW** research-service |

---

## 10. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Breaks Trust | Required Alternative |
| :--- | :--- | :--- |
| Showing playful words like `"Reticulating splines"` or `"Asking the AI brain"` | Erodes scientific credibility in a quantitative observatory | Use exact 12-word quantitative vocabulary mapped to real `function_id`s |
| Cancelling the server run when a user closes or refreshes the tab | Wastes expensive bootstrap jobs and breaks replayability | Disconnect only closes SSE socket; replay cleanly via `Last-Event-ID` |
| Displaying fake smooth progress bars (`0% -> 90%` on a timer) | Lies to researchers about compute convergence | Use determinate bars ONLY when `current/total` is known; subtle indeterminate track otherwise |
| Showing partial un-audited numbers when a required step fails | Risks researchers citing corrupted figures | Replace answer with clear failure card + `request_id` |
| Flooding screen readers with live elapsed-time ticks | Makes the app unusable for assistive tech users | Announce discrete milestones (`25/50/75/100%`) and phase changes only |
| Flattening `k`-anonymity check into a generic spinner | Hides the core privacy guarantee | Always display explicit `Checking k-anonymity` step and pass/masked/blocked outcome |

---

## 11. QA Acceptance Checklist
- [ ] All 12 locked quantitative pondering words map accurately to real orchestrator ops/functions.
- [ ] `k`-anonymity pulse runs and resolves into `PASS`, `CAUTION`, or `BLOCKED` and stops animating under `prefers-reduced-motion`.
- [ ] Killing network mid-SSE triggers backoff reconnect with `Last-Event-ID` and produces **zero duplicate trace rows**.
- [ ] `Cancel run` stays visible on both collapsed and expanded `PonderingPanel`.
- [ ] Shimmer skeletons match exact final heights (`ChartFrame` and `32px` table rows) with CLS `< 0.02`.
- [ ] Screen reader smoke test confirms timer ticks are silent while `run.completed` and `k-anonymity` outcomes announce cleanly.
- [ ] Degradable narrator timeout renders amber `skipped` row while keeping deterministic charts intact.
