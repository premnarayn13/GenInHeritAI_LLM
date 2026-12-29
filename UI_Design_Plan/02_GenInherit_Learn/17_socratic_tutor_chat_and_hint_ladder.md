# 17 — Socratic Tutor Chat & Hint Ladder (Dock & Full Page)

```text
====================================================================================================
 DOCUMENT  : 17_socratic_tutor_chat_and_hint_ladder.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : Persistent Dock (`Ctrl+/`) on all /learn/* pages  |  Full Page /learn/tutor (or dock)
 DATA MODE : SYNTHETIC DATA ONLY — never gives clinical advice; never reveals graded Exam answers
 DENSITY   : Comfortable (16px prose, max 70ch message measure, tabular-nums for tokens/trace times)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Coaching Personality & Hard Guardrails

The **Socratic Tutor** is Learn's configuration of the shared orchestration assistant (UX Plan §4 & §6.4). Like Care's *Case Copilot* and Research's *Research Copilot*, it runs the **same deterministic planner** (`5–8` named functions out of `105`), streams live SSE trace events into `PonderingPanel`, and produces **structured answers** with a `CertaintyStrip`, `EvidenceChips`, and `"What would change this"`.

What makes the Socratic Tutor unique is its **pedagogical contract**:

| Dimension | Socratic Tutor Rule |
| :--- | :--- |
| **Ask-First Loop** | In practice modes, asks *"What do you think, and how sure are you (50–100%)?"* **before** showing any solution path. |
| **3-Level Hint Ladder** | **L1 Nudge** (1 token) → **L2 Strategy** (1 token) → **L3 Partial Reveal** (1 token). Full answer only after an attempt or in `Explore` mode. |
| **Exam Lockout State** | When Case Studio / Quiz is in `Exam` mode, **Hint Ladder & answer-giving are hard-locked server-side** (tutor may only clarify *glossary terminology* or UI controls). |
| **Why This Step?** | Every row inside `PonderingPanel` carries a `[Why?]` button explaining in 1 sentence why the planner ran that function (making the trace itself a lesson!). |
| **Level Switcher** | Synced `Beginner / Intermediate / Advanced` pill adjusts vocabulary and depth immediately. |
| **Misconception-Aware** | Reads learner's active misconception profile (`ERR_*`) and offers targeted Reasoning Gym drills when a pattern repeats. |
| **Hard Refusals** | Never gives clinical/medical advice, never treats synthetic cases as real patients, never leaks graded Exam answers. |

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

/* Tutor & Hint Ladder Specific Tokens */
--tutor-user-bg:     #F2F7FE;
--tutor-coach-bg:    #FFFFFF;
--tutor-askfirst-bg: #E8F6FD;
--hint-l1-accent:    #0EA5E9;
--hint-l2-accent:    #0B6B9E;
--hint-l3-accent:    #D97706;
--exam-lock-bg:      #F1F5F9;
--exam-lock-border:  #475569;
--exam-lock-text:    #1E293B;
```

### 2.1 Pondering Words (Tutor Coaching Tone)

When streaming runs via SSE (`GET /v1/runs/{run_id}/events`), the collapsed `PonderingPanel` headline rotates exclusively through Learn's warm coaching lexicon:
- `"Listening"` — parsing `@mentions`, `#genes`, and learner confidence statement
- `"Tracing clues"` — gathering observed evidence from the active synthetic case
- `"Honing your hint"` — selecting the right Hint Ladder rung (`L1`/`L2`/`L3`) without over-revealing
- `"Checking the lattice"` — invoking deterministic `F050` falsification rules
- `"Weighing hypotheses"` — scoring remaining compatible modes
- `"Peeling posteriors"` — computing `F051` carrier / `F060` penetrance bounds
- `"Mapping your step"` — comparing learner claim against the engine proof
- `"Framing feedback"` — composing concise, non-lecturing coaching text

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Side-Panel Tutor Dock (Beside Case Studio / Gym / What-If)

```text
+------------------------------------------+
| SOCRATIC TUTOR  [Beg|*Int*|Adv] [Expand] |
| Hints: [●●●●●●○○] 6/8 tokens   [SYNTH]  |
+------------------------------------------+
| CONTEXT: Case SYN-FAM-118 · Predict mode |
+------------------------------------------+
|                                          |
| YOU:                                     |
|  "Just tell me the inheritance mode!"    |
|                                          |
| +--------------------------------------+ |
| | [Ask First · Reasoning Check]        | |
| | Let's reason it out together first.  | |
| | Which locus class fits this pedigree,| |
| | and how sure are you?                | |
| |                                      | |
| | Quick pick: [Autosomal] [X-linked]   | |
| |             [Y-linked]  [Mitoch.]    | |
| | Confidence: [50%] [65%] [80%] [95%]  | |
| +--------------------------------------+ |
|                                          |
| +--------------------------------------+ |
| | HINT LADDER (optional, costs 1 ea.)  | |
| | [v] L1 Nudge       (used · -1 tok)   | |
| |  "Look closely at I-1 -> II-2."      | |
| | [ ] L2 Strategy    [Unlock · 1 tok]  | |
| |  (locked — try answering first!)     | |
| | [ ] L3 Partial     [Unlock · 1 tok]  | |
| +--------------------------------------+ |
|                                          |
| > Pondering: "Honing your hint... 0.9s v"|
|   - step.lattice_eval  (F050) [Why?]     |
|   - step.hint_select   (L_H1) [Why?]     |
|                                          |
+------------------------------------------+
| CHIPCOMPOSER                             |
| [ @II-3  #LMNA  ] Ask or explain...      |
| Modes: (o)Quick ( )Deep ( )Explain-steps |
| Slash: /hunt /tune /hint /check /concept |
| [Attach synth]           [Send  Ctrl+↵]  |
+------------------------------------------+
```

### 3.2 Full-Skeleton Structured Tutor Answer (After Student Attempt)

```text
+--------------------------------------------------------------------------------------------------+
| [Intent: Check Reasoning]  [Plan: 6 functions v]  [Pondering: "Framing feedback" 1.8 s v]  [v3]  |
+--------------------------------------------------------------------------------------------------+
| HEADLINE: You nailed autosomal dominance — wait: double-check II-3 before excluding XLR!         |
| CertaintyStrip:  [ ● Observed 4 | ◑ Inferred 2 | ◌ Unknown 1 ]                                   |
|                                                                                                  |
| STEP-BY-STEP COMPARISON (Your Reasoning vs Engine Lattice)                                       |
|  1. Locus class       : You said Autosomal   -> [✓ Matches F050]                                 |
|  2. Rule out XLR      : You cited II-3 (◌)   -> [!] ERR_UNK_NEG — II-3 is untested! [Why?]       |
|  3. Correct falsifier : I-1 (●) -> II-2 (●)  -> Male-to-male transmission [EvidenceChip: E-14]   |
|                                                                                                  |
| VISUAL: [Mini Pedigree highlighting edge I-1 -> II-2 and hatched II-3]  [ChartFrame: Table]      |
|                                                                                                  |
| WHAT WOULD CHANGE THIS: Testing II-3 negative (○) with deletion-inclusive assay would tighten    |
| the posterior margin from 0.28 to 0.44.                                                          |
|                                                                                                  |
| MISCONCEPTION FOLLOW-UP: You've hit ERR_UNK_NEG 3x this week.                                    |
| [Start 2-min Drill: Unknown or Absent?]   [Open in What-If Lab]   [Save to Notebook]             |
|                                                                                                  |
| Quick Check (optional): "If I-1 were female, would XLR still be ruled out?"  [Yes] [No]          |
| FOOTER: Synthetic learning only · Not clinical advice · [Useful] [Wrong] [Unclear]  [Why this?]  |
+--------------------------------------------------------------------------------------------------+
```

### 3.3 Exam Lockout State Banner (Graded Mode Hard Guard)

```text
+------------------------------------------+
| [LOCK] EXAM MODE — COACHING LOCKED       |
| Graded session active (Exam #2).         |
| Hints, answer checks, and What-If links  |
| are paused until you submit your exam.   |
|                                          |
| Allowed right now:                       |
|  * Glossary definitions ("What is HWE?") |
|  * UI help ("How do I zoom pedigree?")   |
|                                          |
| Blocked until submit:                    |
|  * Hint Ladder (0/3 locked)              |
|  * Inherit-mode deduction / code checks  |
|                                          |
| [Look up a Glossary Term]                |
+------------------------------------------+
```

### 3.4 `ChipComposer` Entity Mentions & Slash Palette

```text
+--------------------------------------------------------------------+
| Typing `/` opens command palette:                                  |
|  /hunt    Find evidence or falsifier inside the active case        |
|  /tune    Open the What-If Lab with a proposed change applied      |
|  /hint    Unlock the next Hint Ladder rung (costs 1 token)         |
|  /check   Check my worksheet/answer against the deterministic F050 |
|  /run     Draft a synthetic starter cell inside Code Lab           |
|  /concept Open the linked Encyclopedia mini-guide                  |
|                                                                    |
| Typing `@` lists synthetic relatives: @I-1  @I-2  @II-1  @II-3     |
| Typing `#` lists genes/variants/terms: #LMNA #XLR #ERR_UNK_NEG     |
+--------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Docked Right Panel vs Full-Page Layout */
.tutor-dock {
  @apply fixed top-[56px] end-0 bottom-0 w-full sm:w-[400px] lg:w-[420px]
         bg-[var(--surface)] border-s border-[var(--line)]
         flex flex-col z-40 shadow-lg;
}

.tutor-collapsed-bar {
  @apply fixed bottom-4 end-4 h-12 px-4 rounded-full
         bg-[var(--portal-accent)] text-white flex items-center gap-2
         shadow-md hover:bg-[var(--brand-900)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}

/* Ask-First Card */
.tutor-askfirst-card {
  @apply rounded-[10px] border border-[var(--portal-accent-bright)]
         bg-[var(--tutor-askfirst-bg)] p-4 flex flex-col gap-3 text-[15px];
}

/* Hint Ladder Rungs */
.hint-rung {
  @apply rounded-[8px] border border-[var(--line)] bg-[var(--surface)]
         p-3 flex flex-col gap-1.5 text-sm;
}
.hint-rung[data-level="1"][data-unlocked="true"] { @apply border-s-4 border-s-[var(--hint-l1-accent)] bg-[#F0F9FF]; }
.hint-rung[data-level="2"][data-unlocked="true"] { @apply border-s-4 border-s-[var(--hint-l2-accent)] bg-[#E8F6FD]; }
.hint-rung[data-level="3"][data-unlocked="true"] { @apply border-s-4 border-s-[var(--hint-l3-accent)] bg-[#FFFBEB]; }

/* Exam Lockout Shield */
.tutor-exam-lock {
  @apply rounded-[10px] border border-[var(--exam-lock-border)]
         bg-[var(--exam-lock-bg)] text-[var(--exam-lock-text)] p-4 flex flex-col gap-2.5;
}

/* ChipComposer Input Box */
.chip-composer {
  @apply border-t border-[var(--line)] bg-[var(--surface)] p-3 flex flex-col gap-2;
}
.chip-entity-pill {
  @apply inline-flex items-center gap-1 px-2 py-0.5 rounded-full
         bg-[var(--brand-50)] border border-[var(--brand-200)]
         font-mono text-xs text-[var(--brand-900)];
}
```

---

## 5. TypeScript Prop & Data Contracts

```ts
export type HintLevel = 1 | 2 | 3; // 1: Nudge, 2: Strategy, 3: Partial Reveal
export type TutorMode = 'explore' | 'predict_then_reveal' | 'exam';
export type ReadingLevel = 'beginner' | 'intermediate' | 'advanced';
export type ComposerDepth = 'quick' | 'deep' | 'explain_steps';

export interface HintRungState {
  level: HintLevel;
  label: 'Nudge' | 'Strategy' | 'Partial Reveal';
  tokenCost: 1;
  unlocked: boolean;
  content?: string;               // absent until unlocked server-side
  highlightedNodeIds?: string[];  // only on L3 Partial Reveal
}

export interface PonderingStep {
  stepId: string;
  fnId: string;                   // e.g. "F050"
  label: string;
  durationMs: number;
  status: 'running' | 'done' | 'skipped' | 'failed';
  whyRationale: string;           // revealed on [Why?] click (teaching mode)
}

export interface TutorMessage {
  messageId: string;
  role: 'student' | 'tutor';
  createdAtIso: string;
  text: string;
  isAskFirstPrompt?: boolean;
  clarificationChips?: Array<{ id: string; label: string; value: string }>;
  structuredAnswer?: {
    intentChip: string;
    headline: string;
    certaintyCounts: { observed: number; inferred: number; unknown: number };
    evidenceChips: Array<{ claimId: string; label: string }>;
    whatWouldChangeThis: string;
    divergentStep?: { stepLabel: string; errorCode: string; conceptSlug: string };
    recommendedDrillId?: string;
    quickCheck?: { question: string; options: string[] };
  };
  hintLadder?: HintRungState[];
  ponderingSteps?: PonderingStep[];
}

export interface ChipComposerPayload {
  conversationId: string;
  text: string;
  mentions: Array<{ kind: 'person' | 'gene' | 'error'; id: string }>;
  slashCommand?: '/hunt' | '/tune' | '/hint' | '/check' | '/run' | '/concept';
  depth: ComposerDepth;
  readingLevel: ReadingLevel;
  activeContext: {
    route: string;
    syntheticFamilyId?: string;
    sessionMode: TutorMode;
  };
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 The Ask-First → Hint Ladder → Reveal Loop

```text
[Student asks "Just tell me the inheritance!"]
   --> Check `sessionMode`:
         |-- 'exam' --> Server returns HARD LOCKOUT (glossary/UI help only; 0 hints)
         |-- 'explore' --> Answers directly with CertaintyStrip + EvidenceChips
         |-- 'predict_then_reveal' -->
               Has student submitted an attempt yet?
                 |-- NO  --> Renders Ask-First card (locus pick + confidence) + L1 Hint Ladder
                 |-- YES --> Runs engine lattice check -> highlights exact divergent step
                             -> names misconception (`ERR_*`) -> offers Gym drill / What-If link
```

### 6.2 Token Economy & Exhaustion Policy

- Every learner starts daily with **8 Hint Tokens** (`Hint Budget` pill in top bar).
- Unlocking `L1`, `L2`, or `L3` deducts **1 token** atomically via backend (cannot spoof client-side).
- **Earn-back rule:** Completing **3 independent un-hinted checks** earns `+1` token (encouraging self-reliance over hint spam!).
- When budget hits `0`, the Tutor gracefully offers free **Glossary links** and switches to asking guiding Socratic questions without leaking partial reveals.

### 6.3 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Streaming (SSE)** | Shows collapsed `PonderingPanel` rotating coaching phrases (`"Tracing clues"` → `"Checking the lattice"`), live elapsed timer, and prominent `[Cancel]` button. |
| **Stream disconnect** | Auto-reconnects with `Last-Event-ID` header without duplicating already-rendered pondering rows. |
| **Step skipped (degraded)** | Row turns amber (`"skipped: model unavailable"`); answer states deterministic engine check ran while narrative coaching is limited. |
| **Required step failed** | Replaces answer with honest error card + `request_id` + `[Retry]`; never displays partial guesses as conclusions. |
| **Exam lockout** | Slate-blue shield locks composer commands `/hint`, `/check`, `/tune`, `/run` with explicit tooltip explaining why. |
| **Offline** | Read-only cached conversation history remains browsable; ChipComposer disabled with `"Offline — tutor requires connection; cached Glossary is available."` |
| **Draft autosave** | Unsent ChipComposer drafts autosave per route in `localStorage` so switching pages never discards a typed question. |
| **Reduced motion** | Streaming words render in crisp line chunks without slide/fade animations. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `Ctrl+/` | All `/learn/*` pages | Toggle Socratic Tutor Dock open/closed |
| `Ctrl+Shift+/` | Tutor Dock | Switch between Side Dock and Full-Page Tutor view |
| `Ctrl+Enter` | ChipComposer | Send message |
| `/` (at start) | ChipComposer | Open slash command menu (`/hunt`, `/tune`, `/hint`, `/check`, `/run`, `/concept`) |
| `@` / `#` | ChipComposer | Open relative / gene / error-code autocomplete chips |
| `Escape` | Tutor Dock | Dismiss open autocomplete menu first; second `Escape` collapses dock and restores page focus |
| `Alt+H` | Tutor Dock | Request next Hint Ladder level (announces remaining token budget) |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Non-modal dock focus management:** Opening the dock moves focus to the composer input; closing returns focus cleanly to the invoking trigger button.
2. **Streamed message announcements:** Avoid spamming screen readers word-by-word! Announce `"Tutor is checking the lattice"` once on start and read the **Headline + Verdict** once `message.completed` fires inside `aria-live="polite"`.
3. **Why? button accessibility:** Each pondering row's `[Why?]` toggle uses `aria-expanded` and `aria-controls` linking directly to its 1-sentence rationale block.
4. **Exam Lockout semantics:** Locked controls use `aria-disabled="true"` with clear plain-text rationale (`"Locked during graded Exam mode"`) instead of vanishing silently.
5. **Contrast & target size:** All entity chips, clarification buttons, and Quick Pick pills meet `>= 4.5:1` contrast and `>= 36–44px` comfortable touch targets.

---

## 9. Backend API & Learning-Service Mappings

### 9.1 Existing Platform Endpoints Reused

| Endpoint | Role in Socratic Tutor |
| :--- | :--- |
| `POST /v1/conversations` | Creates Learn-scoped coaching thread bound to synthetic case |
| `POST /v1/conversations/{id}/messages` | Submits ChipComposer payload with `@mentions` & `/command` |
| `POST /v1/conversations/{id}/runs` | Triggers orchestrated deterministic run (`F050`/`F051`/`F053`/`F060`) |
| `GET /v1/runs/{run_id}/events` | SSE trace stream powering `PonderingPanel` + word-group stream |
| `POST /v1/runs/{run_id}/cancel` | Immediate cancel button during streaming |
| `POST /v1/runs/{run_id}/clarify` | Submits clicked clarification option chip inline |
| `GET /v1/claims/{claim_id}/provenance` | Opens provenance popover on cited `EvidenceChips` |

### 9.2 New Learning-Service Endpoints Required (UX Plan §12.3)

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/learn/hint-budget` | Returns `{ remaining, dailyMax, earnBackProgress }` | Synced with Top Bar pill |
| `POST /v1/learn/tutor/hints` | Atomically deducts 1 token and reveals `L1`/`L2`/`L3` hint content | Rejects with HTTP `403` in `exam` mode |
| `POST /v1/learn/tutor/feedback` | Records `useful | wrong | unclear` signal linked to `run_id` | Never mutates case data |
| `GET /v1/learn/tutor/guardrail-status` | Server truth for active `exam` lockout window | UI mirrors server; never trusts client flag |

---

## 10. Anti-Patterns to Reject

- **Do NOT** hand over the direct inheritance answer on the first turn in `Predict-then-reveal` mode — always invoke the **Ask-First** card.
- **Do NOT** let the frontend decide Exam lockout status; the server **must** refuse `/hint` and deduction runs with HTTP `403` during graded sessions.
- **Do NOT** write 5-paragraph lectures — cap coaching replies to concise structured cards (`<= 4` short lines per section).
- **Do NOT** hide `PonderingPanel` `[Why?]` rationales; teaching learners *how* the engine decomposes questions is core pedagogy.
- **Do NOT** omit `CertaintyStrip` or `"What would change this"` from structured deduction answers.
- **Do NOT** give medical/clinical advice or imply a synthetic case represents a real patient.
- **Do NOT** invent fake follow-up suggestions via LLM hallucination — populate suggested chips from actual insights, misconceptions, and testing-gap detectors.

---

## 11. Role Boundary Matrix (Socratic Tutor vs Care & Research)

| Capability | Learn: Socratic Tutor | Care: Case Copilot | Research: Research Copilot |
| :--- | :--- | :--- | :--- |
| First move | **Ask student first** | Answer directly w/ evidence | Propose plan first |
| `Hint Ladder` | 3-level tokenised ladder | N/A | N/A |
| `Exam Lockout` | Server-enforced hard lock | N/A | N/A |
| Code execution | Drafts cells for **WASM Code Lab** | Fixed calc cards only | Guarded server container |
| Data scope | **Synthetic only** | 1 clinical/synth family | De-identified aggregates |
| `PonderingPanel` `[Why?]` | **ON by default** (teaching mode) | Collapsible audit trace | Collapsible recipe trace |

---

## 12. Responsive Breakpoints & Mobile Dock

| Breakpoint | Width | Layout Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | Persistent `420px` right slide-over dock (push or overlay toggle) + Full-Page option |
| **Tablet** | `768px–1279px` | `380px` overlay sheet with subtle translucent backdrop (`rgba(15,27,45,0.18)`) |
| **Mobile** | `< 768px` | Full-screen modal sheet (`100dvh`) with thumb-friendly ChipComposer pinned above software keyboard (`env(safe-area-inset-bottom)`) |

---

## 13. Component Acceptance Checklist (QA / E2E)

- [ ] `Ctrl+/` toggles dock smoothly from every `/learn/*` route and returns focus cleanly on close.
- [ ] Asking `"Just tell me the answer"` in `Predict-then-reveal` triggers Ask-First prompt instead of spoiling solution.
- [ ] Unlocking `L1` deducts 1 token atomically and persists across page reload; `L2` stays gated until clicked.
- [ ] Entering `Exam` mode shows slate lockout shield AND backend rejects spoofed `/v1/learn/tutor/hints` with `403`.
- [ ] Clicking `[Why?]` on any `PonderingPanel` row expands a 1-sentence deterministic explanation.
- [ ] `@` and `/` autocomplete menus navigate cleanly via `ArrowUp`/`ArrowDown`/`Enter`/`Escape`.
- [ ] Unsent ChipComposer draft survives switching from `/learn/cases` to `/learn/whatif`.
- [ ] Reconnecting after simulated SSE drop resumes from `Last-Event-ID` with zero duplicate step rows.

---

## 14. Complete SSE Event Stream Contract (`GET /v1/runs/{run_id}/events`)

```text
event: plan.created
id: evt_101
data: {"runId":"run_88ab","intent":"check_reasoning","mode":"predict_then_reveal","functions":["F050","F051","L_H1"],"examLocked":false}

event: step.started
id: evt_102
data: {"stepId":"s1","fnId":"F050","ponderingLabel":"Checking the lattice"}

event: step.completed
id: evt_103
data: {"stepId":"s1","fnId":"F050","durationMs":118,"status":"done","whyRationale":"Evaluates which inheritance modes remain mathematically possible given verified observations only."}

event: message.delta
id: evt_104
data: {"chunk":"You nailed autosomal dominance — wait: double-check II-3 before excluding XLR."}

event: message.completed
id: evt_105
data: {"messageId":"msg_402","certaintyCounts":{"observed":4,"inferred":2,"unknown":1},"divergentStep":{"errorCode":"ERR_UNK_NEG","conceptSlug":"unknown-vs-absent"},"recommendedDrillId":"unknown-vs-absent"}
```

### 14.1 Refusal & Safety Copy Library (Deterministic Templates)

| Trigger | Tutor Response (Calm, Respectful, Never Preachy) |
| :--- | :--- |
| **Graded Exam direct answer ask** | `"Exam mode is active, so I can't check inheritance or offer hints yet. I *can* define any glossary term or explain how the pedigree tool works."` |
| **Clinical / real-patient prompt** | `"GenInherit Learn works strictly with synthetic practice families and cannot offer medical advice. Please consult a qualified clinician or genetic counsellor for real care questions."` |
| **PHI-shaped text pasted in composer** | `"Heads up — that looks like personal or clinical contact/ID information. Please keep questions focused on synthetic cases like @II-3."` |
| **Hint budget at `0`** | `"You've used today's 8 hint tokens! I can still walk you through a guiding question or link the free Glossary entry. Complete 3 independent checks to earn +1 token back."` |
| **LLM narrative unavailable** | `"Deterministic mode: the engine verified your reasoning steps below, though extended coaching text is temporarily unavailable."` |

### 14.2 Telemetry Events (Non-PII)

- `learn.tutor.dock_toggled` `{ opened, surface: "dock" | "fullpage", route }`
- `learn.tutor.ask_first_answered` `{ locusPick, confidencePct, hintedFirst }`
- `learn.tutor.hint_unlocked` `{ level: 1 | 2 | 3, tokensRemaining }`
- `learn.tutor.why_step_opened` `{ fnId }`
- `learn.tutor.exam_lock_blocked` `{ attemptedCommand }`
- `learn.tutor.feedback_submitted` `{ rating: "useful" | "wrong" | "unclear", runId }`

---

*Cross-references:* [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) · [14_quiz_review_and_spaced_repetition.md](./14_quiz_review_and_spaced_repetition.md) · [15_code_lab_wasm_python_notebooks.md](./15_code_lab_wasm_python_notebooks.md) · [18_my_progress_misconception_radar_and_calibration.md](./18_my_progress_misconception_radar_and_calibration.md)
