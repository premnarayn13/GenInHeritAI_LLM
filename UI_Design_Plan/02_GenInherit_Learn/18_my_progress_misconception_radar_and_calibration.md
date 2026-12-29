# 18 — My Progress, Misconception Radar & Calibration (`/learn/progress`)

```text
====================================================================================================
 DOCUMENT  : 18_my_progress_misconception_radar_and_calibration.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/progress  |  /learn/progress/portfolio  |  /learn/progress/export
 DATA MODE : SYNTHETIC DATA ONLY — personal reasoning telemetry, zero public shaming/leaderboards
 DENSITY   : Comfortable (16px body, tabular-nums on every score, Brier, ECE, and hour metric)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose & Learning-Science Metrics

Most education dashboards obsess over shallow vanity counters (hours logged, badges clicked). **My Progress** (`/learn/progress`) instead visualizes the **three core competencies** of GenInherit Learn:

1. **Mastery Map** — skill proficiency across the 8 Learning Path domains, gated by *calibrated reasoning accuracy* rather than time spent.
2. **Misconception Radar** — radial chart + ranked table of the student's recurring biology-engine error codes (`ERR_UNK_NEG`, `ERR_XLINK_M2M`, `ERR_AGE_PEN_BIN`, `ERR_CARRIER_SKIP`, `ERR_LOOP_PATH`, `ERR_ASSAY_SCOPE`), each clickable straight into a targeted Gym drill.
3. **Calibration Curve (Reliability Diagram)** — plots the learner's **stated confidence** (`50%–100%`) against **actual accuracy** across all attempts. Computes **ECE (Expected Calibration Error)** and **Brier Score**, teaching future clinicians/researchers *when they do not know enough to be certain*.
4. **Portfolio & Optional Certificate Export** — curated archive of the learner's best saved explanations + printable PDF/JSON mastery summary for an instructor (no public leaderboard exposure).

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

/* Progress Chart Tokens */
--radar-current-fill:   rgba(14, 165, 233, 0.22);
--radar-current-stroke: #0B6B9E;
--radar-prior-stroke:   #94A3B8;
--cal-perfect-line:     #64748B;
--cal-overconf-tint:    rgba(217, 119, 6, 0.14);
--cal-underconf-tint:   rgba(13, 148, 136, 0.12);
--cal-curve-stroke:     #1252B8;
```

### 2.1 Mastery Node States (Consistent with `/learn/path`)

| Mastery State | Glyph | Color | Gate Criterion |
| :--- | :---: | :--- | :--- |
| Mastered | `●` | Solid `#0D9488` / `#1252B8` | Accuracy `>= 85%` AND `|ECE| <= 0.08` over `>= 6` reps |
| Developing | ◑ | Half-filled gradient | Accuracy `55%–84%` or `ECE > 0.08` |
| Needs focus | `◐` | Amber zigzag | Repeated `ERR_*` misconception `>= 2` times in 7 days |
| Not started | `◌` | Dotted ring + hatch | 0 completed attempts in domain |

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Main My Progress Dashboard (`/learn/progress`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit Learn] [My Progress] [Range: Last 30 days v] [SYNTHETIC DATA] [Export PDF]  |
+----------+---------------------------------------------------------------------------------------+
| SIDEBAR  |  MY PROGRESS  —  Personal Reasoning Telemetry (private to you)                        |
|          |                                                                                       |
| Learn    |  TOP KPI STRIP (4 cards, tabular-nums):                                               |
|  Home    |  +-----------------+ +-----------------+ +------------------+ +--------------------+  |
|  Path    |  | Overall Mastery | | Clean Streak    | | Calibration ECE  | | Active Repairs     |  |
| Practise |  | 64%  (▲ +9%)    | | 9 clean reps    | | 0.09 (good-fair) | | 2 misconceptions   |  |
|  Cases   |  | 5/8 domains dev | | Best: 17 reps   | | Brier: 0.184     | | 14 SRS cards due   |  |
|  Gym     |  +-----------------+ +-----------------+ +------------------+ +--------------------+  |
|  What-if |                                                                                       |
|  Builder |  +------------------------------------+  +-----------------------------------------+  |
|  Quiz    |  | MISCONCEPTION RADAR (ChartFrame)   |  | CALIBRATION CURVE (ChartFrame)          |  |
| Build    |  |   (Higher radius = MORE errors!)   |  |  Actual Acc                             |  |
|  Code    |  |                                    |  |  100% |                        / (perf) |  |
| Ref      |  |          ERR_UNK_NEG (0.68)        |  |   80% |                   *  /          |  |
|  Concepts|  |               /\                   |  |   60% |            *    /   [Overconf   |  |
| Me       |  |  ASSAY (0.21)<  >XLINK (0.14)      |  |   50% |       * /           zone amber] |  |
| >Progress|  |               \/                   |  |       +----+----+----+----+----         |  |
|  Notebook|  |     CARRIER (0.49)  AGE (0.31)     |  |           50   65   80   95  100%       |  |
|          |  |                                    |  |          Stated Confidence (bin n>=5)   |  |
|          |  |  - Solid: last 30d  -- Dashed: prev|  |                                         |  |
|          |  |  [Data Table] [Explain Radar]      |  |  Insight: "At 80% sure, you're right    |  |
|          |  +------------------------------------+  |  64% of the time. Slow down on ◌!"      |  |
|          |                                          |  [Data Table] [Practice Calibration ->] |  |
|          |                                          +-----------------------------------------+  |
|          |                                                                                       |
|          |  DOMAIN MASTERY MAP (horizontal progress bars + next action)                          |
|          |  Epistemic Vocabulary     [======----] 58%  ◐ Focus   [Drill ERR_UNK_NEG ->]          |
|          |  Genotype & Notation      [=========-] 88%  ● Master  [Review]                        |
|          |  Mendelian Modes          [========--] 81%  ◑ Dev     [Case Challenge]                |
|          |  Kinship & Loops          [=====-----] 52%  ◑ Dev     [Open Code Lab]                 |
|          |  Penetrance & Age         [======----] 63%  ◑ Dev     [Open What-If]                  |
|          |  Special Mechanisms       [==--------] 22%  ◌ Early   [Start Path Node]               |
|          |                                                                                       |
|          |  BEST EXPLANATIONS PORTFOLIO (3 pinned)                    [Manage Portfolio ->]      |
|          |  1. SYN-FAM-118 — "Why untested II-3 cannot falsify XLR"   [View] [Include in PDF]    |
|          |  2. SYN-GYM-0412 — "Male-to-male falsifier proof"          [View] [Include in PDF]    |
+----------+---------------------------------------------------------------------------------------+
```

### 3.2 Instructor-Ready Summary Export Modal (`/learn/progress/export`)

```text
+----------------------------------------------------------------------+
| EXPORT LEARNING SUMMARY (SYNTHETIC COURSEWORK)                 [ x ] |
+----------------------------------------------------------------------+
| Format:     (o) Printable Certificate-Style PDF   ( ) JSON Portfolio |
| Period:     [ Last 30 days / Full Course v ]                         |
|                                                                      |
| Include sections:                                                    |
|  [x] Domain Mastery summary & ECE calibration score                  |
|  [x] Top resolved misconceptions (growth narrative)                  |
|  [x] Selected Portfolio explanations (2 pinned)                      |
|  [ ] Raw attempt timestamps (default OFF for privacy)                |
|                                                                      |
| Preview badge: "Verified on synthetic pedigrees only — NOT a         |
| clinical credential or diagnostic qualification."                      |
|                                                                      |
| Verification hash: sha256:9f4c...2a1b  (tamper-evident footer)       |
| [Cancel]                                         [Generate Export]   |
+----------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* KPI Summary Strip */
.progress-kpi-grid {
  @apply grid gap-4 grid-cols-1 sm:grid-cols-2 xl:grid-cols-4;
}

.progress-kpi-card {
  @apply bg-[var(--surface)] border border-[var(--line)] rounded-[10px]
         p-4 flex flex-col gap-1.5;
}
.progress-kpi-value {
  @apply text-[28px] leading-tight font-semibold tracking-tight
         font-mono tabular-nums text-[var(--ink-900)];
}

/* Two-Chart Observatory Row */
.progress-charts-grid {
  @apply grid gap-5 grid-cols-1 lg:grid-cols-2;
}

/* Mastery Bar Track */
.mastery-row {
  @apply grid grid-cols-[minmax(160px,220px)_1fr_110px_160px] gap-4
         items-center py-3 px-4 border-b border-[var(--line)] text-[15px];
}
.mastery-track {
  @apply h-2.5 w-full rounded-full bg-[var(--brand-50)] border border-[var(--line)] overflow-hidden;
}
.mastery-fill {
  @apply h-full rounded-full transition-all duration-300;
}
.mastery-fill[data-state="mastered"]   { @apply bg-[var(--status-ok)]; }
.mastery-fill[data-state="developing"] { @apply bg-[var(--portal-accent)]; }
.mastery-fill[data-state="focus"]      { @apply bg-[var(--status-warn)]; }
.mastery-fill[data-state="early"]      { @apply bg-[#94A3B8]; }

/* Print-Safe Certificate Layout */
@media print {
  .sidebar, .top-bar, .no-print { display: none !important; }
  .progress-export-sheet {
    box-shadow: none !important;
    border: 1px solid #0A2A5E !important;
    color: #0F1B2D !important;
  }
}
```

### 4.1 Pondering Words (Report Generation)

- `"Mapping your step"` — aggregating attempts into reliability bins & radar spokes
- `"Framing feedback"` — drafting concise calibration takeaway sentence
- `"Verifying against engine"` — attaching SHA-256 export hash on certificate summary

---

## 5. TypeScript Prop & Data Contracts

```ts
export type ProgressRange = '7d' | '30d' | '90d' | 'all';

export interface MisconceptionSpoke {
  errorCode: string;              // e.g. "ERR_UNK_NEG"
  shortLabel: string;             // e.g. "Unknown=Absent"
  fullLabel: string;              // e.g. "Treated untested relative as negative"
  currentRate: number;            // 0..1 (higher = MORE frequent error)
  previousRate: number;           // 0..1 for dashed comparison polygon
  attemptCount: number;
  trend: 'improving' | 'stable' | 'worsening';
  recommendedDrillId: string;
  conceptSlug: string;
}

export interface CalibrationBin {
  binLabel: string;               // e.g. "75–84%"
  meanConfidence: number;         // 0..1
  actualAccuracy: number;         // 0..1
  sampleCount: number;            // bins with n < 5 display hatched low-n warning!
  ciLow: number;
  ciHigh: number;
}

export interface DomainMasteryRow {
  domainId: string;
  title: string;
  masteryPct: number;             // 0..100
  state: 'mastered' | 'developing' | 'focus' | 'early';
  attemptsInPeriod: number;
  avgCalibrationGap: number;      // stated - actual (negative = underconf)
  nextActionLabel: string;
  nextActionRoute: string;
}

export interface ProgressDashboardPayload {
  range: ProgressRange;
  overallMasteryPct: number;
  masteryDeltaPct: number;
  cleanReasoningStreak: number;
  bestCleanStreak: number;
  eceScore: number;               // Expected Calibration Error (0 = ideal)
  brierScore: number;             // 0 = perfect, 0.25 = coin-flip at 50%
  totalReasoningTimeMin: number;
  activeRepairCount: number;
  srsDueCount: number;
  misconceptionSpokes: MisconceptionSpoke[];
  calibrationBins: CalibrationBin[];
  calibrationInsight: string;     // deterministic rule-based sentence
  domains: DomainMasteryRow[];
  portfolioEntries: Array<{
    entryId: string;
    title: string;
    caseId: string;
    pinnedForExport: boolean;
  }>;
  dataBadge: 'SYNTHETIC_DATA';
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Actionable Radar & Low-Sample Honesty

- **No silent fake certainty:** Any calibration bin with `n < 5` attempts renders a **hollow hatched marker (`◌`)** with tooltip `"Too few attempts (n=3) — keep practicing to stabilize this point"` and is excluded from the headline overconfidence warning.
- Clicking any **Misconception Radar spoke** opens a compact popover showing: exact count, trend arrow (`↓ improving`, `↑ rising`), `[Open Concept Mini-Guide]`, and `[Remediate in Gym]`.
- Switching time range (`7d / 30d / 90d / all`) updates all 4 KPIs, both charts, and mastery delta badges atomically.

### 6.2 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Cold start (0 attempts)** | Friendly onboarding card: `"Complete 5 drills to unlock your Calibration Curve & Misconception Radar"` with placeholder dashed ideal diagonal + `[Start 5-Rep Gym Mix]`. |
| **Low-n partial data** | Renders real points with explicit `n=3` count labels and hatched low-sample indicator — never hides bins or fakes smooth curves. |
| **Loading** | Skeleton KPIs (4 boxes) + flat square chart placeholders preserving aspect ratio (`CLS = 0`). |
| **Error** | Inline amber error banner with `request_id` + `[Retry]`; cached last-fetched summary stays visible read-only with timestamp. |
| **Offline** | Shows last-synced progress snapshot with `"Offline snapshot from 09:14"` badge; export disables until connected. |
| **Reduced motion** | Progress bar fills & SVG radar polygons snap immediately with no tweening. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `1`–`4` | Top bar | Switch date range (`7d`, `30d`, `90d`, `all`) |
| `T` | Focused ChartFrame | Toggle accessible Data Table view on Radar or Calibration chart |
| `P` | Progress page | Jump to Portfolio section |
| `Ctrl+P` | Progress / Export | Open print-safe certificate-style layout |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Mandatory Data Table Toggles:** Both the **Misconception Radar** and **Calibration Curve** live inside `ChartFrame` with one-click accessible tables:
   - Radar table: `[Error Code | Label | Error Rate % | Previous % | Trend | Action]`
   - Calibration table: `[Confidence Bin | Mean Conf | Actual Acc | 95% CI | n | Gap]`
2. **Non-color chart distinction:** Current radar polygon uses **solid `#0B6B9E` stroke + soft fill**; previous period uses **dashed `#94A3B8` stroke**. Overconfidence zone shows subtle hatch label `"Overconfident"` rather than amber tint alone.
3. **Direction + text labels:** Trends always pair icon + word (`▲ +9% improving`, `▼ -4% slipping`).
4. **Print contrast:** Certificate print stylesheet forces crisp `#0F1B2D` ink on pure `#FFFFFF` paper with zero faded grey footers.

---

## 9. Backend API & Learning-Service Mappings

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/learn/progress?range=30d` | Returns `ProgressDashboardPayload` | Strictly scoped to authenticated student |
| `GET /v1/learn/progress/portfolio` | Lists bookmarked/starred best explanations | Links to `/learn/notebook` |
| `PATCH /v1/learn/progress/portfolio/{id}` | Toggles `pinnedForExport` flag | Used in PDF summary |
| `POST /v1/learn/progress/export` | Generates tamper-evident PDF/JSON summary with SHA-256 footer | Always stamps `SYNTHETIC DATA ONLY` |

---

## 10. Anti-Patterns to Reject

- **Do NOT** show a bare ECE or Brier decimal without a plain-English sentence (`"At 80% sure, you're right 64% of the time"`).
- **Do NOT** plot smoothed spline curves over `n < 5` bins as if they were precise statistics — show discrete markers with CI error bars and `◌` low-n hatching.
- **Do NOT** display public class rankings or shame-based streaks; Learn rewards private **reasoning growth** and **calibration**.
- **Do NOT** frame an exported PDF summary as a `"Clinical Genetics Certification"` — prominently label `"Synthetic Coursework Summary — Not a Clinical Credential"`.
- **Do NOT** bury the misconception action link; every bad spoke must be 1 click away from remediation.

---

## 11. Sample Calibration Bin Calculation (Deterministic Formula)

For each attempt `i` with stated confidence `p_i ∈ [0.5, 1.0]` and binary correctness `y_i ∈ {0, 1}`:
- **Brier Score:** $\text{Brier} = \frac{1}{N} \sum_{i=1}^{N} (p_i - y_i)^2$ (lower is better; `0.00` = perfect, `0.25` = uniform guessing at 50%).
- **ECE (Expected Calibration Error):** $\text{ECE} = \sum_{b=1}^{B} \frac{|B_b|}{N} \left|\text{acc}(B_b) - \text{conf}(B_b)\right|$ across 4 standard bins (`50–64%`, `65–74%`, `75–84%`, `85–100%`).
- **Interpretation bands displayed in UI:** `<= 0.05` Excellent · `0.06–0.10` Good · `0.11–0.18` Developing · `> 0.18` Focus on confidence checks.

### 11.1 Responsive Breakpoints

| Breakpoint | Width | Layout Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | 4-col KPI strip, 2-col Radar + Calibration row, full-width Mastery table |
| **Tablet** | `768px–1279px` | 2-col KPI strip, stacked full-width charts, compact Mastery rows |
| **Mobile** | `< 768px` | 1-col KPI stack, horizontal swipe optional chart cards, Data Table promoted above tiny radial SVG |

---

## 12. Component Acceptance Checklist (QA / E2E)

- [ ] New learner with `0` attempts sees encouraging empty state + ideal dashed diagonal (never NaN or blank SVG).
- [ ] Bins with `n < 5` visibly show `◌` low-n hatching and explanatory tooltip.
- [ ] Clicking any Radar spoke offers direct jump to both Concept page and targeted Gym drill.
- [ ] Toggling `Data Table` renders exact numeric percentages matching visual points.
- [ ] Switching date range (`7d / 30d / 90d / all`) updates KPIs, Radar, and Calibration atomically.
- [ ] Exported PDF/JSON prominently includes `SYNTHETIC DATA ONLY` disclaimer + SHA-256 hash footer.
- [ ] Raw timestamps toggle defaults to OFF in export modal for learner privacy.

---

## 13. Worked JSON Payload (`GET /v1/learn/progress?range=30d`)

```json
{
  "range": "30d",
  "overallMasteryPct": 64,
  "masteryDeltaPct": 9,
  "cleanReasoningStreak": 9,
  "bestCleanStreak": 17,
  "eceScore": 0.09,
  "brierScore": 0.184,
  "totalReasoningTimeMin": 248,
  "activeRepairCount": 2,
  "srsDueCount": 14,
  "calibrationInsight": "At 80% sure, you're right 64% of the time. Pause on unknown (◌) nodes before locking high confidence.",
  "misconceptionSpokes": [
    {
      "errorCode": "ERR_UNK_NEG",
      "shortLabel": "Unknown=Absent",
      "fullLabel": "Treated untested relative as negative",
      "currentRate": 0.68,
      "previousRate": 0.74,
      "attemptCount": 12,
      "trend": "improving",
      "recommendedDrillId": "unknown-vs-absent",
      "conceptSlug": "unknown-vs-absent"
    },
    {
      "errorCode": "ERR_CARRIER_SKIP",
      "shortLabel": "Carrier Skip",
      "fullLabel": "Missed obligate carrier on unaffected branch",
      "currentRate": 0.49,
      "previousRate": 0.51,
      "attemptCount": 9,
      "trend": "stable",
      "recommendedDrillId": "obligate-carrier",
      "conceptSlug": "obligate-carrier"
    }
  ],
  "calibrationBins": [
    { "binLabel": "50-64%", "meanConfidence": 0.57, "actualAccuracy": 0.56, "sampleCount": 18, "ciLow": 0.34, "ciHigh": 0.76 },
    { "binLabel": "65-74%", "meanConfidence": 0.70, "actualAccuracy": 0.67, "sampleCount": 15, "ciLow": 0.42, "ciHigh": 0.85 },
    { "binLabel": "75-84%", "meanConfidence": 0.80, "actualAccuracy": 0.64, "sampleCount": 22, "ciLow": 0.43, "ciHigh": 0.81 },
    { "binLabel": "85-100%", "meanConfidence": 0.93, "actualAccuracy": 0.75, "sampleCount": 4, "ciLow": 0.30, "ciHigh": 0.95 }
  ],
  "dataBadge": "SYNTHETIC_DATA"
}
```

---

## 14. Learning-Science Detail: Radar & Mastery Computation

### 14.1 Six Canonical Spokes of the Misconception Radar

| Spoke Axis | Engine Error Code | Weight Formula | Primary Remediation Route |
| :--- | :--- | :--- | :--- |
| **Unknown = Absent** | `ERR_UNK_NEG` | Recency-weighted error rate (14d half-life) | `/learn/gym/unknown-vs-absent` |
| **X-Linked M2M** | `ERR_XLINK_M2M` | Recency-weighted error rate | `/learn/gym/impossible-transmission` |
| **Obligate Carrier** | `ERR_CARRIER_SKIP` | Recency-weighted error rate | `/learn/gym/obligate-carrier` |
| **Age / Penetrance** | `ERR_AGE_PEN_BIN` | Recency-weighted error rate | `/learn/gym/age-and-penetrance` |
| **Consang. Loop** | `ERR_LOOP_PATH` | Recency-weighted error rate | `/learn/gym/kinship-loop` |
| **Assay Scope** | `ERR_ASSAY_SCOPE` | Recency-weighted error rate | `/learn/concepts/assay-scope` |

### 14.2 Calibration Insight Rule Engine (Deterministic, No Hallucination)

Instead of asking an LLM to summarize numbers loosely, the insight banner uses deterministic rules:
1. Find the largest-sample bin (`n >= 5`) with `|meanConfidence - actualAccuracy| >= 0.12`.
2. If `meanConfidence > actualAccuracy`: emit `"At {conf}% sure, you're right {acc}% of the time. Pause on {topErrorGlyph} before locking high confidence."`
3. If `actualAccuracy > meanConfidence + 0.12`: emit `"You're slightly underconfident at {conf}% (right {acc}% of the time) — trust verified falsifiers!"`
4. Otherwise (all `n >= 5` bins within `±0.11`): emit `"Well calibrated across your practiced bins (ECE {ece})."`

### 14.3 Portfolio Curation Rules (`/learn/progress/portfolio`)

```text
  Maximum pinned entries per PDF certificate:  10 (keeps handout crisp: <= 4 pages)
  Default order:  Reverse chronological (drag or Up/Down arrows to reorder)
  Editable caption:  Optional 160-char reflection ("What I learned from this case")
  Verification footer:  SHA-256 over canonical JSON payload + date + SYNTHETIC DATA stamp
```

### 14.4 Accessible Chart Table Formats

**Misconception Radar Data Table:**

| Error Code | Pattern | Last 30d Error Rate | Previous 30d | Trend | Attempts | Action |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `ERR_UNK_NEG` | Unknown = Absent | `68%` | `74%` | ↓ Improving | `12` | `[Drill]` |
| `ERR_CARRIER_SKIP` | Carrier Skip | `49%` | `51%` | → Stable | `9` | `[Drill]` |

**Calibration Curve Data Table:**

| Confidence Bin | Mean Stated | Actual Accuracy | 95% CI | Sample (`n`) | Status |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `50–64%` | `57%` | `56%` | `34–76%` | `18` | Calibrated |
| `65–74%` | `70%` | `67%` | `42–85%` | `15` | Calibrated |
| `75–84%` | `80%` | `64%` | `43–81%` | `22` | Overconfident |
| `85–100%` | `93%` | `75%` | `30–95%` | `4` | `◌ Low n` |

---

## 15. Printable Certificate Layout Preview

```text
+----------------------------------------------------------------------+
|  GENINHERIT LEARN  —  REASONING MASTERY SUMMARY                      |
|  [ SYNTHETIC DATA ONLY · NOT A CLINICAL CREDENTIAL ]                 |
+----------------------------------------------------------------------+
|  Learner: AK (synthetic cohort demo)      Period: 2026-11-29..12-29  |
|  Overall Mastery: 64%  |  ECE: 0.09  |  Brier: 0.184  |  Streak: 9   |
+----------------------------------------------------------------------+
|  Domain Proficiency:                                                 |
|   * Epistemic Vocabulary     58% (Developing — active repair)        |
|   * Genotype & Notation      88% (Mastered)                          |
|   * Mendelian Modes          81% (Developing)                        |
|   * Kinship & Loops          52% (Developing)                        |
|   * Penetrance & Age         63% (Developing)                        |
|                                                                      |
|  Highlighted Explanations (2):                                       |
|   1. SYN-FAM-118 — "Why untested II-3 cannot falsify XLR"            |
|   2. SYN-GYM-0412 — "Male-to-male falsifier proof"                   |
+----------------------------------------------------------------------+
|  SHA-256: 9f4c8d1b...2a1b  |  Generated 2026-12-29 · GenInherit v1   |
+----------------------------------------------------------------------+
```

### 15.1 Privacy & Data-Minimization Guarantee

- Progress telemetry is **strictly private** to the authenticated student (future optional instructor cohort view is explicitly deferred in UX Plan §12.12).
- Deleting a student account purges all personal attempts, calibration bins, portfolio pins, and cached exports cleanly.
- Raw timestamps default to `OFF` in PDF/JSON exports to protect personal study schedules.

### 15.2 Telemetry Events (Non-PII)

- `learn.progress.viewed` `{ range, hasLowNBin }`
- `learn.progress.radar_spoke_clicked` `{ errorCode, trend }`
- `learn.progress.calibration_table_toggled` `{ open }`
- `learn.progress.export_generated` `{ format, includeTimestamps, pinnedCount }`

---

*Cross-references:* [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) · [14_quiz_review_and_spaced_repetition.md](./14_quiz_review_and_spaced_repetition.md) · [19_notebook_saved_explanations_and_export.md](./19_notebook_saved_explanations_and_export.md) · [20_responsive_accessibility_states_and_backend_map.md](./20_responsive_accessibility_states_and_backend_map.md)
