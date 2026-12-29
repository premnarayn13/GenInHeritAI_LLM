# 14 — Quiz, Review & Spaced Repetition (`/learn/quiz`)

```text
====================================================================================================
 DOCUMENT  : 14_quiz_review_and_spaced_repetition.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/quiz  |  /learn/quiz/review  |  /learn/quiz/set/:setId
 DATA MODE : SYNTHETIC DATA ONLY — adaptive retrieval practice linked to error catalogue & FSRS queue
 DENSITY   : Comfortable (16px body default; tabular-nums for intervals, ease factors, confidence)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Pedagogy & Spaced-Repetition Architecture

The **Quiz & Review** workspace (`/learn/quiz`) combines **adaptive diagnostic quizzing** with an **FSRS-inspired spaced-repetition (SRS) review queue**. Every wrong answer in Case Studio, Reasoning Gym, or Quizzes does not simply record "incorrect" — it links directly to a **named misconception** (e.g., `ERR_UNK_NEG`: *"Treated untested relative as negative"*), opens an optional 60-second **Mini-Lesson card**, and schedules the exact reasoning flaw back into the learner's queue right before forgetting.

### 1.1 Queue Lanes & Question Formats

| Queue / Format | Purpose | Interval / Selection Logic |
| :--- | :--- | :--- |
| **Due Today (SRS)** | Cards whose stability/retrievability dropped below threshold `R < 0.90` | Ordered by overdue ratio × misconception severity |
| **Misconception Repair** | Targeted 3-card micro-sets spawned automatically from Gym/Case Studio mistakes | Inserted immediately; exits lane after 2 clean calibrated reps |
| **Adaptive Topic Set** | Variable-difficulty MCQ, multi-select, pedigree spot-check, or short-rationale item | Picks item whose difficulty matches current skill logit |
| **Exam Readiness Check** | Timed-optional closed-hint rehearsal mimicking Case Studio `Exam` mode | Disables Hint Ladder; produces readiness ConfidenceBand |

### 1.2 Grading Scale (Honest Self-Rating + Objective Check)

Every SRS review card pairs **objective grading** (engine checks the answer + confidence) with a 4-button **Recall Rating** shown only *after* reveal:

- `1 — Again` (re-insert in 10 min; reset interval to 1 day)
- `2 — Hard` (interval × 1.2; flagged for misconception review if repeated)
- `3 — Good` (interval × 2.5 default FSRS curve)
- `4 — Easy` (interval × 3.4; only enabled if learner answered correctly with `≥ 70%` confidence!)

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

/* SRS Rating Chips */
--srs-again-bg: #FEF2F2;  --srs-again-border: #DC2626;
--srs-hard-bg:  #FFFBEB;  --srs-hard-border:  #D97706;
--srs-good-bg:  #E8F6FD;  --srs-good-border:  #0B6B9E;
--srs-easy-bg:  #ECFDF5;  --srs-easy-border:  #0D9488;
```

### 2.1 Epistemic Vocabulary inside Quiz Items

Quiz questions routinely test visual decoding of the six epistemic symbols. Card SVGs must render the exact shared glyphs: `●` solid blue (verified present), `○` hollow blue ring (verified absent), `◌` dotted ring + grey-blue diagonal hatch (unknown — **never** drawn like absent), `◐` amber zigzag (conflicting), half-filled gradient + prob bar (inferred), and `⬚` faded dashed ring (ghost).

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Quiz & Review Hub (`/learn/quiz`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit Learn] [Path: Mendelian II v] [Hints 6/8] [Mastery 64%] [SYNTHETIC] [AK]    |
+----------+---------------------------------------------------------------------------+-----------+
| SIDEBAR  |  QUIZ & SPACED REPETITION                         [Review Due: 14 cards]  | DRAWER    |
|          |  Active recall tied to your real reasoning misconceptions.                |           |
| Learn    |                                                                           | 7-DAY     |
|  Home    |  +----------------------------------+  +-------------------------------+  | FORECAST  |
|  Path    |  | DUE TODAY  (14 cards | ~8 min)   |  | MISCONCEPTION REPAIR  (3)     |  |           |
| Practise |  | 9 overdue · 5 new from Gym       |  | Focus: ERR_UNK_NEG (4x)       |  | M  █ 14   |
|  Cases   |  | Est. retention: 86%              |  | [Start 3-Card Mini Repair]    |  | T  ▓ 9    |
|  Gym     |  | [Start Due Queue ->]             |  +-------------------------------+  | W  ▒ 11   |
|  What-if |  +----------------------------------+                                     | T  ░ 6    |
|  Builder |                                                                           | F  ░ 7    |
| >Quiz    |  ADAPTIVE TOPIC SETS                                                      | S  ░ 4    |
| Build    |  +-----------------------+ +-----------------------+ +-----------------+  | S  ░ 5    |
|  Code    |  | Epistemic Vocabulary  | | X-Linked & Sex Bias   | | Penetrance/Age  |  |           |
| Ref      |  | 10 Q · Mastery 58%    | | 8 Q · Mastery 74%     | | 10 Q · 63%      |  | Avg R:    |
|  Concepts|  | [Launch Set]          | | [Launch Set]          | | [Launch Set]    |  | 89% [tab] |
| Me       |  +-----------------------+ +-----------------------+ +-----------------+  |           |
|  Progress|                                                                           | Retention |
|  Notebook|  RECENT MISTAKES & SCHEDULED CARDS                                        | Goal: 90% |
|          |  Card Prompt Snippet               Misconception Tag    Next Due  Ease    |           |
|          |  "Can untested II-3 falsify AR?"   ERR_UNK_NEG          Today     1.9x    |           |
|          |  "Carrier odds if father aged 62"  ERR_AGE_PEN_BIN      Tomorrow  2.3x    |           |
|          |  "Male-to-male excludes which?"    ERR_XLINK_M2M        In 5 d    2.6x    |           |
+----------+---------------------------------------------------------------------------+-----------+
```

### 3.2 Active Quiz / Review Card — Revealed State with Misconception Mini-Lesson

```text
+--------------------------------------------------------------------------------------------------+
| <- Exit Queue   Due Review  |  Card 4 of 14   [===---------]   Tag: ERR_UNK_NEG   |  [SYNTHETIC] |
+--------------------------------------------------------------------------------------------------+
|  +--------------------------------------------------------------------------------------------+  |
|  | QUESTION                                                                                   |  |
|  | In synthetic family SYN-QZ-209, daughter II-3 is drawn as (II-3)◌ (dotted, hatched).       |  |
|  | Her brother II-1 is ● affected and father I-1 is ○ verified negative.                      |  |
|  | Which statement is epistemically VALID?                                                    |  |
|  |                                                                                            |  |
|  |  [A]  II-3 is unaffected, so penetrance must be reduced.        <-- [YOUR PICK: X WRONG]   |  |
|  |  [B]  II-3 is untested (unknown), so she neither supports nor                              |  |
|  |       falsifies autosomal dominant inheritance.                 <-- [ENGINE CHECK: ✓ OK]   |  |
|  |  [C]  II-3 carries the variant with probability 0.00.                                      |  |
|  |  [D]  II-3 must be removed before running F050.                                            |  |
|  |                                                                                            |  |
|  | Confidence declared: 80%  |  Result: Incorrect  |  Calibration note: Overconfident (+80%)  |  |
|  +--------------------------------------------------------------------------------------------+  |
|                                                                                                  |
|  +--------------------------------------------------------------------------------------------+  |
|  | [!] MISCONCEPTION LINKED: ERR_UNK_NEG — "Treated untested relative as negative"            |  |
|  | Mini-Lesson (30 s):                                                                        |  |
|  |   In GenInherit, ○ means verified absent (tested/examined negative) while ◌ means UNKNOWN. |  |
|  |   Treating ◌ as ○ artificially falsifies compatible hypotheses and shrinks posteriors.     |  |
|  |   [Open full Concept: Epistemic States]   [Practice in Gym: Unknown or Absent?]            |  |
|  +--------------------------------------------------------------------------------------------+  |
|                                                                                                  |
|  Rate your recall to schedule next review:                                                       |
|  +-------------------+ +-------------------+ +-------------------+ +-------------------+         |
|  | 1  Again          | | 2  Hard           | | 3  Good           | | 4  Easy (locked)  |         |
|  | In 10 min         | | 1 day             | | 2 days            | | Need correct+>=70%|         |
|  +-------------------+ +-------------------+ +-------------------+ +-------------------+         |
|  [Save Explanation to Notebook]                   [Ask Socratic Tutor]  [Keyboard: 1-4]          |
+--------------------------------------------------------------------------------------------------+
```

### 3.3 Post-Queue Calibration & Readiness Card

```text
+--------------------------------------------------------------------------+
| REVIEW QUEUE COMPLETE (14 / 14 cards)                      [SYNTHETIC]   |
+--------------------------------------------------------------------------+
|  Retention on due cards : 79% (11 / 14)    Target: 90%                   |
|  Calibration gap        : -6% (slightly overconfident on ERR_UNK_NEG)    |
|  Cards repaired         : 2 misconceptions resolved -> graduated         |
|  Tomorrow's forecast    : 9 cards due (~5 min)                           |
|                                                                          |
|  [Practice 2-rep Gym Drill on ERR_UNK_NEG]   [View My Progress ->]       |
+--------------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Centered Quiz Card Container (optimal reading measure 68ch) */
.quiz-stage {
  @apply max-w-[780px] mx-auto px-4 py-6 flex flex-col gap-5;
}

.quiz-card {
  @apply bg-[var(--surface)] border border-[var(--line)] rounded-[10px]
         p-6 flex flex-col gap-5;
}

/* Answer Choice Rows */
.quiz-option {
  @apply w-full text-left flex items-start gap-3 p-3.5 rounded-[8px]
         border border-[var(--line)] bg-[var(--surface)]
         text-[16px] leading-snug text-[var(--ink-900)]
         hover:bg-[var(--brand-50)] hover:border-[var(--brand-200)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)]
         transition-colors duration-150;
}
.quiz-option[data-state="selected"] { @apply bg-[var(--portal-soft)] border-[var(--portal-accent)] ring-1 ring-[var(--portal-accent)]; }
.quiz-option[data-state="correct"]  { @apply bg-[#ECFDF5] border-[var(--status-ok)] text-[#064E3B]; }
.quiz-option[data-state="wrong"]    { @apply bg-[#FEF2F2] border-[var(--status-danger)] text-[#7F1D1D]; }

/* Misconception Mini-Lesson Callout */
.quiz-misconception-box {
  @apply rounded-[10px] border border-[var(--status-warn)] border-l-4
         bg-[#FFFBEB] p-4 flex flex-col gap-2 text-[#78350F] text-[15px];
}

/* SRS Recall Buttons */
.srs-rating-grid {
  @apply grid grid-cols-2 sm:grid-cols-4 gap-3;
}
.srs-btn {
  @apply flex flex-col items-center justify-center py-3 px-2 rounded-[8px]
         border font-medium tabular-nums transition-colors duration-150
         disabled:opacity-45 disabled:cursor-not-allowed
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}
.srs-btn[data-grade="1"] { @apply bg-[var(--srs-again-bg)] border-[var(--srs-again-border)] text-[#7F1D1D]; }
.srs-btn[data-grade="2"] { @apply bg-[var(--srs-hard-bg)]  border-[var(--srs-hard-border)]  text-[#78350F]; }
.srs-btn[data-grade="3"] { @apply bg-[var(--srs-good-bg)]  border-[var(--srs-good-border)]  text-[var(--brand-900)]; }
.srs-btn[data-grade="4"] { @apply bg-[var(--srs-easy-bg)]  border-[var(--srs-easy-border)]  text-[#064E3B]; }
```

### 4.1 Pondering Words (Quiz Coaching Tone)

- `"Mapping your step"` — comparing student choice & confidence against the engine-verified rubric
- `"Framing feedback"` — pulling the concise misconception mini-lesson card
- `"Checking the lattice"` — live verification on embedded mini-pedigree questions
- `"Honing your hint"` — offering pre-submission nudge when in adaptive practice (hidden in Exam Readiness)

---

## 5. TypeScript Prop & Data Contracts

```ts
export type QuizQuestionKind = 'mcq_single' | 'mcq_multi' | 'pedigree_check' | 'short_rationale';
export type SrsGrade = 1 | 2 | 3 | 4; // Again | Hard | Good | Easy

export interface QuizOption {
  id: string;
  keyLabel: 'A' | 'B' | 'C' | 'D' | 'E';
  text: string;
}

export interface QuizCardItem {
  cardId: string;
  source: 'srs_due' | 'misconception_repair' | 'adaptive_set' | 'exam_readiness';
  kind: QuizQuestionKind;
  topicSlug: string;
  difficulty: 1 | 2 | 3 | 4 | 5;
  prompt: string;
  syntheticFamilyId?: string;
  miniPedigreeSpec?: object;          // PedigreeSpec (F091) when kind === 'pedigree_check'
  options?: QuizOption[];
  dueAtIso?: string;
  currentStabilityDays?: number;
  currentEase?: number;
  intervalPreview: Record<SrsGrade, string>; // e.g. {1:"10 min",2:"1 d",3:"2 d",4:"5 d"}
  errorCodeHint?: string;
  hintsDisabled: boolean;             // true in Exam Readiness
}

export interface QuizAttemptResponse {
  attemptId: string;
  cardId: string;
  correct: boolean;
  correctOptionIds: string[];
  engineRationale: string;
  brierDelta: number;
  calibrationLabel: 'calibrated' | 'overconfident' | 'underconfident';
  misconception?: {
    errorCode: string;
    label: string;
    miniLessonBody: string;
    conceptSlug: string;
    recommendedGymDrillId: string;
  };
  easyGradeAllowed: boolean;          // false if wrong or confidence < 70%
}

export interface SrsScheduleCommit {
  cardId: string;
  attemptId: string;
  grade: SrsGrade;
}

export interface ReviewForecastDay {
  dateIso: string;
  dayShort: string;
  dueCount: number;
  isToday: boolean;
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Active Recall Flow

1. Hub shows `Due Today` count, `Misconception Repair` urgent cards, and a `7-Day Forecast` sparkbar with accessible table fallback.
2. Learner enters queue -> sees prompt + optional mini pedigree -> selects choice(s) **AND** mandatory confidence (`50%–100%`).
3. Click `[Check Answer]` -> server returns verdict + engine rationale + misconception mini-lesson (if incorrect) + unlocks SRS buttons `1–4` (`4 Easy` stays locked if wrong or low-confidence).
4. Learner picks recall grade (`1–4`) -> card schedules immediately via `POST /v1/learn/srs/review`; if `1 Again`, card re-enters at the back of the active session queue (`+4` cards later).
5. **Short-rationale grading:** When `kind === 'short_rationale'`, deterministic keyword + rubric checks score first, and if LLM assistance is available it explains which step diverged (never downgrades deterministic status).

### 6.2 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty (0 due cards)** | Celebratory calm card `"Queue clear for today"` + forecast of tomorrow + `[Start Adaptive Topic Set]` / `[Preview Next 5 Cards]`. |
| **Loading** | Skeleton card retaining `780px` width so zero layout shift (CLS `< 0.02`). |
| **Error (grading failed)** | Preserves selected option & confidence; shows red strip with `request_id` + `[Retry Grade]`. |
| **Offline** | Previously downloaded due queue (max 20 cards) can be read in offline study mode; grading/scheduling queues locally with `"Pending sync (3 cards)"` badge and posts once back online. |
| **Reduced motion** | No card flip 3D animations or progress bar sweeps — clean instant transition. |
| **Exam Readiness lockout** | Top badge switches to slate-blue `"Exam Readiness — Hints locked"`; Hint button shows padlock tooltip; Socratic Tutor refuses direct answers. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `A`–`E` | Question state | Toggle quiz option A–E |
| `Shift+1`..`4` | Question state | Select confidence preset (`50%`, `65%`, `80%`, `95%`) |
| `Ctrl+Enter` | Question state | Submit & Check Answer |
| `1` / `2` / `3` / `4` | Revealed state | Commit SRS rating (`Again`, `Hard`, `Good`, `Easy`) and advance |
| `C` | Revealed state | Open linked Concept Mini-Lesson in side drawer |
| `H` | Practice / SRS | Request Hint (disabled in Exam Readiness) |
| `S` | Revealed state | Save explanation + misconception tag to `/learn/notebook` |
| `T` | Forecast / Pedigree | Toggle data table alternative |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Radio/checkbox semantics:** Single-choice uses `role="radiogroup"`, multi-choice uses `role="group"` with native `<input>` state indicators; verdict labels read `"Incorrect — Your answer"` and `"Correct answer"` via visually hidden spans.
2. **Focus progression:** After clicking `[Check Answer]`, focus moves smoothly to the verdict heading (`tabindex="-1"`) so keyboard/screen-reader learners hear the outcome before tabbing to the mini-lesson and SRS buttons.
3. **Locked Easy button accessibility:** Uses `aria-disabled="true"` with `aria-describedby` explaining `"Requires correct answer and at least 70% confidence"`.
4. **7-Day Forecast chart:** Wrapped in shared `ChartFrame` with descriptive `aria-label` + one-click table toggle `[Day | Due Cards | Cumulative Est. Time]`.
5. **Line length & typography:** 16px body, `1.55` line height, max measure `72ch`, comfortable padding (`>= 44px` hit height on every option row).

---

## 9. Backend API & Learning-Service Mappings

### 9.1 Existing Platform Endpoints Reused

| Endpoint | Role |
| :--- | :--- |
| `GET /v1/families/{family_id}/pedigree` | Renders embedded synthetic pedigree inside `pedigree_check` items |
| `GET /v1/claims/{claim_id}/provenance` | Provenance popover for cited rules in engine rationales |

### 9.2 New Learning-Service Endpoints Required (UX Plan §12.3 & §12.11)

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/learn/srs/summary` | Returns due count, repair lane count, 7-day forecast, retention rate | Drives Hub + Sidebar badge |
| `POST /v1/learn/quiz/sessions` | Creates ordered review/adaptive/exam-readiness card set | Answers stripped from payload |
| `POST /v1/learn/quiz/attempts` | Evaluates option/rationale + confidence, returns `QuizAttemptResponse` | Updates calibration & misconception counter |
| `POST /v1/learn/srs/review` | Commits FSRS grade (`1–4`), returns updated `nextDueAtIso` & stability | Idempotent per `attemptId` |
| `GET /v1/learn/concepts/{slug}?format=mini` | Fetches 30-second mini-lesson shown inside misconception callout | Shared with `/learn/concepts` |

---

## 10. FSRS-Inspired Scheduling Table & Misconception Escalation

| Card State | Stability (`S`, days) | Retrievability Trigger | Next Interval Formula | Misconception Graduation |
| :--- | :---: | :---: | :--- | :--- |
| **New** | `0.4` | Immediately due | `1→10m`, `2→1d`, `3→2d`, `4→5d` | N/A |
| **Learning** | `1.2` | `R < 0.90` | `1→10m`, `2→1.5d`, `3→3d`, `4→7d` | 1 clean rep remaining |
| **Review (Young)** | `4.5` | `R < 0.90` | `S × {0.2, 1.2, 2.5, 3.4}` | Graduated after 2 clean calibrated reps |
| **Review (Mature)** | `>= 21.0` | `R < 0.90` | Capped at `180 d` max interval | Re-enters Repair Lane on any lapse |
| **Lapsed / Repair** | Reset `1.0` | Immediate lane pin | Spawns 2 sibling variant cards | Exits after 2 consecutive `Good/Easy` |

### 10.1 Worked Misconception Escalation Flow

```text
  Student misses `ERR_UNK_NEG` in Reasoning Gym (conf: 85%)
         |
         +--> [Immediate] Quiz Repair Lane adds 1 conceptual MCQ + 1 mini-pedigree card
         +--> [Card 1 correct @ 75%] Stability climbs; 1 clean rep left
         +--> [Card 2 correct @ 80%] Misconception marked "Recovering -> Resolved"
         +--> [Progress page] Radar spoke for ERR_UNK_NEG shrinks from 0.74 -> 0.28
         +--> [30 days later] 1 retention check card re-appears automatically
```

---

## 11. Complete JSON Payload Contract (Attempt & Review)

```json
{
  "request": {
    "cardId": "qz_card_2091",
    "selectedOptionIds": ["opt_A"],
    "confidencePct": 80,
    "elapsedMs": 14820,
    "hintsUsed": 0
  },
  "response": {
    "attemptId": "att_0f81cc",
    "cardId": "qz_card_2091",
    "correct": false,
    "correctOptionIds": ["opt_B"],
    "engineRationale": "II-3 has no assay/exam on record (unknown ◌), so she provides zero falsifying evidence against AD.",
    "brierDelta": 0.64,
    "calibrationLabel": "overconfident",
    "misconception": {
      "errorCode": "ERR_UNK_NEG",
      "label": "Treated untested relative as negative",
      "miniLessonBody": "○ means verified absent; ◌ means untested/unknown.",
      "conceptSlug": "epistemic-states-unknown-vs-absent",
      "recommendedGymDrillId": "unknown-vs-absent"
    },
    "easyGradeAllowed": false
  }
}
```

---

## 12. Responsive Layout & Breakpoints

| Breakpoint | Width | Layout Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | Centered `780px` card stage + right `280px` 7-Day Forecast & Queue Health drawer |
| **Tablet** | `768px–1279px` | Full-width stage (`px-6`); 7-Day Forecast moves to compact horizontal card strip above topic sets |
| **Mobile** | `< 768px` | Full-bleed cards; SRS rating buttons render `2×2` grid (`min-h-[56px]` thumb-friendly); confidence chips scroll horizontally |

---

## 13. Component Acceptance Checklist (QA / E2E)

- [ ] `Check Answer` stays disabled until both answer choice and confidence rating (`50–100%`) are set.
- [ ] `4 — Easy` remains locked (`aria-disabled="true"`) whenever answer is wrong OR confidence `< 70%`.
- [ ] Choosing `1 — Again` re-queues the card `+4` positions later inside the current session.
- [ ] Every incorrect answer displays a clickable misconception tag linking to `/learn/concepts/:slug` and `/learn/gym/:drill`.
- [ ] Exam Readiness mode locks Hint Ladder and shows slate-blue `"Hints locked"` top pill.
- [ ] Offline review queues completed grades in IndexedDB and syncs idempotently on reconnect.
- [ ] Focus moves cleanly to verdict heading after grading without scrolling away from context.
- [ ] All forecast chart bars expose exact counts inside the Data Table Toggle view.
- [ ] Keyboard shortcuts (`A–E`, `Shift+1–4`, `Ctrl+Enter`, `1–4`) drive an entire 14-card session hands-free.

---

## 14. Anti-Patterns to Reject

- **Do NOT** unlock `4 — Easy` after a wrong answer or wild 50% lucky guess — it corrupts the SRS curve.
- **Do NOT** pile 100+ overdue cards visually as a guilt wall; cap daily display to `"Due today: 14 · +23 queued"` with calm copy.
- **Do NOT** turn Quiz into a passive flashcard flipper with no confidence rating or objective check.
- **Do NOT** reveal explanations only as `"Wrong, answer is B"` without naming the misconception tag and offering a next drill.
- **Do NOT** allow Hint Ladder peeks when a learner enters an `Exam Readiness` set.
- **Do NOT** use fake real-world patient case studies; every prompt carries synthetic IDs (`SYN-QZ-*`).
- **Do NOT** schedule repeat identical wording cards back-to-back in Repair Lane — always serve fresh synthetic pedigree variants testing the same `errorCode`.

---

## 15. Diagnostic Question Authoring Schema & Distractor Quality

Every question inside the Quiz & Review bank carries **structured misconception distractors** so guessing wrong diagnoses *why* rather than merely marking a failure:

```ts
export interface AuthoredQuizBlueprint {
  blueprintId: string;
  topicSlug: string;
  targetSkillId: string;
  difficultyLogit: number;          // IRT 1PL parameter (-2.0 .. +2.0)
  syntheticFamilyId?: string;
  stemTemplate: string;
  correctOptionId: string;
  distractors: Array<{
    optionId: string;
    mapsToErrorCode: string;        // e.g. "ERR_UNK_NEG"
    whyPlausibleToStudent: string;  // authoring QA note
    miniLessonSlug: string;
  }>;
  hintLadder: [string, string, string]; // Nudge, Strategy, Partial Reveal
  engineRuleRefs: string[];         // e.g. ["F050", "R6"]
  reviewedByDomainLead: boolean;
}
```

### 15.1 IRT Adaptive Selection Policy (Diagnostic Topic Sets)

```text
  Current student skill estimate: θ (starts at 0.0, updated after each item)
  Candidate pool filter:
    1. Exclude cards seen within last 48 hours
    2. Prefer items with |difficultyLogit - θ| <= 0.45  (~60–75% target success)
    3. Guarantee >= 1 item probing the student's top active `ERR_*` tag
    4. Never repeat two consecutive items sharing the same synthetic family ID
```

### 15.2 Telemetry Events (Non-PII Learning Analytics)

- `learn.quiz.session_started` `{ source, cardCount, hintsDisabled }`
- `learn.quiz.attempt_submitted` `{ cardId, correct, confidencePct, brierDelta, errorCode? }`
- `learn.srs.grade_committed` `{ cardId, grade, prevStabilityDays, nextStabilityDays }`
- `learn.quiz.misconception_repaired` `{ errorCode, repsToGraduate }`
- `learn.quiz.offline_sync_flushed` `{ queuedCount, failedCount }`

### 15.3 i18n Key Namespace Preview

| Key | Default English (`en`) | Placeholder Notes |
| :--- | :--- | :--- |
| `quiz.hub.dueTitle` | `Due today ({count} cards)` | Plural-safe ICU string |
| `quiz.easyLocked.reason` | `Requires correct answer and at least {min}% confidence` | Used in `aria-describedby` |
| `quiz.misconception.badge` | `Misconception linked: {code}` | Paired with readable label |
| `quiz.offline.pendingSync` | `Saved locally · {count} reviews waiting to sync` | Top status strip |
| `quiz.examReadiness.banner` | `Exam Readiness — hints and tutor checks locked` | Neutral slate banner |

---

*Cross-references:* [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) · [16_concepts_encyclopedia_and_interactive_glossary.md](./16_concepts_encyclopedia_and_interactive_glossary.md) · [18_my_progress_misconception_radar_and_calibration.md](./18_my_progress_misconception_radar_and_calibration.md) · [19_notebook_saved_explanations_and_export.md](./19_notebook_saved_explanations_and_export.md)
