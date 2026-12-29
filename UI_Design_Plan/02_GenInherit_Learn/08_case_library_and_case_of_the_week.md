# GenInherit Learn — 08. Case Library & Case of the Week

```text
================================================================================
 DOCUMENT   : 08_case_library_and_case_of_the_week.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/cases (filtered synthetic catalogue + featured weekly case)
 DATA SCOPE : SYNTHETIC DATA ONLY (solutions strictly stripped server-side!)
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Browse synthetic families by the reasoning skill you want to
               sharpen — never spoil the inheritance mode in the card title!"
================================================================================
```

## 1. Anti-Spoiler Catalogue Principle

A fatal mistake in genetics case libraries is naming a card *"Case 14: X-Linked
Recessive Maternal Uncle"* — which hands away the answer before the student even
opens the pedigree! GenInherit Learn separates **neutral learner-facing titles**
(e.g., *"Case SYN-014 · Three Generations, One Silent Branch"*) from **optional
revealable archetype filter tags** (hidden by default behind a `"Show skill tags"`
toggle during blind practice!).

---

## 2. ASCII Wireframes

### 2.1 Case Library Overview (`/learn/cases`)

```text
+------------------------------------------------------------------------------+
|  CASE LIBRARY                              [SYNTHETIC DATA]   [ Blind Mode ] |
|  48 synthetic families · Generated & lattice-verified · Solutions hidden     |
+------------------------------------------------------------------------------+
|                                                                              |
|  +------------------------------------------------------------------------+  |
|  | [★] CASE OF THE WEEK · WEEK 52             Ends Sun 23:59  [Tier 3]    |  |
|  |                                                                        |  |
|  |  "The Two-Lab Discrepancy"  (SYN-W52)                                  |  |
|  |  +----------------------+   11 members · 3 generations · 2 conflicts   |  |
|  |  |  (I-1●)--(I-2 ◌///)  |   Recommended modes: Predict-then-Reveal     |  |
|  |  |       |              |   Your status: [ Not started ]               |  |
|  |  |  [II-1◐]  (II-2 ⬚)   |   214 learners reasoned · Median cal: ±8%    |  |
|  |  +----------------------+                                              |  |
|  |  [ Open Case Studio -> ]    [ Reasoning Quality Board (opt-in) ]       |  |
|  +------------------------------------------------------------------------+  |
|                                                                              |
|  FILTER BAR (Sticky on scroll)                                               |
|  [search: ID, title, gene class... ]   [Difficulty: All v] [Size: Any v]     |
|  [Status: All | Unsolved | Solved v]   [Skill tags: HIDDEN (eye-off) toggle] |
|  Quick chips:  [ All 48 ]  [ Has Unknowns ]  [ Conflicts ]  [ Loops ]  [New] |
|                                                                              |
|  CASE GRID (3 cols desktop / 2 tablet / 1 mobile, 20px gap)                  |
|  +------------------------+  +------------------------+  +-----------------+ |
|  | SYN-001      [Tier 1]  |  | SYN-009      [Tier 2]  |  | SYN-014 [Tier 2]| |
|  | "The Clear Father-Son" |  | "A Quiet Generation"   |  | "Silent Branch" | |
|  |  [ mini SVG pedigree ] |  |  [ mini SVG pedigree ] |  | [ mini SVG ]    | |
|  |  6 people · 3 gen      |  |  9 people · 3 gen      |  | 8 people · 3 gen| |
|  |  [● 3 | ○ 2 | ◌/// 1]  |  |  [● 3 | ○ 1 | ◌/// 5]  |  | [● 2 | ◌/// 4]  | |
|  |  ✓ Solved · Cal ±3%    |  |  ◔ Draft (step 2/5)    |  | ○ Unsolved      | |
|  |  [ Replay ]  [ Open ]  |  |  [ Resume -> ]         |  | [ Start -> ]    | |
|  +------------------------+  +------------------------+  +-----------------+ |
|                                                                              |
|  (Grid continues · Paginated 12 per page / "Load more" button)               |
+------------------------------------------------------------------------------+
```

### 2.2 Optional Anonymous Reasoning-Quality Board (Drawer inside Case of the Week)

Learn avoids speed-clicker leaderboards. If a learner opts in (hidden until
they submit their own attempt!), the drawer ranks **reasoning quality** (step
completeness + calibration accuracy) with **anonymous rotating handles**:

```text
+------------------------------------------------------+
| CASE OF THE WEEK · REASONING QUALITY BOARD           |
| Anonymous handles · Opt-in · Ranked by REASONING,    |
| NOT speed! (Unlocks after your Predict attempt.)     |
+------------------------------------------------------+
|  Privacy toggle: [x] Show me as "Calm-Albatross-42"  |
|                                                      |
|  Handle              | Falsifier | Cal Gap | Score   |
|  --------------------+-----------+---------+-------  |
|  Quiet-Kestrel-18    |   ✓ Exact |   ± 2%  |  98/100 |
|  Clear-Banyan-07     |   ✓ Exact |   ± 4%  |  95/100 |
|  Sharp-Heron-91      |   ✓ Exact |   ± 6%  |  93/100 |
|  Calm-Albatross-42*  |   ✓ Exact |   ± 9%  |  89/100 |
|                                                      |
|  * You · Top insight shared: "Spotted II-1 assay     |
|    excluded large deletions before trusting ○!"      |
|  [ Read peer reasoning notes (post-attempt) -> ]     |
+------------------------------------------------------+
```

### 2.3 Blind Mode vs. Study-by-Archetype Mode Banner

```text
When "Skill tags: VISIBLE" toggled ON:
  Each card subtly adds sky-cyan archetype chips:
  [ X-linked ]  [ Maternal uncle ]  [ Incomplete penetrance ]
  Slim info note: "Study tags shown — toggle Blind Mode above to practise cold."
```

---

## 3. Exact CSS / Tailwind Specs

```css
/* styles/case-library.css */
.cotw-hero {
  background: linear-gradient(125deg, #E8F6FD 0%, #FFFFFF 52%, #F2F7FE 100%);
  border: 1.5px solid #BAE6FD;
  border-inline-start: 4px solid #0B6B9E;
  border-radius: var(--radius-xl);
  padding: 24px;
  box-shadow: var(--shadow-xs);
}

.case-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 20px;
}

.case-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 18px;
  border-radius: var(--radius-xl);
  background: var(--surface);
  border: 1px solid var(--line);
  transition: border-color 160ms ease, box-shadow 160ms ease, transform 160ms var(--ease-emphasized);
}
.case-card:hover {
  border-color: var(--portal-accent-bright); /* #0EA5E9 */
  box-shadow: var(--shadow-sm);
  transform: translateY(-2px);
}

.case-preview-box {
  height: 112px;
  border-radius: var(--radius-md);
  background: #F6FAFF;
  border: 1px solid #DCE5F1;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.filter-bar-sticky {
  position: sticky;
  top: 56px; /* clears learn top bar */
  z-index: var(--z-sticky);
  background: rgba(242, 247, 254, 0.90);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line);
  padding: 12px 0;
}

@media (max-width: 1199px) {
  .case-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 767px) {
  .case-grid { grid-template-columns: 1fr; gap: 14px; }
}
@media (prefers-reduced-motion: reduce) {
  .case-card:hover { transform: none; }
}
```

**Tailwind Classes for Difficulty Tier Pills:**
- Tier 1 (Intro): `bg-[#E6F6F4] text-[#0F766E] border border-[#99F6E4]`
- Tier 2 (Core): `bg-[#E8F6FD] text-[#0B6B9E] border border-[#BAE6FD]`
- Tier 3 (Advanced): `bg-[#EBF3FE] text-[#1252B8] border border-[#C9DEFB]`
- Tier 4 (Expert): `bg-[#FEF3C7] text-[#92400E] border border-[#FDE68A]`

---

## 4. TypeScript Props & Data Contracts

```ts
// types/case-library.ts
import type { CertaintyCounts } from './epistemic';
import type { MiniPedigreePreview } from './learn-home';

export type DifficultyTier = 1 | 2 | 3 | 4;
export type CaseSolveStatus = 'unsolved' | 'draft' | 'solved' | 'mastered';

export interface CaseLibraryCardDTO {
  caseId: string;                  // e.g. "SYN-014"
  blindTitle: string;              // NEVER reveals MOI answer!
  difficultyTier: DifficultyTier;
  memberCount: number;
  generationCount: number;
  estimatedMinutes: number;
  evidenceMix: CertaintyCounts;
  hasConflict: boolean;
  hasConsanguinityLoop: boolean;
  hasGhostNode: boolean;
  isNew?: boolean;
  status: CaseSolveStatus;
  bestCalibrationGapPercent?: number;
  draftStepProgress?: { completed: number; total: number };
  preview: MiniPedigreePreview;
  // Returned ONLY if user explicitly disables Blind Mode!
  revealedArchetypeTags?: string[];
  linkedSkillNodeIds: string[];
  isSynthetic: true;
}

export interface CaseOfTheWeekDTO extends CaseLibraryCardDTO {
  weekLabel: string;               // e.g. "Week 52"
  closesAtIso: string;
  learnersReasonedCount: number;
  medianCalibrationGapPercent: number;
  leaderboardUnlocked: boolean;    // true ONLY after user's first submitted attempt
}

export interface ReasoningLeaderboardEntry {
  rank: number;
  anonymousHandle: string;         // e.g. "Calm-Albatross-42"
  isCurrentUser: boolean;
  falsifierExact: boolean;
  calibrationGapPercent: number;
  reasoningQualityScore: number;   // 0..100 (formula excludes time!)
  sharedInsightSnippet?: string;
}

export interface CaseFilterState {
  query: string;
  difficulty: DifficultyTier | 'all';
  size: 'all' | 'small' | 'medium' | 'large';
  status: CaseSolveStatus | 'all';
  traits: Array<'unknowns' | 'conflicts' | 'loops' | 'ghosts'>;
  skillNodeId: string | null;
  blindMode: boolean;              // default: true!
  sort: 'recommended' | 'difficulty_asc' | 'difficulty_desc' | 'newest';
}
```

### 4.1 Reasoning Quality Score Formula (Displayed Transparently)

```text
Score (0–100) =
    40 pts  Correct surviving hypotheses (lattice match)
  + 30 pts  Exact falsifier(s) cited (verified evidence chips)
  + 20 pts  Calibration alignment (20 * (1 - |stated - actual|))
  + 10 pts  Minimum-test choice (highest information gain)
  +  0 pts  Speed! (Time taken is intentionally NOT rewarded.)
```

---

## 5. Interaction Flows & Edge Cases

### 5.1 Blind Mode Toggle & Anti-Spoiler Persistence

- Default `blindMode = true` for all new accounts.
- Turning **Blind Mode OFF** asks no scary modal, simply updates URL query `?blind=0` and re-fetches archetype tags from `GET /api/learn/v1/cases?include_tags=true`.
- Even with tags visible, the **final inheritance solution** and **exact falsifier node** stay stripped server-side until the case is submitted.

### 5.2 Quick-Launch Mode Choice

Clicking **`[ Start -> ]`** opens Case Studio directly in **Predict-then-Reveal**
(default) or shows a subtle split-button caret for `Explore mode (free)` /
`Exam practice (no hints)`.

### 5.3 Deep-Linking From Learning Path & Misconceptions

- Learning Path links: `/learn/cases?skill=falsification-lattice`.
- Weakest Skill links: `/learn/cases?trait=unknowns&difficulty=2`.
- Filter state stays strictly mirrored in URL query params so browser Back restores exact scroll and filters!

### 5.4 Leaderboard Privacy Rules

- Disabled/hidden until the learner submits **their own** attempt (prevents peeking at peer reasoning hints).
- Displays **only** anonymous rotating handles (`Adjective-Bird-NN`) — never emails, real names, avatars, or student IDs.
- Opt-out switch immediately hides the user's handle while keeping them able to inspect peer insights.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | UI Behaviour |
| :--- | :--- |
| **Loading** | Renders COTW hero skeleton + 6 grid card skeletons matching exact `112px` preview box height (zero CLS). |
| **Empty (Over-filtered)** | Dashed calm card: *"No synthetic cases match these filters."* + `[ Reset all filters ]` + suggestion *"Try showing Tier 3 cases."* |
| **Error (Catalogue fetch fails)** | Error banner with `Request ID` + `[ Retry ]`; previously loaded cards remain clickable if cached. |
| **Offline** | Cached list stays browsable; unsolved cases without cached bundle show subtle `"Requires connection"` badge; solved replays open offline. |
| **Reduced Motion** | Cards skip hover `translateY`; sticky filter bar renders solid `#F2F7FE` without blur flicker. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `/` | Focus Case Library search input |
| `B` | Toggle Blind Mode (hide/show archetype skill tags) |
| `ArrowLeft/Right/Up/Down` | Move across case cards in grid |
| `Enter` | Open focused case in Case Studio |
| `Escape` | Clear search input or close Reasoning Quality drawer |

---

## 8. WCAG 2.2 AA Rules

- **Semantic grid list:** Case cards live in `<ul role="list">` / `<li>` with clear heading per card (`<h3>`).
- **SVG preview `aria-label`:** Each mini pedigree preview carries an auto-generated count description: `"Pedigree with 8 people across 3 generations: 2 verified present, 4 unknown, 2 verified absent."` (never naming the inheritance mode!).
- **Sticky filter bar contrast:** Solid translucent `#F2F7FE` maintains `>= 6.5:1` contrast for filter controls; ensures scrolled cards behind never bleed dark lines into labels.
- **Accessible opt-in toggle:** Leaderboard participation uses native `<input type="checkbox" role="switch">` with explicit state text.

---

## 9. Backend API & Case Library Service Mapping

| Feature | Endpoint | Service |
| :--- | :--- | :--- |
| List & filter synthetic cases | `GET /api/learn/v1/cases` | New Case Library Service (#4) |
| Fetch Case of the Week | `GET /api/learn/v1/cases/weekly` | Case Library Service (#4) |
| Opt-in weekly quality board | `GET /api/learn/v1/cases/weekly/board` | Learning State Service (#3); gated post-attempt |
| Update anonymous board opt-in | `PATCH /api/learn/v1/cases/weekly/opt-in` | Learning State Service (#3) |
| Case preview mini-SVG data | Embedded in card DTO | `is_synthetic_family === true`, solution stripped |

---

## 10. Sample API Payloads, Filter Schema & Archive Mechanics

### 10.1 Sample `GET /api/learn/v1/cases?blind=1&trait=unknowns&page=1`

```json
{
  "total": 48,
  "filteredTotal": 19,
  "page": 1,
  "pageSize": 12,
  "blindMode": true,
  "items": [
    {
      "caseId": "SYN-014",
      "blindTitle": "Three Generations, One Silent Branch",
      "difficultyTier": 2,
      "memberCount": 8,
      "generationCount": 3,
      "estimatedMinutes": 9,
      "evidenceMix": { "observed": 2, "inferred": 0, "unknown": 4, "conflicting": 0 },
      "hasConflict": false,
      "hasConsanguinityLoop": false,
      "hasGhostNode": false,
      "status": "draft",
      "draftStepProgress": { "completed": 3, "total": 5 },
      "isSynthetic": true
    }
  ]
}
```

### 10.2 Case Lifecycle Inside the Archive

```text
  [ NEW WEEKLY RELEASE ]  -->  Featured in Case of the Week hero (7 days)
                                       |
                                       v (Sunday 23:59 local)
  [ PERMANENT ARCHIVE ]   -->  Joins searchable 48+ Case Library grid
                               (with badge "Former Case of the Week · W52",
                                anonymous Reasoning Quality Board stays read-only!)
```

### 10.3 Card Hover & Split-Button Launch Anatomy

```text
+------------------------------------------+
|  [ Resume -> | v ]                       |
+------------------------------------------+
  Main click -> resumes last mode (Predict-then-Reveal default).
  Caret menu (role="menu"):
    • Resume in Predict-then-Reveal (graded)
    • Open in Explore mode (free clues, ungraded)
    • Start fresh in Exam mode (no hints)
    • Preview in What-if Lab
    • Copy shareable synthetic case link
```

### 10.4 Error Code Matrix

| Code | HTTP | User-Facing Copy | Action |
| :--- | :---: | :--- | :--- |
| `E_ATTEMPT_REQUIRED` | 403 | "Submit your own Predict attempt first to unlock peer reasoning notes." | Show `[ Start Case of the Week -> ]` CTA |
| `E_CASE_NOT_SYNTHETIC` | 403 | "Learn only serves synthetic educational families." | Log anomaly, hide card |
| `E_FILTER_INVALID` | 400 | "One filter looked outdated — showing all synthetic cases." | Reset URL query cleanly |
| `E_BOARD_DISABLED` | 404 | "Reasoning board is optional and turned off for this course cohort." | Hide board tab gently |

### 10.5 Filter Bar Responsive Behaviour

- **Desktop (`>= 1200px`):** Search (`320px`) + 3 dropdowns + Blind Mode switch + quick chips row on single sticky bar.
- **Tablet (`768–1199px`):** Search + `[Filters (2)]` drawer button + Blind Mode switch + horizontally scrollable quick chips.
- **Mobile (`< 768px`):** Search + `[Filter]` sheet trigger; quick chips stay scrollable with `scroll-snap-type: x proximity` and zero scrollbar clutter.

### 10.6 Peer Reasoning Insight Moderation & Safety

Even though handles are anonymous, peer-written `"Top insight shared"` notes
displayed inside the post-attempt drawer undergo:
- Automated real-data regex screening (same `detectPotentialRealData` guard as Doc 02)
- Character cap (`<= 240 chars`)
- One-click `[ Report note ]` link routing to instructor/admin review queue
- Strip of raw HTML/links so zero XSS or spam URLs ever render.

### 10.7 Pagination & Count Honesty

```text
  Showing 12 of 19 matching synthetic cases  (48 total in dojo)
  [ Load next 7 cases ]     or     [ Reset filters to view all 48 ]
```

### 10.8 Quick-Chip Filter Semantics & Over-Filtered Empty State

| Quick Chip | Filter Predicate Applied | Visual Cue |
| :--- | :--- | :--- |
| **`All 48`** | Clears `traits[]` filter while keeping search & difficulty | Solid sky-cyan active pill (`#E8F6FD`/`#0B6B9E`) |
| **`Has Unknowns`** | `evidenceMix.unknown > 0` | Mini hatched `◌///` icon before label |
| **`Conflicts`** | `hasConflict === true` | Mini amber `◐` icon before label |
| **`Loops`** | `hasConsanguinityLoop === true` | Mini loop glyph (`∞`) |
| **`New`** | Released within last 14 days | Quiet sky-cyan dot |

```text
OVER-FILTERED EMPTY STATE:
+----------------------------------------------------------------------+
|  [search-x]  No synthetic cases match these filters                  |
|  Active: Tier 4  ·  Has Conflicts  ·  Loops  ·  "pediatric"          |
|                                                                      |
|  [ Reset all filters ]     [ Broaden to Tier 3–4 (4 matches) ]       |
+----------------------------------------------------------------------+
```

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **No Spoiler Titles:** Never name a case `"AD Penetrance Case"` or `"X-Linked Uncle"` when Blind Mode is ON.
2. **No Speed Leaderboards:** Rewarding `"fastest solve (12s)"` trains wild guessing rather than clinical pedigree reasoning.
3. **No Real Names or Class Emails on Board:** Anonymous rotating handles only.
4. **No Showing Peer Notes Before Own Attempt:** Prevents copying without committing first.
5. **No Endless Infinite Scroll Without Count:** Always show `"Showing 12 of 48 cases"` with accessible button `"Load 12 more"`.
6. **No Resetting Filters on Back Navigation:** Mirror every filter & page cursor to URL search params.
7. **No Giant Heavy Canvas Preview Rendering:** Use lightweight static SVG mini-previews (`< 2 KB` each) in the catalogue grid.
8. **No Fake "Limited Time Unlock" FOMO:** When Week 52 ends, `SYN-W52` simply joins the permanent Case Library archive!
9. **No Hiding `SYNTHETIC DATA` Tag on Case Cards:** Keep synthetic origin clear on every card & preview.
10. **No Cluttered 9-Dropdown Filter Row:** Keep primary bar to Search + 3 selects + quick trait chips; put advanced skill filter cleanly under `More`.

---

## 12. QA & Verification Checklist

- [ ] Blind Mode default ON strips all `revealedArchetypeTags` from API response AND UI.
- [ ] Reasoning Quality Board returns `403 E_ATTEMPT_REQUIRED` until student submits weekly case.
- [ ] Mini pedigree SVGs keep `unknown` nodes hatched at `112px` card preview height.
- [ ] URL query preserves filters, Blind Mode, and sort order across page reload & browser Back.
- [ ] Over-filtered empty state offers single-click `[ Reset all filters ]`.
- [ ] Keyboard `/` focuses search, `B` toggles Blind Mode, `Escape` clears/closes cleanly.
- [ ] Peer insight snippet rejects raw HTML/links and real-identifier patterns cleanly.
- [ ] Split-button caret menu exposes Explore/Predict/Exam choices with full keyboard arrow navigation.
