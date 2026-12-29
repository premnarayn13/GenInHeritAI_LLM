# GenInherit Learn — 04. Epistemic Components & Teaching Badges

```text
================================================================================
 DOCUMENT   : 04_epistemic_components_and_teaching_badges.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: Shared component library rendered across /learn/*
 DATA SCOPE : SYNTHETIC DATA ONLY
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Unknown is NEVER drawn like absent, anywhere. Shape + pattern
               + colour + label always travel together."
================================================================================
```

## 1. The Epistemic Vocabulary — Signature Visual Language

The single most important clinical and scientific habit GenInherit Learn trains
is distinguishing **"we tested and it was absent"** from **"we never tested
it."** Every component in this specification enforces **redundant encoding**
(glyph shape + fill/SVG pattern + stroke colour + accessible text label) so
uncertainty survives colour-blindness, classroom projectors, grayscale print,
and screen readers.

### 1.1 Master Epistemic State Matrix

```text
+-------------------+-------+----------------------------+-------------------+----------------------+
| Epistemic State   | Glyph | Visual Fill / Pattern      | Stroke / Border   | Teaching Cue (Hover) |
+-------------------+-------+----------------------------+-------------------+----------------------+
| Verified Present  |   ●   | Solid blue (#1252B8)       | #1252B8 solid 2px | Assay confirmed pos. |
| Verified Absent   |   ○   | Pure white (#FFFFFF)       | #2F7BEA solid 2px | Assay confirmed neg. |
| Unknown (Untested)|   ◌   | Grey-blue diagonal hatch   | #64748B dotted 2p | NOT tested (do NOT   |
|                   |       | (#DCE5F1 / #F2F7FE 45deg)  |                   | assume negative!)    |
| Conflicting       |   ◐   | Soft amber (#FFFBEB)       | #D97706 zigzag    | Two sources disagree |
| Inferred (Engine) |   ◑   | Blue->white gradient + bar | #2F7BEA solid 1.5 | Computed posterior   |
| Ghost (Anecdote)  |   ⬚   | Transparent, opacity 0.58  | #94A3B8 dashed 1.5| Unverified hearsay   |
+-------------------+-------+----------------------------+-------------------+----------------------+
```

> **NON-NEGOTIABLE INVARIANT:**
> `Unknown` (`◌` + diagonal hatch + dotted ring) MUST NEVER share border style,
> fill, or CSS class with `Verified Absent` (`○` + hollow white + solid blue
> ring). Unit tests and visual regression checks fail the build if their
> rendered SVG signatures collide.

---

## 2. Component Wireframes

### 2.1 `EpistemicBadge` (Inline Pill + Micro Glyph Modes)

```text
FULL BADGE:
  [ ● Verified present ]   [ ○ Verified absent ]   [ ◌/// Unknown ]
  [ ◐⚡ Conflicting ]       [ ◑ Inferred · 67% ]    [ ⬚ Ghost ]

COMPACT (table cell / pedigree key):
  [●]  [○]  [◌///]  [◐]  [◑ 67%]  [⬚]

INTERACTIVE HOVER / CLICK POPOVER (glass-overlay):
+--------------------------------------------------+
| [◌///] UNKNOWN — Not tested yet                  |
|                                                  |
| Why it matters: An untested relative could still |
| carry the variant. Treating ◌ as ○ is the #1     |
| inheritance reasoning mistake (Rule E-UNK-01).   |
|                                                  |
| Source: No assay record in synthetic ledger v3.  |
| [ See mini-lesson: Unknown vs Absent -> ]        |
+--------------------------------------------------+
```

### 2.2 `CertaintyStrip` (Mandatory Above Every Answer & Reveal)

```text
+------------------------------------------------------------------------------+
| EVIDENCE MIX:  [●●●●●● Observed 6] [◑◑◑ Inferred 3] [◌◌/// Unknown 2]       |
|  ■■■■■■■■■■■■▓▓▓▓▓▓░░///                                                     |
|  Observed: 54.5%   Inferred: 27.3%   Unknown: 18.2%   [?] Click to inspect   |
+------------------------------------------------------------------------------+
  (If conflicts > 0, renders amber segment: [◐⚡ Conflict 1])
```

### 2.3 `ConfidenceBand` (Never a Bare Percentage!)

```text
+--------------------------------------------------------------------+
| Carrier probability for II-2 (sister of proband)                   |
|                                                                    |
|   0%            25%           50%  [ 66.7% ]  75%           100%   |
|   |--------------|-------------|======●========|--------------|    |
|                                ^    42% - 84%  ^                   |
|                                low    point   high                 |
|                                                                    |
| Why this wide? Mother (I-2) is Unknown [◌///] — penetrance 0.6-0.9 |
| [ Tune assumptions in What-if lab -> ]                             |
+--------------------------------------------------------------------+
```

### 2.4 `EvidenceChip` & `ProvenancePopover`

```text
INLINE IN SENTENCE:
  "Male-to-male transmission from I-1 to II-1 rules out X-linked inheritance"
   [EV: I-1● -> II-1●]  [F050 lattice]

CLICKING [EV: I-1● -> II-1●] OPENS glass-overlay ProvenancePopover:
+------------------------------------------------------+
| PROVENANCE TRACE                        [SYNTHETIC]  |
|                                                      |
| Claim:  I-1 passed pathogenic variant to son II-1    |
|   |                                                  |
|   +-- Evidence: Tier 1 Panel · SNV/indel (cov 120x)  |
|   |             Note: excludes large deletions       |
|   |                                                  |
|   +-- Ledger:   SYN-014 · v3 (immutable)             |
|   +-- Engine:   F050 falsification_lattice · R-XLD-1 |
|                                                      |
| [ Highlight on pedigree ]   [ Save to Notebook ]     |
+------------------------------------------------------+
```

### 2.5 `TeachingBadge` Family (Calm, Non-Childish Learn Badges)

```text
MASTERY NODE BADGES:
  [ ○ Not started ]   [ ◔ Practising 2/3 ]   [ ◕ Calibrating ]   [ ✓ Mastered ]

ERROR-CATALOGUE / MISCONCEPTION CHIP (amber-neutral coaching style):
  [ ⚑ Misconception: Unknown ≠ Absent ]   [ ⚑ Skipped Falsifier Check ]

EPISTEMIC DIFFICULTY & ARCHETYPE PILLS:
  [ Tier 2 · Intermediate ]   [ X-linked ]   [ Incomplete Penetrance ]

CALIBRATION TAG:
  [ ⚖ Well-calibrated (±6%) ]   [ ↗ Slightly overconfident (+20%) ]
```

### 2.6 `PedigreeNodeGlyph` (Exact SVG Patterns — Never Collide!)

```text
MALE (square) & FEMALE (circle) across all 6 epistemic states:

  Present ●       Absent ○        Unknown ◌       Conflict ◐      Inferred ◑      Ghost ⬚
  +-------+       +-------+       + . . . +       +/\/\/\/+       +---+---+       + - - - +
  |███████|       |       |       : / / / :       <  ◐ !  >       |███|   |       | (faded|
  |███████|       |       |       : / ? / :       <       >       |███|67%|       |  58%) |
  +-------+       +-------+       + . . . +       +\/\/\/\+       +---+---+       + - - - +
  solid #1252B8   solid #2F7BEA   dotted #64748B  zigzag #D97706  split blue/wht  dashed #94A3B8
                  pure white bg   diagonal hatch  amber tint bg   + micro probbar transparent
```

---

## 3. Exact SVG Pattern Definitions & CSS/Tailwind Specs

Mount `<EpistemicSvgDefs />` **once** at the Learn shell root so every
PedigreeCanvas, CertaintyStrip, legend, and chart reuses identical patterns:

```tsx
// components/epistemic/EpistemicSvgDefs.tsx
export function EpistemicSvgDefs() {
  return (
    <svg width="0" height="0" aria-hidden="true" style={{ position: 'absolute' }}>
      <defs>
        {/* Unknown: 45-degree grey-blue diagonal hatch (MANDATORY) */}
        <pattern
          id="geninherit-hatch-unknown"
          width="8"
          height="8"
          patternUnits="userSpaceOnUse"
          patternTransform="rotate(45)"
        >
          <rect width="8" height="8" fill="#F2F7FE" />
          <line x1="0" y1="0" x2="0" y2="8" stroke="#B9CBE3" strokeWidth="3" />
        </pattern>

        {/* High-contrast unknown hatch */}
        <pattern
          id="geninherit-hatch-unknown-hc"
          width="8"
          height="8"
          patternUnits="userSpaceOnUse"
          patternTransform="rotate(45)"
        >
          <rect width="8" height="8" fill="#FFFFFF" />
          <line x1="0" y1="0" x2="0" y2="8" stroke="#64748B" strokeWidth="3" />
        </pattern>

        {/* Inferred linear split gradient */}
        <linearGradient id="geninherit-grad-inferred" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="50%" stopColor="#2F7BEA" />
          <stop offset="50%" stopColor="#EBF3FE" />
        </linearGradient>
      </defs>
    </svg>
  );
}
```

```css
/* styles/epistemic.css */
.epi-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 2px 10px;
  border-radius: 9999px;
  font-size: 0.75rem;      /* 12px */
  font-weight: 600;
  line-height: 1.5;
  white-space: nowrap;
  font-variant-numeric: tabular-nums;
}

.epi-badge[data-state="present"] {
  background: #EBF3FE;
  color: #0A2A5E;
  border: 1px solid #2F7BEA;
}
.epi-badge[data-state="absent"] {
  background: #FFFFFF;
  color: #1252B8;
  border: 1.5px solid #2F7BEA;
}
.epi-badge[data-state="unknown"] {
  color: #334155;
  border: 1.5px dotted #64748B;
  background-color: #F2F7FE;
  background-image: repeating-linear-gradient(
    -45deg,
    #DCE5F1 0px, #DCE5F1 2.5px,
    #F2F7FE 2.5px, #F2F7FE 6px
  );
}
.epi-badge[data-state="conflicting"] {
  background: #FFFBEB;
  color: #92400E;
  border: 1.5px dashed #D97706;
  box-shadow: inset 0 0 0 1px rgba(217, 119, 6, 0.25);
}
.epi-badge[data-state="inferred"] {
  background: linear-gradient(90deg, #C9DEFB 0%, #FFFFFF 100%);
  color: #0A2A5E;
  border: 1px solid #2F7BEA;
}
.epi-badge[data-state="ghost"] {
  background: transparent;
  color: #64748B;
  border: 1.5px dashed #94A3B8;
  opacity: 0.72;
}

/* EvidenceChip — interactive button pill */
.evidence-chip {
  @apply inline-flex items-center gap-1 px-2 py-0.5 rounded-[6px]
         bg-[#E8F6FD] border border-[#BAE6FD] text-[#0B6B9E]
         font-mono text-[12px] font-medium cursor-pointer
         hover:bg-[#BAE6FD]/45 hover:border-[#0EA5E9]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0EA5E9];
}
```

---

## 4. TypeScript Props & Data Contracts

```ts
// types/epistemic.ts
export type EpistemicState =
  | 'present'
  | 'absent'
  | 'unknown'
  | 'conflicting'
  | 'inferred'
  | 'ghost';

export interface EpistemicBadgeProps {
  state: EpistemicState;
  label?: string;                // overrides default localized label
  probability?: number;          // 0..1 — only valid when state === 'inferred'
  size?: 'xs' | 'sm' | 'md';
  compact?: boolean;             // glyph + aria-label only
  interactive?: boolean;         // enables Teaching Popover on click/hover
  teachingTip?: string;          // contextual Learn explanation
  conceptSlug?: string;          // links to /learn/concepts/:slug
  onInspect?: () => void;
}

export interface CertaintyCounts {
  observed: number;
  inferred: number;
  unknown: number;
  conflicting?: number;
}

export interface CertaintyStripProps {
  counts: CertaintyCounts;
  showPercentages?: boolean;
  onSegmentClick?: (segment: keyof CertaintyCounts) => void;
  title?: string;
}

export interface ConfidenceBandProps {
  label: string;
  point: number;                 // 0..1
  low: number;                   // lower bound 0..1
  high: number;                  // upper bound 0..1
  reason: string;                // mandatory! never show a bare percentage
  assumptions?: string[];
  format?: 'percent' | 'ratio';
  onTuneClick?: () => void;
}

export interface EvidenceRef {
  id: string;
  shortLabel: string;            // e.g. "I-1● -> II-1●"
  functionId: string;            // e.g. "F050"
  ruleId?: string;               // e.g. "R-XLD-MALE-MALE"
  ledgerVersion: number;
  tier: 1 | 2 | 3;
  assayScope?: string;           // e.g. "Panel SNV/indel; excludes deletions"
  epistemicState: EpistemicState;
  isSynthetic: true;             // compile-time Learn invariant!
}

export interface ProvenancePopoverProps {
  evidence: EvidenceRef;
  claimText: string;
  open: boolean;
  onOpenChange: (open: boolean) => void;
  onHighlightOnPedigree?: (evidenceId: string) => void;
  onSaveToNotebook?: (evidence: EvidenceRef) => void;
}

export interface MisconceptionBadgeProps {
  errorCode: string;             // e.g. "E-UNK-01"
  title: string;                 // e.g. "Treated Unknown as Absent"
  occurrences: number;
  onPracticeDrill: (errorCode: string) => void;
}
```

---

## 5. Interaction Flows

### 5.1 Inspecting an Epistemic Badge or Evidence Chip

1. Student hovers (`300ms` intent delay) or clicks/presses `Enter` on an `EvidenceChip` or interactive `EpistemicBadge`.
2. Glassmorphic `ProvenancePopover` anchors smartly via Floating UI (`flip`, `shift`, `8px` viewport padding).
3. Displays: Plain claim -> Assay tier & scope -> Ledger version (`v3 · immutable`) -> Engine function ID (`F050`) -> Actions (`Highlight on pedigree`, `Save to Notebook`).
4. Clicking **Highlight on pedigree** dispatches `pedigree.pulseNodes(ids)` with a sky-cyan ring (`#0EA5E9`) for `1800ms`.

### 5.2 CertaintyStrip Cross-Filtering

Clicking the `Unknown 2` hatched segment on `CertaintyStrip` highlights all
untested (`◌///`) nodes on the pedigree or filters the Reasoning Worksheet
evidence picker to unknowns — reinforcing habit #2 (*"separate observed from
inferred from unknown"*).

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| Component State | Rendering Spec |
| :--- | :--- |
| **Loading** | `CertaintyStrip` renders a full-width quiet `#DCE5F1` shimmer bar; `ConfidenceBand` shows skeleton track; never flashes `0%` while fetching! |
| **Empty (`counts = {0,0,0}`)** | `CertaintyStrip` shows dashed neutral bar: *"No claims recorded yet — evaluate a step to populate."* |
| **Error (Missing provenance)** | `ProvenancePopover` honestly says *"Source record unavailable (Request ID: …)"* and displays amber `Conflicting/Incomplete` warning instead of blank popover. |
| **Offline** | Cached provenance records render normally; `Save to Notebook` queues in IndexedDB with local check indicator. |
| **Reduced Motion** | Pedigree highlight pulse becomes a steady crisp `#0EA5E9` outer halo; popover opens instantaneously without scale transition. |

---

## 7. Keyboard Shortcuts & Focus Behavior

| Control | Key | Action |
| :--- | :--- | :--- |
| `EpistemicBadge` (interactive) | `Enter` / `Space` | Open/close teaching popover |
| `EvidenceChip` | `Enter` / `Space` | Open `ProvenancePopover` |
| `CertaintyStrip` segments | `ArrowLeft` / `ArrowRight` | Cycle Observed / Inferred / Unknown segments |
| `CertaintyStrip` segment | `Enter` | Filter/highlight matching pedigree nodes |
| `ProvenancePopover` | `Escape` | Close and return focus to chip |

---

## 8. WCAG 2.2 AA Rules

- **Non-colour differentiation (SC 1.4.1):** Every state passes the **grayscale test** (solid vs hollow vs diagonal hatch vs zigzag vs split gradient vs dashed faded).
- **Descriptive `aria-label`:** Screen readers announce `"II-2: Unknown, not tested yet. Do not treat as negative."` rather than `"circle icon"`.
- **Probability range announcements:** `ConfidenceBand` exposes `role="img"` plus text summary `"66.7 percent, bounds 42 to 84 percent, because mother I-2 is untested"`.
- **Popover accessibility:** Non-modal popovers announce cleanly, allow arrow/tab navigation to `See mini-lesson`, and never disappear when moving cursor across the trigger-to-popover gap (`safePolygon`).
- **Minimum SVG contrast:** Dotted stroke `#64748B` against `#FFFFFF` is `4.8:1` (exceeds WCAG SC 1.4.11 `3:1` non-text contrast).

---

## 9. Backend API & Function Mapping

| Component | Backend Source |
| :--- | :--- |
| `EpistemicBadge` state | `PedigreeSpec` (`F091`), AnswerBundle claim epistemic tags |
| `CertaintyStrip` counts | AnswerBundle summary counts (`observed`, `inferred`, `unknown`, `conflicting`) |
| `ConfidenceBand` point & bounds | `F051`, `F053`, `F060`, `F092`, `F093` (carrier/recurrence with bounds) |
| `EvidenceChip` / `ProvenancePopover` | Provenance endpoint (`/runs/{run_id}/provenance`), `F102`, `F103`, ledger records |
| `MisconceptionBadge` | Biology engine error catalogue mapped by Learning State Service (#3) |
| Mini-lesson links | Glossary & Concept API (#11) |

---

## 10. Print, Grayscale & Color-Vision Deficiency Matrix

Every epistemic state MUST remain separable under simulated **Deuteranopia**,
**Protanopia**, **Tritanopia**, **pure grayscale**, and **black-and-white
laser print**:

| State | Color-Blind Cue | Grayscale Cue | Laser Print Cue | Screen Reader Text |
| :--- | :--- | :--- | :--- | :--- |
| Present (`●`) | Solid dark shape | Dark filled (`#1252B8`) | Solid black/charcoal | "Verified present" |
| Absent (`○`) | Hollow ring | Pure white interior | Clear thin border | "Verified absent" |
| Unknown (`◌`) | Diagonal hatch + dots | Striped grey interior | Crisp 45° line hatch | "Unknown, not tested yet" |
| Conflicting (`◐`) | Zigzag border + `!` | Sawtooth outline | Jagged frame + `!` | "Conflicting evidence" |
| Inferred (`◑`) | Split fill + prob bar | Half-dark / half-light | Half-shaded + `%` label | "Inferred posterior" |
| Ghost (`⬚`) | Dashed + faded | Broken border, light ink | Thin dashed outline | "Unverified anecdote" |

### 10.1 Sample Component Usage (React JSX Canonical Pattern)

```tsx
// Canonical usage inside a Learn explanation card
<div className="space-y-3">
  <CertaintyStrip
    counts={{ observed: 6, inferred: 3, unknown: 2, conflicting: 0 }}
    showPercentages
    onSegmentClick={(seg) => highlightPedigreeByState(seg)}
  />

  <p className="text-base leading-relaxed text-ink-900">
    Because mother{' '}
    <EpistemicBadge state="unknown" label="I-2" interactive conceptSlug="unknown-vs-absent" />{' '}
    has not been sequenced, we cannot rule out autosomal recessive transmission.
    <EvidenceChip
      shortLabel="EV: I-2◌///"
      onClick={() => openProvenance('ev_i2_untested')}
    />
  </p>

  <ConfidenceBand
    label="II-2 Carrier Probability"
    point={0.667}
    low={0.42}
    high={0.84}
    reason="I-2 is Unknown (◌///) and penetrance ranges from 0.6 to 0.9."
    onTuneClick={() => navigate('/learn/whatif?focus=II-2')}
  />
</div>
```

### 10.2 Automated Visual Regression Assertions

- `expect(unknownFill).toContain('hatch-unknown')`
- `expect(unknownStrokeDash).not.toBe('none')`
- `expect(absentStrokeDash).toBe('none')`
- `expect(confidenceBandText).toMatch(/\d+.*%.*-.*\d+.*%/)` (proves bounds exist!)
- `expect(badgeAriaLabel).not.toBe('')`

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **No Drawing Unknown as Hollow White:** The #1 fatal UX bug in GenInherit. Unknown MUST ALWAYS carry the diagonal hatch + dotted ring.
2. **No Bare Percentages:** Never render `"67%"` without bounds and a `reason` string via `ConfidenceBand`.
3. **No Tooltip-Only Critical Meaning:** On mobile/touch, badges must open on tap — never rely solely on `:hover`.
4. **No Unsourced Factual Claims:** Every sentence in a Tutor explanation or Reveal card stating a biological fact MUST end with an `EvidenceChip`.
5. **No Solid Amber Fill for Conflicts:** Keep conflict bg soft `#FFFBEB` with `#92400E` text so contrast exceeds `7:1`.
6. **No Flashing `0%` During Load:** Use shimmer placeholders until posterior calculations resolve.
7. **No Confusing Ghost Nodes with Absent:** Ghost (`⬚`) means unverified anecdote; never let students rule out a hypothesis solely using a ghost node without warning.
8. **No `isSynthetic: false` Types in Learn:** Enforce `isSynthetic: true` at the TypeScript contract level so clinical records can never accidentally render in teaching badges.
9. **No Overcrowded Pedigree Badges:** On small nodes (`< 32px`), show only the glyph + pattern; defer text labels to selection drawer and hover popover.
10. **No Red Shaming Misconception Chips:** Frame misconceptions constructively as named diagnostic skills (`⚑ Unknown ≠ Absent`), paired with a one-click drill.

---

## 12. QA & Verification Checklist

- [ ] Grayscale screenshot check: all 6 epistemic states remain unambiguously distinguishable.
- [ ] Print preview renders `#geninherit-hatch-unknown` hatch sharply.
- [ ] `ConfidenceBand` TypeScript props reject rendering without `reason`, `low`, and `high`.
- [ ] Keyboard tabbing reaches every `EvidenceChip`, opens `ProvenancePopover`, and returns focus on `Escape`.
- [ ] Screen reader test confirms `◌` announces `"Unknown, not tested yet"`, never `"empty circle"`.
- [ ] Visual regression snapshot verifies `EpistemicBadge[data-state="unknown"]` differs structurally from `data-state="absent"`.
- [ ] Automated CI check confirms all 6 epistemic glyphs pass WCAG 2.2 SC 1.4.11 (`>= 3:1` non-text contrast).
