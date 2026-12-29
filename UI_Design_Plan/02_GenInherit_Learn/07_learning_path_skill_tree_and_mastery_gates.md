# GenInherit Learn — 07. Learning Path, Skill Tree & Mastery Gates

```text
================================================================================
 DOCUMENT   : 07_learning_path_skill_tree_and_mastery_gates.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/path and /learn/path/:nodeId
 DATA SCOPE : SYNTHETIC DATA ONLY
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Nodes unlock by mastery and calibration — NEVER by time,
               grinding, or passive video watching."
================================================================================
```

## 1. Curriculum Architecture & Interactive Skill Tree

The Learning Path turns inheritance reasoning into a **clear, calm, interactive
skill graph** flowing top-to-bottom from core literacy to nuanced clinical
evidence evaluation. Every node combines **1 concise Lesson + 3 Synthetic
Practice Cases + 1 Mastery & Calibration Gate**.

### 1.1 Skill Tree Topology (8 Tiers, 16 Core Nodes)

```text
+------------------------------------------------------------------------------+
|  LEARNING PATH: Complete Pedigree Reasoning       [Filter: All | Ready | Done]|
|  Overall Mastery: [━━━━━━━━━━━━━━░░░░░░] 68%  ·  11 / 16 nodes mastered       |
|  View: (o) Skill Tree   ( ) List Table (accessible alt)     [Jump to Next ->]|
+------------------------------------------------------------------------------+
|                                                                              |
|  TIER 1: FOUNDATIONS                                                         |
|      [✓ Genotype & Ploidy] -----> [✓ Zygosity & Notation]                    |
|                \                            /                                |
|                 v                          v                                 |
|  TIER 2: MENDELIAN CORE                                                      |
|      [✓ AD vs AR Basics] -----> [✓ X-Linked vs Autosomal]                    |
|                                        |                                     |
|  TIER 3: EPISTEMIC DISCIPLINE (SIGNATURE!)                                   |
|                        [✓ Unknown (◌) ≠ Absent (○)]                          |
|                         /                         \                          |
|                        v                           v                         |
|  TIER 4: DEDUCTION & FALSIFICATION                                           |
|      [◕ Falsification Lattice]           [◔ Obligate Carriers]               |
|         (Active · 2/3 cases)               (Ready · 1/3 cases)               |
|                 \                                 /                          |
|                  v                               v                           |
|  TIER 5: QUANTITATIVE PEDIGREE REASONING                                     |
|      [🔒 Kinship & Loops]                 [🔒 Age & Penetrance]              |
|         (Needs Lattice ✓)                   (Needs Carriers ✓)               |
|                 \                                 /                          |
|                  v                               v                           |
|  TIER 6: SPECIAL MECHANISMS                                                  |
|      [🔒 De Novo & Mosaicism]  [🔒 Imprinting]  [🔒 Mitochondrial]           |
|                                       |                                      |
|  TIER 7: EVIDENCE & CONFLICTS         v                                      |
|                   [🔒 Assay Scope & Variant Classification]                  |
|                                                                              |
+------------------------------------------------------------------------------+
```

### 1.2 Mastery Node Detail Drawer (Spring Slide-Over, 380px)

Clicking any node opens a smooth spring drawer showing exact status, mastery
bar, **why it is locked** (for locked nodes), and direct launch buttons:

```text
+----------------------------------------------------+
| TIER 4 · DEDUCTION                      [Active ◕] |
| Falsification Lattice                              |
|                                                    |
| Goal: Eliminate impossible inheritance modes       |
| using a single verified observation before         |
| computing probabilities.                           |
|                                                    |
| MASTERY GATE REQUIREMENTS                          |
|  [✓] 1. Concept Lesson: "Rules R1–R9"      Read    |
|  [✓] 2. Case SYN-011 (Tier 2)              Solved  |
|  [✓] 3. Case SYN-014 (Tier 2)              Solved  |
|  [ ] 4. Case SYN-018 (Tier 2)              Pending |
|  [ ] 5. Calibration Gate: >=75% acc AND            |
|         ECE <= 0.15 on 3-case check        Locked  |
|                                                    |
| Current accuracy: 81%   Calibration gap: ±11%      |
| [ Resume Case SYN-018 -> ]                         |
| [ Open Concept Mini-Lesson ]   [ Add to Notebook ] |
+----------------------------------------------------+
```

### 1.3 Locked Node Transparency Panel (Learn Exception: Explaining Locks!)

Unlike Care/Research (which hide inaccessible controls), Learn intentionally
shows locked skill nodes so learners understand the reasoning roadmap — never
with frustrating dead ends:

```text
+----------------------------------------------------+
| [🔒] Kinship & Consanguinity Loops       [Locked]  |
|                                                    |
| Why locked?                                        |
| Consanguinity loops depend on knowing which paths  |
| remain possible after falsification.               |
|                                                    |
| To unlock, complete:                               |
|  • Falsification Lattice  [◕ 67% — 1 case left]    |
|  • Unknown ≠ Absent       [✓ Mastered]             |
|                                                    |
| [ Go to Falsification Lattice -> ]                 |
| [ Preview Concept Glossary (read-only) ]           |
+----------------------------------------------------+
```

---

## 2. Visual Node Design & State Tokens

```text
  NOT STARTED          PRACTISING (1-2/3)     CALIBRATING (Gate)     MASTERED               LOCKED
  +---------------+    +---------------+      +---------------+      +---------------+      + . . . . . . . +
  | ○  [T4]       |    | ◔  [T4]       |      | ◕  [T4]       |      | ✓  [T4]       |      : 🔒 [T5]      :
  | Obligate      |    | Lattice       |      | Lattice       |      | Unknown ≠     |      : Kinship &     :
  | Carriers      |    | [███░░] 2/3   |      | Ready check!  |      | Absent  ±4%   |      : Loops         :
  +---------------+    +---------------+      +---------------+      +---------------+      + . . . . . . . +
  bg: #FFFFFF          bg: #E8F6FD            bg: #E8F6FD            bg: #F0FDFA            bg: #F8FAFC
  border: 1px #DCE5F1  border: 1.5px #0B6B9E  border: 2px #0EA5E9    border: 1.5px #0D9488  border: 1.5px dashed
  text: #0F1B2D        text: #0A2A5E          ring: 0 0 0 3px soft   check: #0F766E         #94A3B8, op: 0.78
```

**Edge Connector Lines (SVG Bezier Curves):**
- **Unlocked & completed edge:** `2px solid #0D9488` (teal).
- **Active / ready edge:** `2px solid #0EA5E9` with optional subtle flow dash on focus.
- **Locked prerequisite edge:** `1.5px dashed #B9CBE3`.

---

## 3. Exact CSS / Tailwind Specs

```css
/* styles/skill-tree.css */
.skill-tree-viewport {
  position: relative;
  width: 100%;
  min-height: 680px;
  overflow: auto;
  background-color: #F2F7FE;
  background-image: radial-gradient(#C9DEFB 1px, transparent 1px);
  background-size: 24px 24px;
  border: 1px solid var(--line);
  border-radius: var(--radius-xl);
  padding: 28px;
}

.skill-node {
  width: 224px;
  min-height: 88px;
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--surface);
  border: 1.5px solid var(--line);
  text-align: start;
  cursor: pointer;
  transition: transform 160ms var(--ease-emphasized),
              border-color 160ms ease,
              box-shadow 160ms ease;
}

.skill-node:hover:not([data-state="locked"]) {
  transform: translateY(-2px);
  border-color: var(--portal-accent-bright);
  box-shadow: var(--shadow-sm);
}

.skill-node[data-state="practising"],
.skill-node[data-state="calibrating"] {
  background: #E8F6FD;
  border-color: #0B6B9E;
}

.skill-node[data-state="calibrating"] {
  box-shadow: 0 0 0 3px rgba(14, 165, 233, 0.20);
}

.skill-node[data-state="mastered"] {
  background: #F0FDFA;
  border-color: #0D9488;
}

.skill-node[data-state="locked"] {
  background: #F8FAFC;
  border: 1.5px dashed #94A3B8;
  opacity: 0.85;
}

.skill-node[data-selected="true"] {
  outline: 2px solid #0EA5E9;
  outline-offset: 2px;
}

/* Unlock shimmer ripple when a gate flips locked -> ready */
@keyframes nodeUnlockGlow {
  0%   { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0.45); transform: scale(0.98); }
  60%  { box-shadow: 0 0 0 12px rgba(14, 165, 233, 0); transform: scale(1.02); }
  100% { box-shadow: 0 0 0 0 rgba(14, 165, 233, 0); transform: scale(1); }
}
.skill-node--just-unlocked {
  animation: nodeUnlockGlow 650ms var(--ease-emphasized) 1;
}

@media (prefers-reduced-motion: reduce) {
  .skill-node:hover { transform: none; }
  .skill-node--just-unlocked { animation: none; border-color: #0EA5E9; }
}
```

**Tailwind Utility Classes for Accessible List Fallback:**
- Tier section card: `rounded-bento bg-white border border-line divide-y divide-line overflow-hidden`
- Gate chip: `inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-semibold tabular-nums`

---

## 4. TypeScript Props & Data Contracts

```ts
// types/learning-path.ts
export type SkillNodeState =
  | 'locked'
  | 'ready'
  | 'practising'
  | 'calibrating'
  | 'mastered';

export interface MasteryGateCriterion {
  id: string;
  kind: 'lesson' | 'case' | 'accuracy_threshold' | 'calibration_threshold' | 'mastery_check';
  label: string;
  met: boolean;
  currentValueText?: string;    // e.g. "81% (need >= 75%)"
  targetRoute?: string;
}

export interface SkillNodeDTO {
  id: string;
  tier: 1 | 2 | 3 | 4 | 5 | 6 | 7;
  tierLabel: string;
  title: string;
  shortGoal: string;
  state: SkillNodeState;
  prerequisiteIds: string[];
  lessonSlug: string;
  practiceCaseIds: string[];
  completedCaseCount: number;
  accuracyPercent: number | null;
  calibrationGapPercent: number | null; // |stated - actual|
  gateCriteria: MasteryGateCriterion[];
  position: { x: number; y: number };   // deterministic server/layout coords
  justUnlocked?: boolean;
  estimatedMinutes: number;
  errorCodesCovered: string[];          // e.g. ["E-UNK-01", "E-FALS-03"]
}

export interface SkillTreeEdgeDTO {
  fromId: string;
  toId: string;
  status: 'locked' | 'active' | 'completed';
}

export interface LearningPathPayload {
  pathId: string;
  title: string;
  overallMasteryPercent: number;
  masteredCount: number;
  totalNodes: number;
  recommendedNextNodeId: string;
  nodes: SkillNodeDTO[];
  edges: SkillTreeEdgeDTO[];
}

export interface SkillNodeDrawerProps {
  node: SkillNodeDTO | null;
  prerequisiteTitles: Record<string, string>;
  onClose: () => void;
  onStartLesson: (slug: string) => void;
  onLaunchCase: (caseId: string) => void;
  onStartMasteryCheck: (nodeId: string) => void;
  onJumpToPrerequisite: (nodeId: string) => void;
}
```

### 4.1 Mastery Gate Unlock Rule (Shown Transparently in UI)

A node transitions from `practising` -> `calibrating` -> `mastered` only when
**ALL** of these deterministic conditions hold:
1. Concept lesson opened & micro-check passed (`lesson.met === true`).
2. All 3 assigned synthetic cases completed (`completedCaseCount >= 3`).
3. Mastery Check (3 unseen synthetic items, no hints, Exam-lite) achieves:
   - **Accuracy `>= 75%`**, AND
   - **Calibration gap (`|mean_stated - actual|`) `<= 15%`** (prevents lucky guessing at 95% confidence or timidity at 50%).

---

## 5. Interaction Flows & Edge Cases

### 5.1 Passing a Mastery Gate & Watching Downstream Nodes Unlock

1. Student finishes the 3-case Mastery Check for `Falsification Lattice`.
2. Returns to `/learn/path?unlocked=kinship-loops`.
3. Canvas gently scrolls/pans to center the newly unlocked node (`420ms` smooth).
4. Edge from `Falsification Lattice -> Kinship & Loops` shifts from dashed `#B9CBE3` to solid `#0EA5E9`.
5. `Kinship & Loops` receives `.skill-node--just-unlocked` glow ring (one subtle sweep, never confetti!).
6. Polite screen-reader announcement: `"Unlocked Kinship and Consanguinity Loops."`

### 5.2 Filtering & Highlighting Prerequisites

- Selecting a locked node highlights its **entire prerequisite chain** in sky-cyan while gently dimming unrelated nodes (`opacity: 0.45`) so the learner sees the exact path forward.
- Clicking **Jump to Next** focuses `recommendedNextNodeId` and opens its drawer.

### 5.3 List Table View Toggle (First-Class Accessible Alternative)

Learners on mobile, screen readers, or preferring compact scanning can toggle
`Skill Tree <-> List Table` (persisted in preferences):
- Grouped cleanly by Tier 1–7.
- Columns: `Skill | State | Cases | Accuracy | Calibration | Action`.
- Zero loss of information compared to the visual graph.

### 5.4 Diagnostic Placement Fast-Track

Students who already know Mendelian basics can click **"Take Placement Check"**
at the top of Tier 1–2 (optional, 6 questions, zero hints) to mark foundational
nodes `mastered` via demonstrated accuracy + calibration instead of repeating
elementary cases.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | UI Behaviour |
| :--- | :--- |
| **Loading** | Renders faint dot-grid canvas + 6 skeleton rounded node cards + dashed connector placeholders. |
| **Empty (Filter matches 0)** | e.g., Filter `Ready` when all ready nodes are done: *"All ready skills mastered! Complete the active Mastery Check to unlock Tier 5."* |
| **Error (Path API fails)** | Inline error card with retry + `Request ID`; falls back to cached read-only path snapshot if available. |
| **Offline** | Skill tree renders from cache; Concept glossary links stay readable offline; Mastery Check launch shows *"Reconnect to start graded check."* |
| **Reduced Motion** | Instant pan/scroll to unlocked node, no hover lift, no `nodeUnlockGlow` animation — replaced by static `#0EA5E9` crisp border. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Tab` | Traverse nodes in strict topological reading order (Tier 1 -> Tier 7) |
| `ArrowUp/Down/Left/Right` | Spatial jump between connected prerequisite/dependent nodes |
| `Enter` / `Space` | Open selected node's Mastery Drawer |
| `N` | Jump to `Recommended Next` node |
| `V` | Toggle `Skill Tree <-> List Table` view |
| `Escape` | Close drawer and restore focus to the invoking node |

---

## 8. WCAG 2.2 AA Rules

- **Alternative non-canvas representation (SC 1.1.1 / 2.1.1):** The `List Table` toggle presents the exact DAG prerequisites as links (`"Requires: Falsification Lattice"`).
- **Clear non-colour status cues:** Every node shows a distinct glyph (`○`, `◔`, `◕`, `✓`, `🔒`) + text label (`Locked`, `Ready`, `Practising`, `Mastered`) — never colour alone.
- **Logical zoom/reflow (SC 1.4.10):** At `320px` width or `200%` browser zoom, `/learn/path` automatically defaults to the vertical single-column Tier List with zero clipped nodes.
- **SVG connector semantics:** Connector `<svg>` lines are `aria-hidden="true"`, while prerequisite text is exposed natively inside node `aria-describedby`.
- **Contrast:** Locked node label uses `#4A5A70` (`>= 5.8:1` on `#F8FAFC`) even while styled visually lighter with dashed border.

---

## 9. Backend API & Learning Service Mapping

| Action | Backend Endpoint | Service |
| :--- | :--- | :--- |
| Load full skill tree + states | `GET /api/learn/v1/paths/{pathId}` | New Learning State Service (#3) |
| Read single node gate criteria | `GET /api/learn/v1/paths/nodes/{nodeId}` | Learning State Service (#3) |
| Start Mastery Check (Exam-lite) | `POST /api/learn/v1/paths/nodes/{nodeId}/check/start` | Learning State Service (#3) + Case Library (#4) |
| Submit Mastery Check | `POST /api/learn/v1/paths/nodes/{nodeId}/check/submit` | Evaluates accuracy + ECE, unlocks dependents atomically |
| Optional Placement Check | `POST /api/learn/v1/paths/placement/submit` | Fast-tracks Tier 1–2 only if calibration holds |
| Read node Concept Lesson | `GET /api/learn/v1/concepts/{slug}` | Glossary & Concept API (#11) |

---

## 10. Accessible List Table View Wireframe & Sample API Payload

### 10.1 Alternative List Table View (`V` Toggle / Auto on Mobile)

```text
+------------------------------------------------------------------------------+
|  TIER 4: DEDUCTION & FALSIFICATION                                           |
+---------------------------+--------------+--------+----------+-------+-------+
| Skill Node                | State        | Cases  | Accuracy | Calib | Action|
+---------------------------+--------------+--------+----------+-------+-------+
| Falsification Lattice     | ◕ Calibrate  | 2 / 3  |   81%    | ± 11% | Resume|
| Obligate Carriers         | ◔ Practising | 1 / 3  |   76%    | ±  9% | Open  |
+---------------------------+--------------+--------+----------+-------+-------+
|  TIER 5: QUANTITATIVE PEDIGREE REASONING                                     |
+---------------------------+--------------+--------+----------+-------+-------+
| Kinship & Loops           | 🔒 Locked    | 0 / 3  |    —     |   —   | Why?  |
| Age & Penetrance          | 🔒 Locked    | 0 / 3  |    —     |   —   | Why?  |
+---------------------------+--------------+--------+----------+-------+-------+
```

### 10.2 Sample Gate Check Response (`POST /api/learn/v1/paths/nodes/lattice/check/submit`)

```json
{
  "nodeId": "falsification-lattice",
  "previousState": "calibrating",
  "newState": "mastered",
  "accuracyPercent": 88,
  "calibrationGapPercent": 7,
  "passedAccuracyGate": true,
  "passedCalibrationGate": true,
  "unlockedNodeIds": ["kinship-loops"],
  "feedbackHeadline": "Mastered! You cited exact falsifiers and stayed well-calibrated (±7%).",
  "nextRecommendedNodeId": "obligate-carriers"
}
```

### 10.3 Complete Tier-to-Error-Catalogue Mapping

| Tier | Core Skill Nodes | Primary Biology Rules & Error Codes Trained |
| :-: | :--- | :--- |
| **1** | Genotype & Ploidy, Zygosity & Notation | HGVS basics, ploidy mismatch (`R1`), allele notation |
| **2** | AD vs AR, X-Linked vs Autosomal | Vertical vs horizontal, male-to-male (`R-XLD-1`) |
| **3** | Unknown (`◌`) ≠ Absent (`○`) | `E-UNK-01` (untested treated negative), `E-GHOST-01` |
| **4** | Falsification Lattice, Obligate Carriers | `R1–R9`, `F050`, escape cost, obligate-carrier deduction |
| **5** | Kinship & Loops, Age & Penetrance | Consanguinity coefficient `F`, Kaplan-Meier age conditioning |
| **6** | De Novo & Mosaicism, Imprinting, Mito | Germline recurrence, parent-of-origin, maternal-line only |
| **7** | Assay Scope & Variant Classification | Panel deletion blind spots, Tier 1–3 evidence, conflict triage |

### 10.4 Mobile & Zoom Reflow Rules

- `>= 1024px`: Interactive SVG + positioned DAG cards with pan/scroll dot-grid.
- `< 1024px` OR browser zoom `>= 175%`: Automatically promotes **List Table View** (stacked cards under `640px`) with explicit inline prerequisite pills (`Needs: Falsification Lattice ->`).

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **No Unlocking by Time Spent:** Never unlock a node because a student stared at a page for `5 minutes`.
2. **No Hiding Locked Nodes Completely:** Learners need the full mental map of what comes next (with clear prerequisite links).
3. **No Paywall Locks:** Every lock in GenInherit Learn is purely epistemic mastery.
4. **No Punishment Reset on Failed Check:** Failing a Mastery Check keeps the node in `calibrating`, diagnoses the exact error code, recommends 1 focused drill, and allows immediate retry on fresh synthetic variants!
5. **No Unnavigable Freeform Physics Graph:** Keep node coordinates deterministic and clean (layered DAG) so spatial memory works — never wobbling D3 force-layout spaghetti.
6. **No Ignoring Calibration in Gate:** A learner answering right while randomly clicking `50%` unsure should get coaching to verify *why* before mastering.
7. **No Dead-End Mobile Pinch-Zoom Only:** Auto-switch to clean stacked Tier List on narrow screens.
8. **No Overwhelming 60-Node Wall:** Cap core path at 14–16 crystal-clear skills grouped into 7 visual tiers.
9. **No Flashing Rainbow Unlock Fireworks:** One restrained `650ms` `#0EA5E9` pulse respects the calm dojo aesthetic.
10. **No Client-Side Gate Bypass:** `POST /api/learn/v1/cases/{id}/start` allows Explore mode practice while Mastery Check grading enforces server-side state integrity.

---

## 12. QA & Verification Checklist

- [ ] Completing prerequisite gate flips downstream node to `ready` with single subtle sky-cyan ring sweep.
- [ ] Clicking a locked node highlights prerequisite ancestors and dims unrelated nodes cleanly.
- [ ] `List Table` toggle mirrors exact node status, accuracy, calibration, and prerequisites.
- [ ] At `390px` mobile and `200%` zoom, view switches gracefully to stacked vertical Tier List.
- [ ] Arrow keys navigate between connected nodes; `Enter` opens drawer; `Escape` restores node focus.
- [ ] Accuracy `85%` with terrible calibration gap (`30%`) keeps gate in `calibrating` with helpful explanation.
- [ ] Placement check fast-tracks Tier 1–2 cleanly without unlocking Tier 4–7 prematurely.
