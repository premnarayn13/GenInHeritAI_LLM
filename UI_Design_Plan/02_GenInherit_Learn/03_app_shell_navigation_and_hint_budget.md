# GenInherit Learn — 03. App Shell, Navigation & Hint Budget

```text
================================================================================
 DOCUMENT   : 03_app_shell_navigation_and_hint_budget.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/* (persistent chrome, top bar, sidebar, drawers, dock)
 DATA SCOPE : SYNTHETIC DATA ONLY (permanent pill in top bar)
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Reward reasoning habits, not speed. Keep help visible,
               structured, and honest about cost."
================================================================================
```

## 1. Shell Anatomy (Desktop, Tablet & Mobile)

The Learn shell is built once and wraps all 12 routes (`/home`, `/path`,
`/cases`, `/cases/:id`, `/gym`, `/whatif`, `/builder`, `/quiz`, `/code`,
`/concepts`, `/progress`, `/notebook`). Its defining visual features are the
**sky-cyan active indicators**, the permanent **`SYNTHETIC DATA` pill**, the
subtle **Mastery Ring**, the interactive **Hint Budget Pill**, and the
collapsible **Socratic Tutor Dock**.

### 1.1 Desktop Full Frame (`>= 1280px`)

```text
+--------------------------------------------------------------------------------------------+
| TOP BAR (56px, bg-white, 1px bottom line #DCE5F1, 2px top accent #0A2A5E -> #0EA5E9)       |
| [G] LEARN  | Path: Mendelian II v | [Search / Cmd  Ctrl+K] | [SYNTHETIC DATA] |            |
|            |                      |                        | [Hint: ●●○ 2/3] [Ring 68%] [?][A]|
+------------+----------------------------------------------------------+--------------------+
| SIDEBAR    | MAIN CANVAS (bg #F2F7FE, 16px body, airy 20px gutter)    | CONTEXT DRAWER     |
| (240px,    |                                                          | (340px collapsible,|
| collapsible|  [Breadcrumb: Learn / Case Library / SYN-014]            |  spring slide-in)  |
| to 68px)   |                                                          |                    |
|            |  +----------------------------------------------------+  | Tabs:              |
| LEARN      |  |                                                    |  | [Hints] [Glossary] |
| > Home     |  |              Active Route Content                  |  | [Evidence]         |
|   Path     |  |                                                    |  |                    |
|            |  |                                                    |  | Hint Ladder:       |
| PRACTISE   |  +----------------------------------------------------+  | 1. Nudge  (1 tok)  |
|   Cases    |                                                          | 2. Strategy (1)    |
|   Gym      |                                                          | 3. Partial (1)     |
|   What-if  +----------------------------------------------------------+                    |
|   Builder  | SOCRATIC TUTOR DOCK (collapsed 48px bar; expands panel)  | [Ask instructor ?] |
|   Quiz     | [o] Socratic Tutor  "Ask for a nudge or check step..."   |                    |
|            |      [Ctrl+/]   [Quick | Explain-steps]   [^ Expand]     |                    |
| BUILD      +----------------------------------------------------------+--------------------+
|   Code lab |
|            |
| REFERENCE  |
|   Concepts |
|            |
| ME         |
|   Progress |
|   Notebook |
|            |
| [<< Col]   |
+------------+
```

### 1.2 Tablet (`768px - 1279px`) & Mobile (`< 768px`)

```text
TABLET:
  Sidebar auto-collapses to 68px icon rail (tooltips on hover/focus).
  Context Drawer overlays Main Canvas as a right spring sheet.

MOBILE (< 768px):
+------------------------------------+
| [Menu] LEARN  [SYNTH] [●●○ 2] [A]  |  <- 52px compact top bar
+------------------------------------+
| Main Canvas (full width, 12px pad) |
| ...                                |
+------------------------------------+
| [Home] [Path] [Cases] [Gym] [More] |  <- 60px bottom tab bar (safe-area-inset)
+------------------------------------+
  Socratic Tutor opens as a bottom sheet above tab bar.
```

---

## 2. Navigation Taxonomy & Route Map

| Group | Label | Route | Icon | Active Badge Rule |
| :--- | :--- | :--- | :--- | :--- |
| **Learn** | Home | `/learn/home` | `Compass` | Dot if Daily Challenge unsolved |
| **Learn** | Learning path | `/learn/path` | `GitBranch` | Next ready node count |
| **Practise** | Case library | `/learn/cases` | `FolderKanban` | `NEW` dot on Case of the Week |
| **Practise** | Reasoning gym | `/learn/gym` | `Dumbbell` | Due drills count (subtle) |
| **Practise** | What-if lab | `/learn/whatif` | `SlidersHorizontal` | — |
| **Practise** | Pedigree builder | `/learn/builder` | `Network` | Unsaved draft dot |
| **Practise** | Quiz and review | `/learn/quiz` | `ListChecks` | Spaced-repetition due count |
| **Build** | Code lab | `/learn/code` | `Terminal` | — |
| **Reference** | Concepts | `/learn/concepts` | `BookOpen` | — |
| **Me** | My progress | `/learn/progress` | `Gauge` | — |
| **Me** | Notebook | `/learn/notebook` | `NotebookPen` | — |

**Active state styling:** Sky-cyan pill highlight (`bg-[#E8F6FD] text-[#0B6B9E] font-semibold`) with a crisp `3px` left indicator bar (`#0EA5E9`). Never disable or hide items behind scary paywalls — locked mastery nodes live *inside* `/learn/path` with clear explanations of what unlocks them.

---

## 3. Hint Budget Indicator & Mastery Ring (Top Bar Details)

### 3.1 Hint Budget Popover (Glassmorphic)

Learn treats hints like **sparring tokens** — generous enough to prevent
frustration, finite enough to encourage attempting a hypothesis first.

```text
TOP BAR PILL:  [ (💡) ● ● ○  2/3 ]   (Exam mode: [ 🔒 0 hints · Exam ])

CLICK POPOVER (glass-overlay, 296px wide):
+----------------------------------------------+
| Hint Budget                         2 of 3   |
| Replenishes: daily at 00:00 local  (06h 14m) |
|                                              |
| Hint Ladder Costs:                           |
|  1. Nudge          (1 token)  Direction only |
|  2. Strategy       (1 token)  Rule to check  |
|  3. Partial reveal (1 token)  Next step      |
|                                              |
| Earn bonus tokens:                           |
|  +1 Solve a Case without using Hint 3        |
|  +1 Complete 1 Reasoning Gym drill accurately|
|                                              |
| Exam mode pauses hints (not tokens spent).   |
| [ Open Hint History ]                        |
+----------------------------------------------+
```

**Important pedagogy rule:** Running out of hint tokens **never locks a student
out of learning**. At `0/3`, Hint 1–3 show *"Budget paused — try submitting a
hypothesis first, or complete a 2-minute Gym drill to earn +1 token."* In
**Explore mode**, conceptual explanations remain free.

### 3.2 Subtle Non-Toxic Mastery Ring & Streak

- `28x28px` SVG ring in the top bar: track `#D8ECF7`, progress arc `#0EA5E9` (`stroke-linecap: round`).
- Tooltip on hover/focus: `"Current Path Mastery: 68% · 4-day reasoning streak (correct-habit days, not logins)."`
- Zero pulsing red flames, zero "you will lose your streak!" guilt copy. Missing a day gently pauses the ring without resetting progress.

---

## 4. `Ctrl+K` Command Palette (Glassmorphic Quick Launcher)

```text
+-----------------------------------------------------------------------+
|  [search]  Jump to case, concept, action, or /tutor command...   ESC  |
+-----------------------------------------------------------------------+
|  RECENT                                                               |
|   > Case SYN-014 · Maternal Uncle Pattern          [Explore]   Enter  |
|   > Concept: Unknown vs Verified Absent            [Read]             |
|                                                                       |
|  ACTIONS                                                              |
|   + Start today's Daily Reasoning Challenge        [G then D]         |
|   + Open Socratic Tutor dock                       [Ctrl+/]           |
|   + Toggle Unknown/Absent legend overlay           [Alt+L]            |
|   + Switch to High-Contrast Projector mode         [Ctrl+Shift+H]     |
|                                                                       |
|  TUTOR COMMANDS (prefills dock)                                       |
|   /hint       Request next hint ladder step        [-1 token]         |
|   /hunt       Find a falsifying fact in pedigree                      |
|   /tune       Open current case in What-if lab                        |
|   /plan       Show engine analysis plan                               |
|   /run        Insert starter Python cell in Code lab                  |
+-----------------------------------------------------------------------+
|  ↑↓ navigate   Enter select   Tab autocomplete   Scoped to synthetic  |
+-----------------------------------------------------------------------+
```

---

## 5. Exact CSS / Tailwind Specs

```css
/* Top Bar */
.learn-topbar {
  height: 56px;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
  border-top: 2px solid transparent;
  background-image: linear-gradient(#fff, #fff),
    linear-gradient(90deg, #0A2A5E 0%, #0B6B9E 55%, #0EA5E9 100%);
  background-origin: border-box;
  background-clip: padding-box, border-box;
}

/* Sidebar Collapse Spring */
.learn-sidebar {
  width: 240px;
  transition: width 240ms var(--ease-emphasized);
  background: var(--surface);
  border-inline-end: 1px solid var(--line);
}
.learn-sidebar[data-collapsed="true"] {
  width: 68px;
}

/* Context Drawer Spring Slide-In */
.learn-context-drawer {
  width: 340px;
  background: var(--surface);
  border-inline-start: 1px solid var(--line);
  box-shadow: var(--shadow-drawer);
  transform: translateX(0);
  transition: transform 280ms var(--ease-spring), opacity 180ms ease;
}
.learn-context-drawer[data-open="false"] {
  transform: translateX(100%);
  opacity: 0;
  pointer-events: none;
}

/* Hint Token Dot */
.hint-dot-filled {
  width: 8px;
  height: 8px;
  border-radius: 9999px;
  background: #0EA5E9;
  box-shadow: 0 0 0 2px #E8F6FD;
}
.hint-dot-empty {
  width: 8px;
  height: 8px;
  border-radius: 9999px;
  border: 1.5px solid #94A3B8;
  background: transparent;
}
```

**Tailwind Utility Classes for Key Shell Elements:**
- **Active nav item:** `bg-[#E8F6FD] text-[#0B6B9E] font-semibold relative before:content-[''] before:absolute before:inset-y-1.5 before:start-0 before:w-[3px] before:rounded-e before:bg-[#0EA5E9]`
- **`SYNTHETIC DATA` pill:** `hidden sm:inline-flex items-center gap-1.5 rounded-full bg-[#E8F6FD] border border-[#BAE6FD] px-2.5 py-1 text-[12px] font-semibold tracking-wider text-[#0B6B9E] whitespace-nowrap`
- **Dock bar (collapsed):** `h-12 border-t border-line bg-white/95 backdrop-blur-sm px-4 flex items-center justify-between`
- **Command palette dialog:** `glass-overlay w-full max-w-[640px] rounded-bento overflow-hidden`

---

## 6. TypeScript Props & Data Contracts

```ts
// types/shell.ts
export type LearnNavGroup = 'learn' | 'practise' | 'build' | 'reference' | 'me';

export interface LearnNavItem {
  id: string;
  label: string;
  route: string;
  group: LearnNavGroup;
  icon: string;
  badgeCount?: number;
  badgeVariant?: 'dot' | 'count' | 'new';
  shortcutHint?: string; // e.g. "G H"
}

export interface HintBudgetState {
  available: number;
  maxDaily: number;            // default: 3
  bonusEarnedToday: number;
  spentOnCurrentCase: number;
  replenishesAtIso: string;
  isLockedForExam: boolean;
  lastSpentEvent?: {
    caseId: string;
    ladderLevel: 1 | 2 | 3;
    timestampIso: string;
  };
}

export interface MasterySummary {
  activePathId: string;
  activePathTitle: string;
  masteryPercent: number;      // 0..100
  reasoningStreakDays: number; // consecutive days meeting reasoning habit goal
  streakGoalMetToday: boolean;
}

export type ContextDrawerTab = 'hints' | 'evidence' | 'glossary' | 'notes';

export interface LearnShellProps {
  navItems: LearnNavItem[];
  activeRoute: string;
  hintBudget: HintBudgetState;
  mastery: MasterySummary;
  user: { id: string; displayName: string; role: 'student'; readingLevel: string };
  degradedMode: boolean;       // true when LLM unavailable -> deterministic banner
  isOffline: boolean;
  unreadNotifications: number;
  activeDrawerTab: ContextDrawerTab | null;
  dockState: 'collapsed' | 'panel' | 'fullscreen';
  onToggleSidebar: () => void;
  onOpenCommandPalette: () => void;
  onOpenDrawer: (tab: ContextDrawerTab | null) => void;
  onSetDockState: (state: 'collapsed' | 'panel' | 'fullscreen') => void;
}

export interface CommandPaletteItem {
  id: string;
  category: 'recent' | 'page' | 'case' | 'concept' | 'action' | 'command';
  title: string;
  subtitle?: string;
  shortcut?: string;
  costHintToken?: boolean;
  onSelect: () => void;
}
```

---

## 7. Interaction Flows & Edge Cases

### 7.1 Degraded Mode Banner (Deterministic Honesty)

When the backend health/run event signals the LLM narrator is unavailable, a
slim non-dismissible amber-tinted strip sits just below the Top Bar:
> `[◐] Deterministic mode: calculations, lattice checking, and quizzes work normally; conversational coaching explanations are temporarily limited.`

No modal interruption; students can keep practising Reasoning Gym, lattice
step checking, and Code Lab uninterrupted.

### 7.2 Hint Token Deduction & Undo Safeguard

- Clicking **Hint 1** inside the drawer asks for one light inline confirm *only on the very first hint ever* (remembered via preference); subsequent clicks deduct cleanly with a soft sky-cyan pulse on the top-bar Hint Budget pill (`scale(1.06) -> 1.0`, `220ms`).
- If the network call `POST /api/learn/v1/hints/consume` fails, the token **optimistically rolls back** and displays *"Could not unlock hint — token not deducted."*
- If a student requests Hint 2 on a case where they already unlocked Hint 1, re-reading Hint 1 is ALWAYS free.

### 7.3 Context Drawer vs. Socratic Tutor Dock Coordination

- Opening **Case Studio** defaults the Context Drawer to `hints` (closed on laptops `< 1440px` to maximize pedigree + worksheet space).
- Pressing `Ctrl+/` expands the **Socratic Tutor Dock** smoothly upward (docked panel `380px` tall or right-docked split on ultrawide `>= 1680px`).
- Never cover both the Pedigree AND the Reasoning Worksheet simultaneously.

---

## 8. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Shell Behaviour |
| :--- | :--- |
| **Loading (Shell hydration)** | Static Top Bar & Sidebar chrome render immediately; Hint Budget & Mastery Ring show quiet neutral shimmer pill (`width: 72px`) until `GET /api/learn/v1/state` resolves. |
| **Empty (New learner)** | Mastery Ring shows `0%` with reassuring tooltip: *"Complete your first Case or Gym drill to light your ring."* Hint budget shows `3/3`. |
| **Error (State fetch failed)** | Hint pill shows `? / 3` with retry click; shell remains fully navigable. |
| **Offline** | Top strip reads `Offline · Reading cached history & Concepts`; composer & hint spend disabled; local Pedigree Builder & Notebook drafts stay editable. |
| **Reduced Motion** | Sidebar collapses instantly; drawer appears via opacity; Hint pill bounce replaced by crisp `#0EA5E9` border flash. |

---

## 9. Keyboard Shortcuts (Global Shell)

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+K` / `Cmd+K` | Open / close Command Palette |
| `Ctrl+/` / `Cmd+/` | Toggle Socratic Tutor Dock (collapsed <-> panel) |
| `Ctrl+Shift+/` | Maximize Socratic Tutor to full-page conversation |
| `Ctrl+B` | Collapse / expand left Sidebar |
| `Ctrl+Shift+D` | Toggle right Context Drawer |
| `G` then `H` / `P` / `C` / `G` | Go to Home / Path / Cases / Gym |
| `G` then `W` / `B` / `Q` / `L` | Go to What-if / Builder / Quiz / Code Lab |
| `Shift+?` | Open Keyboard Shortcuts Reference Overlay |
| `Escape` | Close Command Palette -> Popover -> Context Drawer (topmost first) |

---

## 10. WCAG 2.2 AA Rules

- **Skip links (SC 2.4.1):** First tab stop inside `<body>` is `"Skip to main workspace"` (plus secondary `"Skip to Socratic Tutor"`).
- **Landmark roles:** `<header role="banner">`, `<nav aria-label="Primary learning navigation">`, `<main id="main-content">`, `<aside aria-label="Context hints and glossary">`.
- **Current page marker:** Active sidebar link sets `aria-current="page"`.
- **Collapsed icon rail:** Each icon button retains a descriptive `aria-label` and opens a hover/focus tooltip (`role="tooltip"`).
- **Hint Budget pill:** Announces `"Hint budget: 2 of 3 tokens remaining. Activate to see replenishment and costs."` — never relies only on filled/empty dots.
- **Command Palette:** Implements ARIA `combobox` + `listbox` pattern with `aria-activedescendant` tracking arrow-key selection.
- **Focus restoration:** Closing any drawer, popover, or palette returns focus to its invoking button.

---

## 11. Backend API & Learning Service Mapping

| Shell Element | Backend Endpoint | Notes |
| :--- | :--- | :--- |
| Top bar hint budget & mastery ring | `GET /api/learn/v1/summary` | New Learning State Service (#3); returns `HintBudgetState`, `MasterySummary`, due counts |
| Spend hint token | `POST /api/learn/v1/hints/consume` | Atomic decrement with idempotency key; blocks during Exam mode (`E_EXAM_NO_HINTS`) |
| Hint history list | `GET /api/learn/v1/hints/history` | Audit of redeemed hints per case |
| Notifications bell | `GET /api/learn/v1/notifications` | New Notifications Service (#9): Case of the Week, spaced-rep due, badge earned |
| Command palette search | `GET /api/learn/v1/search?q=...` | Scoped strictly to synthetic cases, concepts, and user's own notebook |
| Degraded mode status | `GET /health` + SSE `run.degraded` | Existing health & orchestrator events |

---

## 12. Shell Layout Dimensions, Z-Index & Responsive Spec

```text
+-----------------------+--------------+--------------+---------------+
| Breakpoint            | Sidebar      | Top Bar      | Context Drawer|
+-----------------------+--------------+--------------+---------------+
| >= 1440px (Wide)      | 240px open   | 56px sticky  | 340px inline  |
| 1280px - 1439px       | 240px / 68px | 56px sticky  | 340px overlay |
| 768px - 1279px (Tab)  | 68px rail    | 56px sticky  | 360px sheet   |
| < 768px (Mobile)      | bottom tabs  | 52px sticky  | full sheet    |
+-----------------------+--------------+--------------+---------------+
```

### 12.1 Sample Shell Summary Payload (`GET /api/learn/v1/summary`)

```json
{
  "user": { "id": "usr_stu_042", "displayName": "Maya", "role": "student", "readingLevel": "intermediate" },
  "activePath": { "id": "mendelian-2", "title": "Mendelian Patterns II" },
  "mastery": { "masteryPercent": 68, "reasoningStreakDays": 4, "streakGoalMetToday": true },
  "hintBudget": {
    "available": 2,
    "maxDaily": 3,
    "bonusEarnedToday": 1,
    "spentOnCurrentCase": 1,
    "replenishesAtIso": "2026-12-30T00:00:00+05:30",
    "isLockedForExam": false
  },
  "badges": {
    "dailyUnsolved": false,
    "gymDueCount": 2,
    "quizDueCount": 4,
    "unreadNotifications": 1
  },
  "degradedMode": false,
  "isSyntheticOnly": true
}
```

### 12.2 Socratic Tutor Dock Modes (Collapsed -> Panel -> Fullscreen)

```text
MODE 1 — COLLAPSED (48px bottom bar):
  Always shows 1 context-aware placeholder chip ("Ask about II-2 ◌/// or /hint")
  plus quick [Quick | Explain-steps] pill and [^ Expand] button.

MODE 2 — DOCKED PANEL (380px tall on laptops, 420px right pane on >=1680px):
  Keeps Pedigree & Worksheet visible above/beside so learner reads side-by-side.
  Includes PonderPanel + EvidenceChips + suggested follow-up pills from
  active insights/testing-gap detectors (never hallucinated prompts!).

MODE 3 — FULLSCREEN (/learn/tutor):
  Full-height thread with Case/Concept context header pinned at top,
  bookmark-to-notebook button on every answer, and [v Return to Studio] chip.
```

### 12.3 Error Codes & Notification Categories

| Error / Event | Behaviour |
| :--- | :--- |
| `E_EXAM_NO_HINTS` (403) | Toast: *"Hints are paused during Exam mode."* Lock button shows `Exam` badge |
| `E_HINT_DEPLETED` (409) | Opens Hint Budget popover highlighting *"Try a 2-min Gym drill for +1 token"* |
| `notif.cotw_released` | Sky-cyan dot on Case Library sidebar link + bell item |
| `notif.spaced_rep_due` | Subtle numeric count on Quiz & Review link |
| `notif.mastery_unlocked` | Teal dot on Learning Path link celebrating new unlocked tier |
| `notif.streak_paused` | Gentle welcome-back note only (zero alarm badges) |

---

## 13. Anti-Patterns (Strictly Forbidden)

1. **No Toxic Streak Shaming:** Never show sad mascots, flashing red timers, or pay-to-restore-streak prompts.
2. **No Hard Lockout at 0 Hints:** Students at `0/3` tokens must still be able to reason, guess, check steps, and earn a token via a quick drill.
3. **No Hiding `SYNTHETIC DATA` in Mobile Compact Mode:** Shorten to `SYNTHETIC` pill at `< 480px`, never remove completely.
4. **No Cluttered Notification Red Dots Everywhere:** Limit sidebar badges to subtle sky-cyan dots or small counts (`<= 2` active badges typical).
5. **No Modal Ads or Upsells:** GenInherit Learn is a focused academic dojo.
6. **No Nested Dual Scrollbars Trap:** Keep Main Canvas and Context Drawer independently scrollable with clear `overscroll-behavior: contain`.
7. **No Unannounced Focus Jumps:** Changing routes should reset focus cleanly to the page heading without stealing focus during background SSE updates.
8. **No `Ctrl+K` Stealing Browser Inputs Incorrectly:** Inside Code Lab editor, respect editor shortcuts where applicable while allowing `Ctrl+K` when mapped via explicit chord or palette button.
9. **No Floating Support Chat Bubble Covering Worksheet Actions:** Socratic Tutor lives inside the dedicated bottom dock — never an overlapping corner widget.
10. **No Disabled Menus for Care/Research:** Student accounts simply never see Care or Research navigation items.

---

## 14. QA & Verification Checklist

- [ ] Desktop (1440px), laptop (1280px), tablet (820px), and mobile (390px) layouts switch cleanly with zero horizontal overflow.
- [ ] `Ctrl+K` opens palette, arrow keys move `aria-activedescendant`, `Enter` navigates, `Escape` restores focus.
- [ ] Hint token spend decrements atomically, updates pill visually + for screen readers, and rolls back cleanly on simulated 500 error.
- [ ] Exam mode switches Hint pill cleanly to locked badge (`Exam · No hints`).
- [ ] Degraded mode strip displays honestly when LLM narrator is offline while deterministic routes stay active.
- [ ] Collapsed 68px icon rail provides accessible tooltips on both mouse hover and keyboard focus.
- [ ] Socratic Tutor dock transitions cleanly across Collapsed / Panel / Fullscreen without losing typed draft.
