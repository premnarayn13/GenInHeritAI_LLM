# GenInherit Learn — 06. Learn Home & Daily Reasoning Challenge

```text
================================================================================
 DOCUMENT   : 06_learn_home_and_daily_reasoning_challenge.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/home (primary dashboard after login & safety gate)
 DATA SCOPE : SYNTHETIC DATA ONLY
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Show the student their next best reasoning habit in 3 seconds —
               calm bento layout, zero toxic gamification, calibration-first."
================================================================================
```

## 1. Strategic Layout & Bento Grid Architecture

`/learn/home` answers four questions at a single glance without scrolling past
marketing banners:
1. **Where did I leave off?** (Primary Hero Bento card — 1-click resume)
2. **What is today's Daily Reasoning Challenge?** (Signature interactive card — 3-minute habit builder)
3. **Where is my weakest reasoning habit right now?** (Misconception Radar mini-card)
4. **How well does my confidence match reality?** (Calibration Sparkline card)

### 1.1 Desktop 12-Column Bento Grid Wireframe (`>= 1280px`)

```text
+------------------------------------------------------------------------------+
| Greeting: Good evening, Maya  ·  Path: Mendelian Patterns II  [SYNTHETIC]    |
| Habit goal today:  [ ◐ 1 of 1 reasoning step done ]   4-day reasoning streak |
+------------------------------------------------------------------------------+
|                                                                              |
|  +-------------------------------------------+  +-------------------------+  |
|  | [COL 1-8] CONTINUE WHERE YOU LEFT OFF     |  | [COL 9-12] DAILY        |  |
|  |                                           |  | REASONING CHALLENGE     |  |
|  |  Case SYN-014 · Maternal Uncle Pattern    |  |                         |  |
|  |  Mode: Predict-then-Reveal   [Tier 2]     |  |  Thu · Case D-2026-363  |  |
|  |  Step 3 of 5 saved · 2 min ago            |  |  "Unknown or Absent?"   |  |
|  |                                           |  |                         |  |
|  |   (I-1)--[]--(I-2 ◌///)                   |  |    (I-1 ●)--(I-2 ◌///)  |  |
|  |       |                                   |  |        |                |  |
|  |   [II-1 ●]  (II-2 ◌///)                   |  |    [II-1 ○]             |  |
|  |                                           |  |                         |  |
|  |  Evidence mix: [● 2 | ◑ 1 | ◌/// 2]       |  |  Quick commit: Can you  |  |
|  |                                           |  |  rule out AD here?      |  |
|  |  [ Resume Case Studio -> ]  [ Hint: 2/3 ] |  |  [Yes] [No] [Need info] |  |
|  +-------------------------------------------+  |  +1 bonus hint on pass! |  |
|                                                 +-------------------------+  |
|  +----------------------------+  +---------------------+  +---------------+  |
|  | [COL 1-5] WEAKEST SKILL    |  | [COL 6-9]           |  | [COL 10-12]   |  |
|  | THIS WEEK                  |  | CALIBRATION CARD    |  | MASTERY RING  |  |
|  |                            |  |                     |  |               |  |
|  |  [⚑ Unknown ≠ Absent]      |  |  Confidence vs Hit  |  |     ╭───╮     |  |
|  |  Triggered 3x in 5 cases   |  |  100|      · · /    |  |    │ 68% │    |  |
|  |                            |  |   50|    ●   /      |  |     ╰───╯     |  |
|  |  "You ruled out AR twice   |  |    0|__/___/___     |  |  Mendelian II |  |
|  |   using an untested aunt." |  |      0   50  100%   |  |  2 nodes left |  |
|  |                            |  |  "80% sure, 60% hit"|  |  until Unlock |  |
|  |  [ Start 2-min Gym drill ] |  |  [ Practise -> ]    |  |  [View Path]  |  |
|  +----------------------------+  +---------------------+  +---------------+  |
|                                                                              |
|  +------------------------------------------------------------------------+  |
|  | [COL 1-12] QUICK JUMP & RECENT WORK                                    |  |
|  |  Case SYN-011 (X-linked) · ✓ Solved · Calibration ±4%  [Replay trace]  |  |
|  |  What-if: Penetrance drop 0.9 -> 0.5 (draft)           [Open Lab]      |  |
|  |  Code Lab: Bayesian carrier posterior template         [Run notebook]  |  |
|  |  Spaced-repetition queue: 4 cards due today            [Start Quiz]    |  |
|  +------------------------------------------------------------------------+  |
+------------------------------------------------------------------------------+
```

### 1.2 Tablet (`768–1279px`) & Mobile (`< 768px`) Reflow

```text
TABLET (8 cols):
  Row 1: Continue Hero (8 cols)
  Row 2: Daily Challenge (4 cols) | Mastery Ring (4 cols)
  Row 3: Weakest Skill (4 cols)   | Calibration Card (4 cols)
  Row 4: Recent Work list (8 cols)

MOBILE (4 cols, stacked in priority order):
  1. Daily Reasoning Challenge (compact inline commit buttons!)
  2. Continue Where You Left Off
  3. Mastery Ring + Streak compact banner
  4. Weakest Skill drill button
  5. Calibration mini-bar
  6. Recent Work (top 3 items + "See all")
```

---

## 2. Deep Dive: Daily Reasoning Challenge Card

The Daily Challenge is a **single micro-problem** (60–120 seconds) refreshed at
midnight local time, deterministically keyed by date and the learner's active
mastery tier.

### 2.1 Four Interactive States Inside the Card

```text
STATE A: UNSOLVED (Predict First — ZERO Spoilers)
+-----------------------------------------+
| DAILY CHALLENGE · Thu                   |
| "Can you rule out AD inheritance?"      |
|   (mini SVG pedigree: 3-4 nodes)        |
|                                         |
| 1. Your verdict:                        |
|    [ Yes, ruled out ] [ No ] [Unsure]   |
| 2. How sure are you?                    |
|    (50%) --------●---------- (100%) 75% |
|                                         |
| [ Lock in answer ]     0:00 (no timer   |
|                         pressure shown!)|
+-----------------------------------------+

STATE B: EVALUATING (Quick Coaching Check)
+-----------------------------------------+
|  [●] Checking the lattice…       0.4 s  |
|  Comparing against rule R-AD-SKIP.      |
+-----------------------------------------+

STATE C: CORRECT (Calm Sky-Cyan Mastery Pulse)
+-----------------------------------------+
|  [✓] Sharp reasoning!      +1 hint tok  |
|  You were 75% sure & correct (+calibr.) |
|                                         |
|  Why: I-2 is Unknown [◌///], NOT        |
|  affected=false. AD remains compatible. |
|  [EV: I-2◌///]  [F050 lattice]          |
|                                         |
|  [ Open full trace -> ]  [ Share note ] |
+-----------------------------------------+

STATE D: MISCONCEPTION CAUGHT (Supportive, Never Shaming)
+-----------------------------------------+
|  [⚑] Close — one trap caught you        |
|  You chose: "Yes, ruled out" (85% sure) |
|                                         |
|  Catch: You treated I-2 [◌///] as       |
|  unaffected [○]. Untested ≠ negative!   |
|  Next time: check glyph hatch first.    |
|                                         |
|  [ Try 2-min Unknown Drill ]  [Why? v]  |
+-----------------------------------------+
```

---

## 3. Exact CSS / Tailwind Specs

```css
/* styles/learn-home.css */
.home-bento-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 20px;
  max-width: 1440px;
  margin-inline: auto;
}

/* Primary Hero Card — subtle sky-cyan radial wash */
.bento-hero {
  background: var(--portal-hero-grad);
  border: 1px solid var(--portal-soft-border); /* #BAE6FD */
  border-radius: var(--radius-xl);            /* 14px */
  padding: 24px;
  transition: border-color 180ms ease, box-shadow 180ms ease;
}
.bento-hero:hover {
  border-color: var(--portal-accent-bright);  /* #0EA5E9 */
  box-shadow: var(--shadow-sm);
}

/* Standard Bento Card */
.bento-card {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-xl);
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}

/* Daily Challenge Commit Chip */
.daily-choice-btn {
  flex: 1 1 0%;
  min-height: 44px;
  padding: 8px 10px;
  border-radius: var(--radius-md);
  border: 1.5px solid var(--line);
  background: #FFFFFF;
  color: var(--ink-900);
  font-size: 0.875rem;
  font-weight: 500;
  cursor: pointer;
  transition: all 140ms var(--ease-standard);
}
.daily-choice-btn:hover {
  border-color: var(--portal-accent-bright);
  background: var(--portal-soft);
}
.daily-choice-btn[aria-pressed="true"] {
  border-color: var(--portal-accent);
  background: #E8F6FD;
  color: #0B6B9E;
  font-weight: 600;
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.16);
}

/* Mastery Ring SVG Animation */
.mastery-ring-arc {
  stroke: #0EA5E9;
  stroke-linecap: round;
  transition: stroke-dashoffset 600ms var(--ease-emphasized);
}

@media (max-width: 1279px) {
  .home-bento-grid { grid-template-columns: repeat(8, minmax(0, 1fr)); gap: 16px; }
}
@media (max-width: 767px) {
  .home-bento-grid { grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
}
```

**Tailwind Classes for Calibration Card:**
- Wrapper: `rounded-bento bg-white border border-line p-5 flex flex-col gap-3`
- Overconfidence hint pill: `inline-flex items-center gap-1 rounded-full bg-[#FEF3C7] text-[#92400E] px-2.5 py-0.5 text-xs font-semibold tabular-nums`
- Well-calibrated pill: `inline-flex items-center gap-1 rounded-full bg-[#E6F6F4] text-[#0F766E] px-2.5 py-0.5 text-xs font-semibold tabular-nums`

---

## 4. TypeScript Props & Data Contracts

```ts
// types/learn-home.ts
import type { CertaintyCounts, EpistemicState } from './epistemic';

export interface MiniPedigreePreview {
  nodes: Array<{
    id: string;
    sex: 'male' | 'female' | 'unknown';
    state: EpistemicState;
    x: number;
    y: number;
  }>;
  edges: Array<{ from: string; to: string; kind: 'partner' | 'parent_child' }>;
}

export interface ResumeCaseCardData {
  caseId: string;
  title: string;
  mode: 'explore' | 'predict' | 'exam';
  difficultyTier: 1 | 2 | 3 | 4;
  stepProgress: { completed: number; total: number };
  lastSavedIso: string;
  evidenceMix: CertaintyCounts;
  preview: MiniPedigreePreview;
}

export interface DailyChallengeData {
  challengeId: string;          // e.g. "D-2026-363"
  dateIso: string;
  prompt: string;
  skillTag: string;             // e.g. "Unknown vs Absent"
  choices: Array<{ id: string; label: string }>;
  preview: MiniPedigreePreview;
  bonusHintTokens: number;      // default: 1
  status: 'unsolved' | 'correct' | 'misconception';
  attempt?: {
    choiceId: string;
    confidencePercent: number;  // 50..100
    explanation: string;
    evidenceIds: string[];
    misconceptionCode?: string;
    drillSlug?: string;
  };
}

export interface WeakestSkillCardData {
  errorCode: string;
  title: string;
  occurrencesLast7Days: number;
  casesSampled: number;
  plainSummary: string;
  recommendedDrillId: string;
  estimatedMinutes: number;
}

export interface CalibrationPoint {
  bucketLabel: string;          // e.g. "60-70%"
  statedAvg: number;            // 0..1
  actualAccuracy: number;       // 0..1
  sampleCount: number;
}

export interface CalibrationSummary {
  ece: number;                  // Expected Calibration Error (0..1)
  headline: string;             // e.g. "80% sure, 60% right"
  status: 'well_calibrated' | 'overconfident' | 'underconfident' | 'insufficient_data';
  buckets: CalibrationPoint[];
  totalGradedPredictions: number;
}

export interface RecentWorkItem {
  id: string;
  kind: 'case' | 'whatif' | 'code' | 'quiz' | 'builder';
  title: string;
  statusLabel: string;
  route: string;
  timestampIso: string;
  actionLabel: string;
}

export interface LearnHomePayload {
  greetingName: string;
  activePathTitle: string;
  masteryPercent: number;
  nodesUntilNextUnlock: number;
  reasoningStreakDays: number;
  habitGoalMetToday: boolean;
  resumeCase: ResumeCaseCardData | null;
  dailyChallenge: DailyChallengeData;
  weakestSkill: WeakestSkillCardData | null;
  calibration: CalibrationSummary;
  spacedRepDueCount: number;
  recentWork: RecentWorkItem[];
  isSynthetic: true;
}
```

### 4.1 Sample JSON Payload (`GET /api/learn/v1/home`)

```json
{
  "greetingName": "Maya",
  "activePathTitle": "Mendelian Patterns II",
  "masteryPercent": 68,
  "nodesUntilNextUnlock": 2,
  "reasoningStreakDays": 4,
  "habitGoalMetToday": true,
  "dailyChallenge": {
    "challengeId": "D-2026-363",
    "dateIso": "2026-12-29",
    "prompt": "Can you rule out autosomal dominant (AD) inheritance from this trio?",
    "skillTag": "Unknown vs Absent",
    "choices": [
      { "id": "yes", "label": "Yes, ruled out" },
      { "id": "no", "label": "No, still possible" },
      { "id": "need_info", "label": "Need more info" }
    ],
    "bonusHintTokens": 1,
    "status": "unsolved"
  },
  "calibration": {
    "ece": 0.14,
    "headline": "When you say 80% sure, you're right ~62% of the time.",
    "status": "overconfident",
    "totalGradedPredictions": 19
  },
  "isSynthetic": true
}
```

---

## 5. Interaction Flows & Edge Cases

### 5.1 Daily Challenge Submission Flow

```text
Student taps verdict choice [ No, still possible ]
  --> Slider unlocks default 70% (range 50%–100%, step 5%)
  --> Student slides to 80%, clicks [ Lock in answer ]
        --> POST /api/learn/v1/daily/D-2026-363/submit
        --> Inline micro-loader ("Checking the lattice…")
        --> Returns outcome:
              correct       -> teal ring + "+1 hint token" pulse in top bar
              misconception -> supportive card + [ Try 2-min drill ]
        --> Updates Calibration bucket immediately + marks habit goal met!
```

### 5.2 Calibration Card "Insufficient Data" Handling

Before a student logs at least **5 graded predictions**, do NOT plot a noisy
single dot chart that misleads them. Instead show a calm empty chart frame
with diagonal dotted guideline and progress bar:
`"3 of 5 predictions logged — solve 2 more cases in Predict-then-Reveal mode to unlock your calibration curve."`

### 5.3 Brand-New Student First-Day Home

If `resumeCase === null`, the Hero Bento Card adapts gracefully into a
**Start Your First Dojo Case** launchpad featuring:
- Recommended starter case (`SYN-001 · Classic Vertical Transmission`, Tier 1, ~6 min)
- Secondary link: `[ Open Epistemic Primer (2 min) ]`

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Behaviour |
| :--- | :--- |
| **Loading** | Exact bento grid skeleton mirroring 8/4 + 5/4/3 + 12 layout with cool `.skeleton-learn` shimmer (zero layout shift on resolve). |
| **Empty (Day 1 learner)** | Hero shows Starter Case CTA; Weakest Skill reads *"No recurring misconceptions yet — great baseline!"*; Calibration shows `0 / 5` tracker. |
| **Empty (All caught up)** | When Daily Challenge is solved & 0 due reviews, show calm teal check: *"Daily reasoning habit complete. Explore Case of the Week or Code Lab when ready."* |
| **Error (Home API 500)** | Render partial cached cards where available; failing widget shows compact retry button + `Request ID` without breaking the whole page. |
| **Offline** | Cached Home data displays with subtle top notice; Daily Challenge submission queues locally with note *"Will grade when back online"* or disables lock button clearly. |
| **Reduced Motion** | Mastery ring renders at final offset immediately; Daily Challenge result fades cleanly without pop scale; shimmer stops. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `R` | Resume active case (`Continue where you left off`) |
| `D` | Focus Daily Reasoning Challenge choices |
| `1` / `2` / `3` | Select Daily Challenge choice when card focused |
| `ArrowLeft` / `ArrowRight` | Adjust confidence slider (`5%` steps) |
| `Enter` | Lock in Daily Challenge answer |
| `P` | Jump to Learning Path (`/learn/path`) |

---

## 8. WCAG 2.2 AA Rules

- **Chart accessibility (SC 1.1.1):** Calibration scatter/curve chart lives inside `<ChartFrame>` with descriptive `aria-label` plus a `[View as table]` toggle listing `Bucket | Stated | Actual | N`.
- **Slider accessibility:** Confidence range slider exposes `aria-label="How confident are you in your answer?"` and `aria-valuetext="75 percent confident"`.
- **Choice group semantics:** Daily Challenge choices use `role="radiogroup"` with `aria-checked` states and clear visible focus ring `#0EA5E9`.
- **No rushed timers:** Daily Challenge deliberately avoids countdown clocks that punish learners using screen readers or keyboard navigation (SC 2.2.1).
- **Heading hierarchy:** One `<h1>` (`Good evening, Maya`), `<h2>` for each bento region, semantic `<section aria-labelledby="...">`.

---

## 9. Backend API & Learning Service Mapping

| Widget | Endpoint | Service |
| :--- | :--- | :--- |
| Full dashboard hydration | `GET /api/learn/v1/home` | New Learning State Service (#3) |
| Submit Daily Challenge | `POST /api/learn/v1/daily/{id}/submit` | Learning State Service + `F050` lattice check |
| Calibration curve & buckets | `GET /api/learn/v1/calibration` | Learning State Service (#3) |
| Launch Weakest Skill drill | `GET /api/learn/v1/gym/drills/{id}` | Learning State Service (#3) + Case Library (#4) |
| Spaced-repetition due count | `GET /api/learn/v1/quiz/due` | Learning State Service (#3) |
| Preview mini-pedigree SVG | `GET /api/learn/v1/cases/{id}/preview` | Case Library Service (#4) — solution stripped! |

> **Security invariant:** `GET /api/learn/v1/cases/{id}/preview` and
> `GET /api/learn/v1/home` MUST NEVER include the Daily Challenge's correct
> `choiceId` or explanation in the initial response payload — solutions are
> returned ONLY after `POST .../submit`.

---

## 10. Anti-Patterns (Strictly Forbidden)

1. **No Sending Daily Answer in Client Payload:** Never evaluate Daily Challenge answers via client-side JSON; always verify server-side after commit.
2. **No XP Coins, Loot Boxes, or Leaderboards on Home:** Home stays calm, academic, and distraction-free (optional anonymous Case of the Week board lives only inside `/learn/cases`).
3. **No Punishment Banners for Broken Streaks:** Missing a day resets gently to `0` or pauses with *"Welcome back — ready for one short case?"*.
4. **No Showing Bare `80%` Calibration Score Without Sample Size:** Always show `(n = 19 predictions)` so learners appreciate small-sample variance.
5. **No Auto-Starting Audio or Video Cards on Load.**
6. **No Crowding Home with 12 Equal Cards:** Maintain clear visual hierarchy — 1 Hero + 1 Daily + 3 supporting metrics + 1 Recent strip.
7. **No Countdown Clocks on Daily Reasoning Challenge:** Train careful reasoning, not impulsive tapping.
8. **No Hiding Unknown Hatching in Mini Pedigree Previews:** Even `140px` preview SVGs preserve diagonal hatch for `◌`.
9. **No Duplicate Navigation Grids:** Do not repeat every sidebar link as big tiles on Home.
10. **No Clipped Greeting Names:** Support long international names smoothly via `truncate` with full tooltip on narrow phones.

---

## 11. QA & Verification Checklist

- [ ] Bento grid shifts cleanly across `1440px` (12-col), `900px` (8-col), and `390px` (4-col) with zero overflow.
- [ ] Network payload inspection confirms Daily Challenge solution is absent before submission.
- [ ] Solving Daily Challenge updates Calibration card AND increments top-bar Hint Budget by `+1` atomically.
- [ ] Brand-new account (`0` attempts) displays welcoming Starter Case hero and `0 / 5` Calibration tracker.
- [ ] `<ChartFrame>` table toggle exposes exact Calibration buckets to keyboard and screen-reader users.
- [ ] Reduced-motion disables mastery ring sweep animation and Daily Challenge card pop.
