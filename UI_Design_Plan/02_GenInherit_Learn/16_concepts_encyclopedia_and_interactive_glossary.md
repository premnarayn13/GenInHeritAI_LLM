# 16 — Concepts Encyclopedia & Interactive Glossary (`/learn/concepts`)

```text
====================================================================================================
 DOCUMENT  : 16_concepts_encyclopedia_and_interactive_glossary.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/concepts  |  /learn/concepts/:slug  |  /learn/concepts/glossary
 DATA MODE : SYNTHETIC DATA ONLY — every worked example uses interactive synthetic mini-pedigrees
 DENSITY   : Comfortable (16px body prose, max 68ch reading column, tabular-nums for math/odds)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Knowledge Architecture & Role Across Learn

The **Concepts Encyclopedia & Interactive Glossary** (`/learn/concepts`) is the canonical reference library of **GenInherit Learn** — and also powers the contextual right-drawer mini-lessons embedded across **Reasoning Gym** (`/learn/gym`), **Quiz Repair** (`/learn/quiz`), **Pedigree Builder** (`R1–R9` rules), and the **Socratic Tutor**.

Rather than dry textbook walls of text, **every core concept** combines:
1. A crisp **one-sentence definition** written at three switchable depth levels (`Beginner`, `Intermediate`, `Advanced`).
2. A live **interactive mini-pedigree or visual** demonstrating the exact epistemic glyph rule (`●`, `○`, `◌`, `◐`, inferred, `⬚`).
3. A **`"Common Trap"`** callout tied directly to the engine's misconception code (`ERR_*`).
4. One-click **Try It** bridges to the exact **Reasoning Gym drill**, **What-If preset**, or **Code Lab template**.
5. **Internationalisation readiness** (`en` primary; `ta` Tamil and `hi` Hindi key slots pre-structured, RTL-safe CSS logical properties).

### 1.1 Content Taxonomy (8 Curated Domains)

| Domain | Example Concepts / Slugs | Interactive Artifact | Linked Engine Fn |
| :--- | :--- | :--- | :--- |
| **1. Epistemic Vocabulary** | `unknown-vs-absent`, `conflicting-assays`, `ghost-nodes`, `inferred-posterior` | Clickable 6-glyph comparison strip | `F050`, `F102` |
| **2. Genotype & Notation** | `zygosity`, `ploidy-non-par`, `hemizygous`, `hgvs-basics` | Live allele/sex validator chip | `R9`, `F091` |
| **3. Mendelian Modes** | `autosomal-dominant`, `autosomal-recessive`, `x-linked-recessive`, `x-linked-dominant`, `y-linked` | Flip-one-parent mini-pedigree | `F050` |
| **4. Reading Pedigrees** | `male-to-male`, `skipped-generation`, `obligate-carrier`, `nsgc-symbols` | Interactive hover-rule overlay | `F050`, `F051` |
| **5. Kinship & Loops** | `kinship-coefficient`, `inbreeding-f`, `consanguinity-loop`, `ibd-vs-ibs` | Clickable path tracer | `F053` |
| **6. Penetrance & Age** | `incomplete-penetrance`, `age-dependent-penetrance`, `phenocopy`, `expressivity` | Mini slider curve (`0.2–1.0`) | `F060`, `F093` |
| **7. Special Mechanisms** | `de-novo`, `germline-mosaicism`, `imprinting`, `mitochondrial-maternal`, `anticipation` | Origin toggle pedigree | `F050`, P01–P16 |
| **8. Evidence & Testing** | `assay-scope`, `tier-classification`, `notation-only-conflict`, `minimum-test` | Interactive test selector | `F084–F086`, `F103` |

---

## 2. Locked Visual Design Tokens (Learn Sky-Cyan Accent Shift)

```css
/* Core Brand & Neutral Tokens */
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

/* Semantic Status Tokens */
--status-ok:     #0D9488;
--status-warn:   #D97706;
--status-danger: #DC2626;

/* Learn Portal Accent Shift */
--portal-accent:        #0B6B9E;
--portal-accent-bright: #0EA5E9;
--portal-soft:          #E8F6FD;

/* Reference / Reading Column Tokens */
--concept-measure:    68ch;
--concept-trap-bg:    #FFFBEB;
--concept-trap-line:  #D97706;
--concept-callout-bg: #E8F6FD;
--glossary-pill-bg:   #F2F7FE;
--glossary-match-hl:  #BAE6FD;
```

### 2.1 Epistemic Vocabulary Canonical Legend (Interactive on Hub)

Every concept referencing presence, absence, or uncertainty embeds the shared `EpistemicBadge` component:

| State | Glyph | Fill / Hatch | One-Line Glossary Definition |
| :--- | :---: | :--- | :--- |
| Verified present | `●` | Solid `#1252B8` | Confirmed affected / variant detected by documented assay or exam |
| Verified absent | `○` | White fill, 2px `#1252B8` ring | Confirmed tested-negative / examined unaffected (**assay scope matters!**) |
| Unknown | `◌` | Dotted ring + 45° grey-blue hatch | Untested or unobserved — **NEVER** drawn like `○` or treated as negative |
| Conflicting | `◐` | Split circle + `#D97706` amber zigzag | True discrepancy or pending resolution between two sources |
| Inferred | ◑ | Gradient blue-white + prob bar | Engine-calculated posterior belief, never a direct observation |
| Ghost | `⬚` | Dashed faded ring | Unverified anecdote or hearsay; excluded from hard falsification |

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Concepts Encyclopedia Hub (`/learn/concepts`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit Learn] [Concepts & Glossary] [Search concepts/glossary  Ctrl+K] [SYNTHETIC] |
+----------+---------------------------------------------------------------------------+-----------+
| SIDEBAR  |  CONCEPTS ENCYCLOPEDIA                               [Quick Glossary A-Z] | DRAWER    |
|          |  Visual guides, rules, and interactive mini-pedigrees.                    |           |
| Learn    |                                                                           | BOOKMARKS |
|  Home    |  [Search: "obligate carrier", "R6", "ERR_UNK_NEG"...            ] [All v] |           |
|  Path    |  Level filter: ( )Beginner  (o)Intermediate  ( )Advanced                  | * Unknown |
| Practise |                                                                           |   vs Abs. |
|  Cases   |  PINNED: THE EPISTEMIC VOCABULARY (click any glyph to try it!)            | * Obligate|
|  Gym     |  [● Present] [○ Absent] [◌ Unknown (hatch)] [◐ Conflict] [◑ Inf] [⬚ Ghost]|   carrier |
|  What-if |                                                                           | * Age &   |
|  Builder |  BROWSE BY DOMAIN                                                         |   penetr. |
|  Quiz    |  +--------------------------+  +--------------------------+               |           |
| Build    |  | 1. Epistemic Vocabulary  |  | 2. Genotype & Notation   |               | RECENTLY  |
|  Code    |  | 4 guides · 2 interactive |  | 4 guides · R9 live check |               | TRIGGERED |
| Ref      |  | [Open Domain ->]         |  | [Open Domain ->]         |               | BY ERRORS |
| >Concepts|  +--------------------------+  +--------------------------+               |           |
| Me       |  +--------------------------+  +--------------------------+               | ERR_UNK_  |
|  Progress|  | 3. Mendelian Modes       |  | 4. Reading Pedigrees     |               | NEG (4x)  |
|  Notebook|  | 5 guides · flip demos    |  | 4 guides · NSGC symbols  |               | [Review]  |
|          |  +--------------------------+  +--------------------------+               |           |
|          |  +--------------------------+  +--------------------------+               | Language: |
|          |  | 5. Kinship & Loops       |  | 6. Penetrance & Age      |               | [EN v]    |
|          |  | 4 guides · path tracer   |  | 4 guides · curve slider  |               | (ta/hi    |
|          |  +--------------------------+  +--------------------------+               |  planned) |
+----------+---------------------------------------------------------------------------+-----------+
```

### 3.2 Concept Detail Article (`/learn/concepts/unknown-vs-absent`)

```text
+--------------------------------------------------------------------------------------------------+
| <- Concepts / Epistemic Vocabulary / Unknown vs Absent           [Bookmark ★] [Save to Notebook] |
|                                                Reading level: [Beginner | *Interm.* | Advanced]  |
+--------------------------------------------------------------------+-----------------------------+
|  UNKNOWN vs. ABSENT                                                | ON THIS PAGE                |
|  Tag: Epistemic Core · Linked rule: R6 · Engine: F050              |  - Short definition         |
|                                                                    |  - Interactive demo         |
|  CORE IDEA (2 sentences)                                           |  - Common trap              |
|  A relative marked `○` (verified absent) was tested or examined    |  - Engine rule (`F050`)     |
|  and found negative within the assay's scope. A relative marked    |  - Practice bridges         |
|  `◌` (unknown) simply lacks data — never let missing data act as   |                             |
|  a falsifier.                                                      | PRACTISE THIS RIGHT NOW     |
|                                                                    |  [Gym: Unknown or Absent?]  |
|  +--------------------------------------------------------------+  |  [What-If: Flip II-3 demo]  |
|  | INTERACTIVE MINI-PEDIGREE (SYN-CON-004)                      |  |  [Quiz: 3-card repair set]  |
|  | Toggle II-3:   ( ) ○ Verified Negative   (o) ◌ Unknown       |  |  [Code Lab: Bayes missing]  |
|  |                                                              |  |                             |
|  |   [I-1]● --- (I-2)○                                          |  | RELATED TERMS               |
|  |          |                                                   |  |  #assay-scope               |
|  |   [II-1]●   (II-3)◌  (hatched!)                              |  |  #falsifier                 |
|  |                                                              |  |  #obligate-carrier          |
|  | Live lattice readout:                                        |  |                             |
|  |   AD: Compatible  |  AR: Compatible  |  XLR: Compatible      |  |                             |
|  |   (Switch II-3 to ○ above to watch XLR turn IMPOSSIBLE!)     |  |                             |
|  +--------------------------------------------------------------+  |                             |
|                                                                    |                             |
|  [!] COMMON TRAP — ERR_UNK_NEG                                     |                             |
|  Students often see an unshaded circle on a textbook chart and     |                             |
|  assume "healthy." In real families, untested means UNKNOWN.       |                             |
|                                                                    |                             |
|  Check Yourself (1 quick ungraded tap):                            |                             |
|  "Can an untested mother eliminate X-linked recessive?"            |                             |
|  [ Yes, she is unaffected ]   [ No, status is unknown ]            |                             |
+--------------------------------------------------------------------+-----------------------------+
```

### 3.3 Interactive A–Z Glossary & Inline Hover Drawer (`/learn/concepts/glossary`)

```text
+--------------------------------------------------------------------------------------------------+
| GLOSSARY A-Z   [A][B][C][D][E][F][G][H][I][J][K][L][M][N][O][P][Q][R][S][T][U][V][W][X][Y][Z]    |
| Search terms: [ "penetrance"                  ]   Filter: [All] [Epistemic] [Math] [Assay] [R1-9]|
+--------------------------------------------------------------------------------------------------+
|  P                                                                                               |
|  +--------------------------------------------------------------------------------------------+  |
|  | Penetrance (age-dependent)   [Math] [Linked: F060]                      [Open Full Guide]  |  |
|  | Beginner    : The chance that someone carrying a gene change actually shows signs by age X.|  |
|  | Mini-visual : Age 20 -> 25%   Age 40 -> 58%   Age 70 -> 86%   [Scrub age ->]               |  |
|  | Contrast    : Do NOT confuse with *expressivity* (severity, not yes/no probability).       |  |
|  +--------------------------------------------------------------------------------------------+  |
|  | Phenocopy                    [Math] [Linked: F050]                      [Open Full Guide]  |  |
|  | Beginner    : Someone showing the same trait from another cause (environment/other gene).  |  |
|  +--------------------------------------------------------------------------------------------+  |
+--------------------------------------------------------------------------------------------------+
```

### 3.4 Contextual Mini-Concept Side Drawer (Reused Across All Learn Pages)

```text
+-------------------------------------+
| CONCEPT MINI-GUIDE            [ x ] |
| Unknown vs. Absent (`R6` / `F050`)  |
+-------------------------------------+
| [Level: Beg | *Int* | Adv]          |
| ◌ Dotted hatched = no data yet.     |
| ○ Hollow ring    = tested negative. |
|                                     |
| [Mini static glyph comparison SVG]  |
|                                     |
| [Open Full Page]  [Bookmark ★]      |
| [Practice Drill: Unknown or Absent] |
+-------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Reading Column Layout */
.concept-article-shell {
  @apply max-w-[1160px] mx-auto px-4 md:px-8 py-6
         grid grid-cols-1 lg:grid-cols-[minmax(0,68ch)_290px] gap-10;
}

.concept-prose {
  @apply text-[16px] leading-[1.65] text-[var(--ink-900)] space-y-5;
}

/* Reading Level Segmented Control */
.level-segment {
  @apply inline-flex rounded-[8px] border border-[var(--line)]
         bg-[var(--brand-50)] p-0.5;
}
.level-segment button {
  @apply px-3 py-1 rounded-[6px] text-[13px] font-medium text-[var(--ink-600)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}
.level-segment button[aria-pressed="true"] {
  @apply bg-[var(--surface)] text-[var(--brand-900)] shadow-sm;
}

/* Interactive Mini-Demo Box */
.concept-demo-card {
  @apply rounded-[10px] border border-[var(--portal-accent-bright)]
         bg-[var(--portal-soft)] p-5 flex flex-col gap-4;
}

/* Common Trap Warning Callout */
.concept-trap-box {
  @apply rounded-[10px] border border-[var(--concept-trap-line)]
         border-s-4 bg-[var(--concept-trap-bg)] p-4 text-[#78350F];
}

/* Alphabet Jump Bar (RTL-safe logical props) */
.glossary-alpha-btn {
  @apply min-w-[32px] h-8 px-1.5 rounded-[6px] text-xs font-mono
         text-[var(--ink-600)] hover:bg-[var(--portal-soft)]
         focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--brand-500)];
}
.glossary-alpha-btn[data-active="true"] {
  @apply bg-[var(--portal-accent)] text-white;
}
```

### 4.1 Pondering Words (Reference Lookups)

Concepts are static-fast, cached client-side. If a dynamic concept-linked synthetic pedigree initializes, the micro-placeholder displays `"Checking the lattice"` or `"Tracing clues"`.

---

## 5. TypeScript Prop & Data Contracts

```ts
export type ReadingLevel = 'beginner' | 'intermediate' | 'advanced';

export type ConceptDomainId =
  | 'epistemic'
  | 'notation'
  | 'mendelian'
  | 'reading-pedigrees'
  | 'kinship'
  | 'penetrance'
  | 'special-mechanisms'
  | 'evidence-testing';

export interface GlossaryEntry {
  termId: string;
  slug: string;
  labelKey: string;              // i18n key e.g. "glossary.penetrance.title"
  label: string;
  domain: ConceptDomainId;
  definitions: Record<ReadingLevel, string>;
  epistemicGlyph?: 'present' | 'absent' | 'unknown' | 'conflicting' | 'inferred' | 'ghost';
  contrastWithSlug?: string;     // e.g. "expressivity"
  linkedRuleIds: string[];       // e.g. ["R6", "F050"]
  linkedErrorCodes: string[];    // e.g. ["ERR_UNK_NEG"]
  plainExample: string;
}

export interface ConceptInteractiveWidget {
  widgetType: 'epistemic_toggle' | 'parent_sex_flip' | 'penetrance_slider' | 'kinship_tracer' | 'r9_checker';
  syntheticFamilyId: string;
  initialState: Record<string, string | number | boolean>;
  caption: string;
}

export interface ConceptArticle {
  slug: string;
  title: string;
  domain: ConceptDomainId;
  estimatedReadMin: number;
  summaryByLevel: Record<ReadingLevel, string>;
  sectionsByLevel: Record<ReadingLevel, Array<{ heading: string; bodyMarkdown: string }>>;
  interactiveWidget?: ConceptInteractiveWidget;
  commonTrap?: {
    errorCode: string;
    title: string;
    explanation: string;
  };
  selfCheck?: {
    question: string;
    options: Array<{ id: string; label: string; isCorrect: boolean; feedback: string }>;
  };
  practiceLinks: {
    gymDrillId?: string;
    whatIfPresetId?: string;
    codeLabTemplateId?: string;
    quizTopicSlug?: string;
  };
  relatedSlugs: string[];
  bookmarked: boolean;
  dataBadge: 'SYNTHETIC_DATA';
}

export interface ConceptMiniDrawerProps {
  slug: string;
  defaultLevel: ReadingLevel;
  onClose: () => void;
  onBookmarkToggle: (slug: string) => void;
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Global Inline Glossary Popover & Level Persistence

- Selecting reading level (`Beginner` / `Intermediate` / `Advanced`) persists across **all** Learn concepts AND updates the default explanation depth of the **Socratic Tutor** (`/learn/tutor` dock).
- Hovering/focusing dotted-underlined glossary terms inside articles opens a lightweight preview card (`max-w-[300px]`, dismissible with `Escape`) — never hijacks clicks unless the user explicitly clicks `Open Full Guide`.
- Clicking `Check Yourself` gives instant calm feedback with **zero score penalty** and **zero hint token cost** — concepts are safe study territory.

### 6.2 Search Ranking & Fuzzy Matching

Instant client-side index searches titles, synonyms (`"skipped gen"`, `"cousin marriage"`, `"untested"`), engine rule IDs (`R1–R9`, `F050–F097`), and error codes (`ERR_UNK_NEG`). Zero-result searches surface a helpful button: `[Ask Socratic Tutor about "<query>"]`.

### 6.3 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Loading** | Crisp skeleton prose lines preserving `68ch` width + static box for interactive mini-pedigree. |
| **Empty search** | Clear message `"No concept matched '<query>'"` + suggested close tags + `[Ask Tutor]` button. |
| **Error (API fetch)** | Fallback to locally cached core glossary (epistemic vocabulary + `R1–R9` rules always bundled in app!). |
| **Offline** | Entire text Encyclopedia, A–Z glossary, and client-side interactive widgets (`epistemic_toggle`, `penetrance_slider`) work **100% offline** via Service Worker cache. |
| **Reduced motion** | Smooth scroll jumps on A–Z links become instant; popover fades disabled. |
| **RTL readiness** | All CSS uses logical properties (`border-s-4`, `ms-*`, `pe-*`, `text-start`) for future multilingual expansion. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `/` or `Ctrl+K` | Hub / Article | Focus Concept & Glossary search bar |
| `L` | Article | Cycle reading level (`Beginner → Intermediate → Advanced`) |
| `B` | Article | Toggle bookmark on current concept |
| `G` | Hub | Jump directly to Glossary A–Z view |
| `Escape` | Drawer / Popover | Dismiss inline glossary preview or mini-concept drawer and return focus |
| `ArrowUp` / `ArrowDown` | Search results | Navigate live search suggestions |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Semantic article outline:** Strict heading hierarchy (`<h1>` title → `<h2>` sections → `<h3>` sub-checks), wrapped in `<article>` with `<nav aria-label="On this page">` jump links.
2. **Reading comfort:** 16px default body, `1.65` line height, max measure `68ch`, generous paragraph spacing (`1.25em`).
3. **Interactive widget parity:** Every mini-pedigree toggle (`epistemic_toggle`, `penetrance_slider`) updates an `aria-live="polite"` readout describing the lattice shift in plain English (`"Autosomal recessive switched to Compatible"`).
4. **Epistemic glyph clarity:** Glossary icons always carry text names alongside SVG glyphs (never standalone symbols).
5. **Contrast:** Dotted glossary underline uses `#0B6B9E` (`5.9:1` on white) rather than pale cyan; highlight marker `#BAE6FD` carries `#0A2A5E` ink (`10.2:1`).

---

## 9. Backend API & Content-Service Mappings

### 9.1 Existing & New Endpoints (UX Plan §12.11)

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/registry` | Cross-links referenced engine functions (`F050`, `F051`, `F053`, `F060`) | Always read-only |
| `GET /v1/learn/concepts` | Lists domains, slugs, bookmark states, search index metadata | ETag-cached for offline SW |
| `GET /v1/learn/concepts/{slug}?level=...` | Full article JSON, interactive widget spec, trap & practice links | Also supports `?format=mini` for drawers |
| `GET /v1/learn/glossary?lang=en` | Translation-keyed A–Z glossary payload (`en`, planned `ta`/`hi`) | Bundled fallback for offline |
| `POST /v1/learn/concepts/{slug}/bookmark` | Toggles learner bookmark synced with `/learn/notebook` | Idempotent boolean state |

---

## 10. Anti-Patterns to Reject

- **Do NOT** dump unformatted textbook paragraphs without interactive mini-demos and a `"Common Trap"` box.
- **Do NOT** tie ungraded Concepts self-checks into Hint Budget deductions or calibration penalties — Concepts must feel completely safe.
- **Do NOT** omit reading-level toggles (`Beginner` / `Intermediate` / `Advanced`), forcing novices to parse clinical jargon immediately.
- **Do NOT** hardcode English strings directly inside JSX; route through translation keys for future Tamil/Hindi localization.
- **Do NOT** invent clinical management or treatment guidance inside glossary definitions.
- **Do NOT** draw `◌ unknown` without its dotted ring and diagonal hatch in miniature glossary badges.

---

## 11. Worked Interactive Widget Specification (`epistemic_toggle`)

```json
{
  "widgetType": "epistemic_toggle",
  "syntheticFamilyId": "SYN-CON-004",
  "caption": "Compare verified negative vs unknown status on II-3",
  "initialState": {
    "targetNodeId": "II-3",
    "status": "unknown"
  },
  "states": {
    "unknown": {
      "glyph": "◌",
      "lattice": { "AD": "compatible", "AR": "compatible", "XLR": "compatible" },
      "readout": "Missing data cannot rule out XLR."
    },
    "verified_absent": {
      "glyph": "○",
      "lattice": { "AD": "compatible", "AR": "compatible", "XLR": "impossible" },
      "readout": "Confirmed negative II-3 falsifies XLR under full penetrance."
    }
  }
}
```

### 11.1 Responsive Breakpoints

| Breakpoint | Width | Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | Reading column `68ch` + sticky right `290px` TOC & Practice Bridge rail |
| **Tablet** | `768px–1279px` | Full-width prose + collapsible `"On this page"` bar above article |
| **Mobile** | `< 768px` | Single column, horizontal-scroll A–Z index chips (`44px` tall), stacked Practice Bridge cards |

---

## 12. Component Acceptance Checklist (QA / E2E)

- [ ] Switching Reading Level updates prose immediately AND persists to learner preferences (shared with Socratic Tutor).
- [ ] Searching `"ERR_UNK_NEG"`, `"R6"`, or `"skipped"` resolves to exact concept/glossary cards in `< 100 ms`.
- [ ] Interactive mini-pedigree toggle updates `aria-live` readout and clearly distinguishes `◌` (hatched) from `○`.
- [ ] Self-check widget never deducts hint tokens or writes to Calibration Curve metrics.
- [ ] Inline glossary tooltips close cleanly on `Escape` and never steal focus from article reading flow.
- [ ] Bookmark action syncs seamlessly with `/learn/notebook` Bookmarks tab.
- [ ] Core epistemic & `R1–R9` glossary entries remain readable offline via bundled fallback.
- [ ] RTL spot-check (`dir="rtl"`) preserves border accents and spacing cleanly via logical CSS properties.

---

*Cross-references:* [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) · [13_pedigree_builder_and_live_r1_r9_linter.md](./13_pedigree_builder_and_live_r1_r9_linter.md) · [14_quiz_review_and_spaced_repetition.md](./14_quiz_review_and_spaced_repetition.md) · [17_socratic_tutor_chat_and_hint_ladder.md](./17_socratic_tutor_chat_and_hint_ladder.md)
