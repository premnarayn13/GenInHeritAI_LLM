# 01 — Design Tokens and Research Theme (`GenInherit Research`)

```text
====================================================================================================
 DOCUMENT  : 01_design_tokens_and_research_theme.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTE     : Global design layer (applies to /research/* and /login?portal=research)
 DENSITY   : Compact default (14px base body, 28-32px dense table rows, 4px grid)
 ACCENT    : Indigo-blue hue shift within the locked blue-white GenInherit family
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Visual Architecture and Brand Alignment

GenInherit Research shares the calm, clinical-grade blue-white structural foundation of **GenInherit Care** and **GenInherit Learn**, while shifting interactive accents toward indigo-blue so researchers can tell at a glance which portal—and therefore which data-rights boundary—they occupy. No individual identity is ever foregrounded; visual weight is reserved for **aggregates, statistical intervals, privacy states, reproducibility hashes, and epistemic status**.

```text
+--------------------------------------------------------------------------------------------------+
| PORTAL HUE SHIFT WITHIN THE LOCKED BLUE-WHITE FAMILY                                             |
|                                                                                                  |
|  Care (Clinical)       Learn (Student)       Research (Observatory)                              |
|  #1252B8 [===]         #0284C7 [===]         #2D3A8C / #4F46E5 [===]                             |
|  Soft: #F2F7FE         Soft: #E0F2FE         Soft: #EEF0FC                                       |
|  "Case Room"           "Pedigree Dojo"       "Cohort Observatory"                                |
|                                                                                                  |
|  SHARED ANCHORS ACROSS ALL PORTALS:                                                              |
|  Surface #FFFFFF | Tint #F2F7FE | Hairline #DCE5F1 | Ink #0F1B2D / #4A5A70 / #7A8798             |
|  Brand-900 #0A2A5E | Brand-700 #1252B8 | Brand-500 #2F7BEA | Brand-200 #C9DEFB                   |
|  Status OK #0D9488 | Status Warn #D97706 | Status Danger #DC2626                                 |
+--------------------------------------------------------------------------------------------------+
```

### 1.1 Design Principles for the Observatory
1. **Paper-like precision, zero decorative chrome.** Use 1-px `#DCE5F1` hairlines instead of drop shadows; reserve elevation exclusively for popovers, modals, command palettes, and sticky overlays.
2. **Tabular stability everywhere.** Every count, p-value, FDR q-value, hazard ratio, confidence bound, hash prefix, and cell coordinate renders with `font-variant-numeric: tabular-nums`.
3. **Privacy is color + geometry + label.** Small-cell suppression (`k < 5`) and complementary suppression never rely solely on faint grey text; they combine a subtle diagonal hatch, a crisp indigo-slate border, explicit `<5` text, and an accessible tooltip.
4. **Epistemic discipline first.** Unknown (`◌`) is visually unmistakable from Verified absent (`○`) across tables, heatmaps, chart legends, and filter chips.
5. **Exploratory vs. Pre-Registered separation.** Exploratory outputs always carry a warm-amber dashed accent token; pre-registered/locked analyses carry a sealed teal/indigo solid badge.

---

## 2. Locked Color Token Matrix

### 2.1 Core, Portal, Surface, and Status Tokens

| CSS Custom Property | Hex | Role in Research UI | Contrast vs `#FFFFFF` | Contrast vs `#F2F7FE` |
| :--- | :--- | :--- | :--- | :--- |
| `--brand-900` | `#0A2A5E` | Page titles, hero numbers, table headers on tint | `14.12:1` (AAA) | `13.10:1` (AAA) |
| `--brand-700` | `#1252B8` | Shared primary action reference, verified glyph core | `7.19:1` (AAA) | `6.67:1` (AA) |
| `--brand-500` | `#2F7BEA` | Links, chart primary series, focus indicator base | `4.14:1` (UI/Large) | `3.84:1` (UI) |
| `--brand-200` | `#C9DEFB` | Selected table rows, soft hover fills, chip borders | `1.34:1` (tint) | `1.24:1` (tint) |
| `--brand-50` | `#F2F7FE` | App canvas tint, chart backdrop strip, zebra header | `1.08:1` (surface) | `1.00:1` |
| `--surface` | `#FFFFFF` | Cards, panels, drawers, inputs, chart plot area | `1.00:1` | `1.08:1` |
| `--ink-900` | `#0F1B2D` | Primary body copy, axis titles, numeric cells | `17.34:1` (AAA) | `16.09:1` (AAA) |
| `--ink-600` | `#4A5A70` | Secondary labels, captions, metadata, axis ticks | `6.94:1` (AA+) | `6.44:1` (AA) |
| `--ink-400` | `#7A8798` | Placeholders, disabled chrome, minor grid notes | `3.67:1` (Large/Icon) | `3.40:1` (Large/Icon) |
| `--line` | `#DCE5F1` | 1-px card hairlines, row dividers, plot frames | `1.25:1` (border) | `1.16:1` (border) |
| `--status-ok` | `#0D9488` | Privacy green, hash verified, pre-reg locked | `3.74:1` (UI/Badge) | `3.47:1` (UI) |
| `--status-warn` | `#D97706` | Privacy amber, exploratory tag, stale dataset alert | `3.19:1` (UI/Border) | `2.96:1` (UI) |
| `--status-danger` | `#DC2626` | Differencing blocked, privacy red, failed run | `4.83:1` (AA) | `4.48:1` (Large/UI) |
| `--portal-accent` | `#2D3A8C` | Primary Research CTA, active nav bar, lock badge | `9.82:1` (AAA) | `9.11:1` (AAA) |
| `--portal-accent-bright` | `#4F46E5` | Focus ring, active chart highlight, SSE pulse | `6.29:1` (AA+) | `5.84:1` (AA) |
| `--portal-soft` | `#EEF0FC` | Active nav bg, Research pill fill, selected cohort | `1.12:1` (tint) | `1.04:1` |

> **Accessibility Contrast Note:** Whenever `--status-ok`, `--status-warn`, or `--brand-500` is used behind small body text (`12px–14px`), pair text with darker text tokens (`#0F5E57` for ok text on `#F0FDFA`, `#92400E` for warn text on `#FFFBEB`, `#1E3A8A` or `--portal-accent` for links on `#EEF0FC`). Never put `#D97706` or `#0D9488` as small paragraph text directly on `#FFFFFF`.

### 2.2 Epistemic Vocabulary Tokens

| Epistemic State | Glyph | Fill / Pattern | Token Pair | Usage Rule |
| :--- | :---: | :--- | :--- | :--- |
| Verified present | `●` | Solid blue circle | `#1252B8` fill, no border | Directly assayed and confirmed positive |
| Verified absent | `○` | Hollow white circle with crisp blue ring | `#FFFFFF` fill, `2px solid #1252B8` | Assayed within scope and confirmed negative |
| Unknown | `◌` | Dotted ring + **45° grey-blue diagonal hatch** | `#EEF2F7` + `#7A8798` hatch, `1.5px dotted #64748B` | **NEVER drawn like absent.** Untested or out-of-assay |
| Conflicting | `◐` | Split circle + **amber zigzag ring** | `#FEF3C7` / `#D97706` split, zigzag `#B45309` | Discordant lab/source assertions unresolved |
| Inferred | `◐` | Half-filled vertical gradient + probability bar | `linear-gradient(90deg, #2F7BEA 50%, #FFFFFF 50%)` | Posterior from engine; requires `ConfidenceBand` |
| Ghost | `⬚` | Dashed faded ring | `#F8FAFC` fill, `1.5px dashed #94A3B8`, `opacity: 0.72` | Unverified anecdote / low-tier pedigree mention |

```text
VISUAL DIFFERENCE CHECK (MANDATORY — NEVER COLLAPSE UNKNOWN INTO ABSENT)

  Verified present    Verified absent     Unknown            Conflicting        Inferred           Ghost
     (#######)           (       )         (/// ///)          (##/   )          (###   )           - - - -
    (########)          (         )       (/// /// /)        (##/  ~ )         (###     )         |       |
     (#######)           (       )         ( /// ///)         (##/   )          (###   )           - - - -
       ● Blue              ○ Ring         ◌ Hatched+Dot      ◐ Amber Zigzag     Gradient+Bar      ⬚ Dashed
```

### 2.3 Quantitative Chart Series Palette (Colorblind-Safe Okabe-Derived Blue-Indigo Ramp)
Charts in Explore Studio, Pattern Observatory, and Model Lab use a strictly ordered palette validated for deuteranopia and protanopia, paired with distinct dash patterns or marker shapes (`●`, `■`, `▲`, `◆`).

| Series Slot | Hex | Shape | Dash Pattern | Semantic Assignment |
| :--- | :--- | :---: | :--- | :--- |
| Series 1 (Primary) | `#2D3A8C` | `●` | Solid | Active cohort / primary estimator |
| Series 2 (Compare) | `#2F7BEA` | `■` | Solid | Reference cohort / secondary rung |
| Series 3 (Accent) | `#4F46E5` | `▲` | `6 3` | Sensitivity sweep / counterfactual |
| Series 4 (Teal) | `#0D9488` | `◆` | `2 3` | Pre-registered baseline / target |
| Series 5 (Amber) | `#D97706` | `✕` | `8 3 2 3` | Exploratory flag / warning threshold |
| Series 6 (Slate) | `#64748B` | `○` | `4 4` | Population prior / null expectation |
| CI Band Fill | `rgba(45, 58, 140, 0.14)` | — | Soft edge | 95% bootstrap or Wilson confidence band |
| Suppressed Bin | Hatch `#CBD5E1` on `#F8FAFC` | — | `1px dashed #64748B` | Cells with `k < 5` or complementary mask |

### 2.4 Suppression & Governance Semantic Tokens

```css
/* Suppressed cell hatch (k < 5 primary) */
--suppression-primary-bg: repeating-linear-gradient(
  -45deg,
  #F1F5F9,
  #F1F5F9 4px,
  #DCE5F1 4px,
  #DCE5F1 6px
);
--suppression-primary-border: 1px dashed #64748B;

/* Complementary suppression hatch (defeats subtraction from total) */
--suppression-comp-bg: repeating-linear-gradient(
  45deg,
  #EEF0FC,
  #EEF0FC 4px,
  #D4DAF5 4px,
  #D4DAF5 6px
);
--suppression-comp-border: 1px dotted #4F46E5;

/* Unknown epistemic hatch (distinct finer 3px pitch, cooler slate) */
--epistemic-unknown-hatch: repeating-linear-gradient(
  -45deg,
  #F8FAFC,
  #F8FAFC 3px,
  #C6D1E0 3px,
  #C6D1E0 4.5px
);
```

---

## 3. Exact CSS Custom Properties (`tokens.research.css`)

```css
:root,
[data-portal="research"] {
  /* Core Locked Palette */
  --brand-900: #0A2A5E;
  --brand-700: #1252B8;
  --brand-500: #2F7BEA;
  --brand-200: #C9DEFB;
  --brand-50: #F2F7FE;
  --surface: #FFFFFF;
  --ink-900: #0F1B2D;
  --ink-600: #4A5A70;
  --ink-400: #7A8798;
  --line: #DCE5F1;

  /* Status */
  --status-ok: #0D9488;
  --status-ok-soft: #F0FDFA;
  --status-ok-ink: #0F5E57;
  --status-warn: #D97706;
  --status-warn-soft: #FFFBEB;
  --status-warn-ink: #92400E;
  --status-danger: #DC2626;
  --status-danger-soft: #FEF2F2;
  --status-danger-ink: #991B1B;

  /* Research Portal Hue Shift */
  --portal-accent: #2D3A8C;
  --portal-accent-bright: #4F46E5;
  --portal-soft: #EEF0FC;
  --portal-accent-hover: #232E70;
  --portal-accent-pressed: #1B245A;
  --portal-border-active: #A5B4FC;

  /* Typography */
  --font-sans: "Inter", "IBM Plex Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;

  /* Scale (strictly 12 / 14 / 16 / 20 / 24 / 32) */
  --text-xs: 0.75rem;   /* 12px */
  --text-sm: 0.875rem;  /* 14px — Research compact default body */
  --text-base: 1rem;    /* 16px */
  --text-lg: 1.25rem;   /* 20px */
  --text-xl: 1.5rem;    /* 24px */
  --text-2xl: 2rem;     /* 32px */

  /* Leading */
  --leading-tight: 1.25;
  --leading-snug: 1.375;
  --leading-normal: 1.5;

  /* Shape & Hairline Elevation */
  --radius-card: 10px;
  --radius-control: 8px;
  --radius-pill: 9999px;
  --radius-cell: 4px;
  --border-hairline: 1px solid var(--line);
  --shadow-none: none;
  --shadow-overlay: 0 8px 24px rgba(10, 42, 94, 0.10), 0 1px 3px rgba(10, 42, 94, 0.06);
  --shadow-modal: 0 16px 40px rgba(10, 42, 94, 0.16), 0 2px 6px rgba(10, 42, 94, 0.08);

  /* Focus Ring (WCAG 2.2 AA Focus Appearance >= 2px perimeter, >= 3:1 contrast) */
  --focus-ring: 0 0 0 2px #FFFFFF, 0 0 0 4px var(--portal-accent-bright);

  /* Spacing & Shell Layout */
  --space-unit: 4px;
  --topbar-height: 52px;
  --versionbar-height: 36px;
  --sidebar-width: 236px;
  --sidebar-collapsed: 56px;
  --drawer-width: 360px;
  --dock-collapsed-height: 44px;

  /* Density Tokens (Research defaults to compact) */
  --row-height: 32px;
  --cell-pad-y: 6px;
  --cell-pad-x: 10px;
  --card-pad: 16px;
  --control-height: 32px;

  /* Motion */
  --ease-standard: cubic-bezier(0.2, 0.0, 0.0, 1.0);
  --dur-fast: 120ms;
  --dur-base: 160ms;
  --dur-slow: 200ms;
}

[data-portal="research"][data-density="comfortable"] {
  --row-height: 40px;
  --cell-pad-y: 10px;
  --cell-pad-x: 14px;
  --card-pad: 20px;
  --control-height: 38px;
}

@media (prefers-reduced-motion: reduce) {
  :root,
  [data-portal="research"] {
    --dur-fast: 0ms;
    --dur-base: 0ms;
    --dur-slow: 0ms;
  }
  .gi-motion-pulse,
  .gi-shimmer {
    animation: none !important;
  }
}

.gi-num {
  font-variant-numeric: tabular-nums lining-nums;
  font-feature-settings: "tnum" 1, "lnum" 1;
}

.gi-mono {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
}

.gi-focus:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}
```

---

## 4. Tailwind CSS v4 Theme Extension (`@theme`)

```css
@import "tailwindcss";

@theme {
  /* Core brand */
  --color-brand-900: #0A2A5E;
  --color-brand-700: #1252B8;
  --color-brand-500: #2F7BEA;
  --color-brand-200: #C9DEFB;
  --color-brand-50: #F2F7FE;

  /* Neutrals */
  --color-surface: #FFFFFF;
  --color-ink-900: #0F1B2D;
  --color-ink-600: #4A5A70;
  --color-ink-400: #7A8798;
  --color-line: #DCE5F1;

  /* Status */
  --color-status-ok: #0D9488;
  --color-status-warn: #D97706;
  --color-status-danger: #DC2626;

  /* Research Accent */
  --color-portal-accent: #2D3A8C;
  --color-portal-bright: #4F46E5;
  --color-portal-soft: #EEF0FC;

  /* Fonts */
  --font-sans: "Inter", "IBM Plex Sans", system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, monospace;

  /* Type scale */
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.25rem;
  --text-xl: 1.5rem;
  --text-2xl: 2rem;

  /* Radii */
  --radius-card: 10px;
  --radius-control: 8px;
  --radius-cell: 4px;

  /* Transitions */
  --transition-duration-gi: 160ms;
}
```

### 4.1 Utility Composition Recipes

| Pattern | Tailwind Class Stack | Notes |
| :--- | :--- | :--- |
| Observatory Card | `bg-surface border border-line rounded-[10px] p-4` | Zero drop shadow; crisp hairline |
| Primary Research Button | `bg-portal-accent hover:bg-[#232E70] text-white text-sm font-medium h-8 px-3 rounded-[8px] focus-visible:ring-2 focus-visible:ring-portal-bright focus-visible:ring-offset-2` | Used for Run plan, Lock, Export |
| Secondary Ghost Button | `bg-surface hover:bg-portal-soft text-portal-accent border border-line text-sm font-medium h-8 px-3 rounded-[8px]` | Used for Filters, Recipe toggle |
| Metric Stat Cell | `font-sans text-[24px] leading-tight font-semibold text-brand-900 tabular-nums` | Always paired with CI or `<5` |
| SHA-256 / Snapshot Chip | `font-mono text-[12px] bg-brand-50 text-ink-600 border border-line rounded px-1.5 py-0.5 tabular-nums` | Truncate to 8 chars, copy full |
| Exploratory Tag | `text-[12px] font-medium text-[#92400E] bg-[#FFFBEB] border border-dashed border-status-warn rounded-full px-2 py-0.5` | Always dashed border |
| Pre-Reg Lock Pill | `text-[12px] font-medium text-portal-accent bg-portal-soft border border-[#A5B4FC] rounded-full px-2 py-0.5` | Solid border + padlock icon |

---

## 5. TypeScript Token & Theme Contracts

```ts
export type PortalId = "care" | "learn" | "research";
export type DensityMode = "compact" | "comfortable";
export type EpistemicState =
  | "VERIFIED_PRESENT"
  | "VERIFIED_ABSENT"
  | "UNKNOWN"
  | "CONFLICTING"
  | "INFERRED"
  | "GHOST";

export type PrivacyLevel = "SAFE" | "CAUTION" | "BLOCKED";
export type AnalysisIntentTag = "EXPLORATORY" | "PRE_REGISTERED" | "DEVIATION";

export interface ResearchThemeTokens {
  portal: "research";
  density: DensityMode;
  reducedMotion: boolean;
  locale: "en" | "ta" | "hi";
  dir: "ltr" | "rtl";
  palette: {
    brand900: "#0A2A5E";
    brand700: "#1252B8";
    brand500: "#2F7BEA";
    brand200: "#C9DEFB";
    brand50: "#F2F7FE";
    surface: "#FFFFFF";
    ink900: "#0F1B2D";
    ink600: "#4A5A70";
    ink400: "#7A8798";
    line: "#DCE5F1";
    statusOk: "#0D9488";
    statusWarn: "#D97706";
    statusDanger: "#DC2626";
    portalAccent: "#2D3A8C";
    portalAccentBright: "#4F46E5";
    portalSoft: "#EEF0FC";
  };
}

export interface EpistemicGlyphSpec {
  state: EpistemicState;
  symbol: "●" | "○" | "◌" | "◐" | "⬚";
  shortLabel: string;
  ariaLabel: string;
  patternId: "none" | "hatch-unknown" | "zigzag-amber" | "gradient-inferred" | "dash-ghost";
  colorHex: string;
}

export const EPISTEMIC_SPECS: Record<EpistemicState, EpistemicGlyphSpec> = {
  VERIFIED_PRESENT: {
    state: "VERIFIED_PRESENT",
    symbol: "●",
    shortLabel: "Present",
    ariaLabel: "Verified present in assayed record",
    patternId: "none",
    colorHex: "#1252B8",
  },
  VERIFIED_ABSENT: {
    state: "VERIFIED_ABSENT",
    symbol: "○",
    shortLabel: "Absent",
    ariaLabel: "Verified absent within assay scope",
    patternId: "none",
    colorHex: "#1252B8",
  },
  UNKNOWN: {
    state: "UNKNOWN",
    symbol: "◌",
    shortLabel: "Unknown",
    ariaLabel: "Unknown or untested — distinct from verified absent",
    patternId: "hatch-unknown",
    colorHex: "#64748B",
  },
  CONFLICTING: {
    state: "CONFLICTING",
    symbol: "◐",
    shortLabel: "Conflict",
    ariaLabel: "Conflicting assertions across sources",
    patternId: "zigzag-amber",
    colorHex: "#D97706",
  },
  INFERRED: {
    state: "INFERRED",
    symbol: "◐",
    shortLabel: "Inferred",
    ariaLabel: "Model or engine inferred probability",
    patternId: "gradient-inferred",
    colorHex: "#2F7BEA",
  },
  GHOST: {
    state: "GHOST",
    symbol: "⬚",
    shortLabel: "Ghost",
    ariaLabel: "Unverified anecdotal mention",
    patternId: "dash-ghost",
    colorHex: "#94A3B8",
  },
};

export interface TypographyScaleToken {
  token: "--text-xs" | "--text-sm" | "--text-base" | "--text-lg" | "--text-xl" | "--text-2xl";
  px: 12 | 14 | 16 | 20 | 24 | 32;
  usage: string;
}
```

---

## 6. Typography Scale & Usage Hierarchy

| Step | Size | Line Height | Weight | Font Family | Research Usage |
| :--- | :---: | :---: | :---: | :--- | :--- |
| Display / Hero Metric | `32px` | `40px` (`1.25`) | `600` | Inter + `tabular-nums` | Primary cohort N (if `>=5`), headline OR/HR |
| Page Title | `24px` | `32px` (`1.33`) | `600` | Inter | Top-of-page heading (`Cohort Builder`, `Explore`) |
| Section Heading | `20px` | `28px` (`1.40`) | `600` | Inter | Card group headers, ChartFrame main titles |
| Subheading / Modal | `16px` | `24px` (`1.50`) | `600` | Inter | Datasheet section labels, drawer titles |
| **Compact Body (Default)** | **`14px`** | **`21px` (`1.50`)** | **`400 / 500`** | **Inter** | **All prose, tables, controls, filter chips** |
| Micro / Mono Metadata | `12px` | `18px` (`1.50`) | `400 / 500` | Inter / JetBrains Mono | SHA hashes, `k<5` notes, axis ticks, licence pills |

### 6.1 Print & Journal-Ready Export Tokens
When exporting figures or tables to PDF/SVG via **Reports & Exports** (`/research/reports`):
- Background locks strictly to `#FFFFFF` (even if a screen tint is active).
- Minimum font size in exported vector SVGs is `9pt` equivalent for axis labels and `8pt` for tick labels.
- Hatch patterns (`hatch-unknown`, `suppression-primary`) embed as inline `<defs><pattern>` inside the exported SVG so external journals render them faithfully without external CSS.
- Footer strip always embeds: dataset version, knowledge snapshot IDs, `plan_hash`, seed, `min_cell_k=5`, licence badge, and generation timestamp (ISO-8601 UTC).

---

## 7. Interaction Flows & Density Switching

```text
User opens Settings (/research/settings) OR presses Ctrl+Shift+D
        |
        v
Toggle Density: [ Compact (14px / 32px rows) ]  <-->  [ Comfortable (14px / 40px rows) ]
        |
        +--> Sets document.documentElement.dataset.density
        +--> Persists in user prefs via PUT /research/preferences (NEW) + localStorage fallback
        +--> Charts keep height stable; data tables & filter toolbars smoothly adjust (160ms ease)
        +--> Focus & scroll position preserved via anchored row key
```

### 7.1 RTL & Internationalization (English, Tamil, Hindi Planned)
- Use logical CSS properties everywhere (`margin-inline-start`, `padding-inline-end`, `border-inline-start`, `text-align: start`) so Tamil/Hindi and future RTL scripts never break layout.
- Epistemic glyphs (`● ○ ◌ ◐ ⬚`), numeric intervals `[1.12, 2.48]`, `<5` suppression markers, and HGVS/gene strings (`BRCA1:c.68_69del`) always wrap in `<bdi dir="ltr">`.
- Keep all copy in translation keys (`research.tokens.*`, `research.privacy.*`).

---

## 8. States: Loading, Empty, Error, Offline, Reduced Motion

| State | Visual & Token Behavior |
| :--- | :--- |
| **Theme Hydration Loading** | Inline `<script>` reads `data-density` before first paint to prevent flash of comfortable-to-compact jump. |
| **High-Contrast Forced Colors** | `@media (forced-colors: active)` switches hatches to system `CanvasText` stroke patterns and enforces `2px solid Highlight` focus outlines. |
| **Reduced Motion** | `@media (prefers-reduced-motion: reduce)` sets `--dur-fast/base/slow` to `0ms`, halts SSE pulse rings, replaces sweeping shimmer with static `#EEF2F7` fill. |
| **Offline Mode** | Top bar shifts hairline to `--status-warn`; cached read-only tokens remain active; live mutation controls drop to `opacity: 0.6` with tooltip. |
| **Error Banner Token** | `bg-[#FEF2F2] border border-[#FECACA] text-[#991B1B]`, monospaced `request_id` chip, primary retry control. |

---

## 9. Keyboard Shortcuts (Global Design Layer)

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `Ctrl+Shift+D` | Toggle Compact / Comfortable density | Global `/research/*` |
| `Ctrl+K` | Open Command Palette | Global |
| `Ctrl+/` | Toggle Research Copilot Assistant Dock | Global |
| `Tab` / `Shift+Tab` | Navigate focusable elements with `#4F46E5` ring | Global |
| `Esc` | Close active popover, drawer, or modal and return focus | Global |

---

## 10. Backend API & Token Configuration Mappings

| Concern | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| User identity & role (`RESEARCHER`) | `GET /me` (`MeResponse`: `user_id`, `role`, `cohort_scopes`, `feature_flags`) | Existing (`app/api/routers/auth.py`) |
| Role-filtered function registry | `GET /registry` (`RegistryEntryOut`: `id`, `name`, `op`, `trace_title`) | Existing (`app/api/routers/auth.py`) |
| Pooling & `min_cell_k` constant | `DEFAULT_MIN_CELL = 5` (`PooledTable` / `PooledBin`) | Existing (`app/viz/pooling.py`) |
| Theme / density preference persistence | `GET / PUT /research/preferences` (`density`, `locale`, `chart_export_preset`) | **NEW** research-service endpoint |
| Journal SVG/PDF export style presets | `GET /research/export-presets` | **NEW** research-service endpoint |

---

## 11. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Violates GenInherit Research Ideology | Required Alternative |
| :--- | :--- | :--- |
| Using `○` or blank space for Unknown data | Causes researchers to confuse missing ascertainment with verified negative genotype | Always render `◌` with diagonal hatch `#C6D1E0` |
| Relying on red/green alone for Privacy Meter or status | Fails WCAG 2.2 AA for ~8% male deuteranopia users | Pair color with icon (`ShieldCheck`, `AlertTriangle`, `Ban`) + explicit text label |
| Applying Care's `#1252B8` as primary Research button fill | Blurs portal identity; user may forget they are in aggregate-only mode | Use `--portal-accent: #2D3A8C` for Research CTAs and active navigation |
| Heavy drop shadows on KPI cards | Creates visual noise around dense tabular data | Use 1-px `#DCE5F1` hairlines; shadows for overlays only |
| Rendering bare integers without `tabular-nums` | Columns jitter during live filtering or SSE updates | Apply `.gi-num` on every numeric cell, count, and timestamp |
| Styling exploratory findings identically to pre-registered runs | Encourages silent HARKing and accidental p-hacking | Amber dashed `--status-warn` badge for exploratory; solid `#2D3A8C` lock for pre-registered |
| Using light `#7A8798` for essential body text | Fails 4.5:1 AA contrast (`3.67:1`) | Reserve `--ink-400` for placeholders/decorative ticks; use `--ink-600` (`6.94:1`) or `--ink-900` (`17.34:1`) |
| Animating chart bars/lines when `prefers-reduced-motion` is set | Can induce vestibular discomfort and slow rapid inspection | Immediately snap to final geometry when reduced motion is active |

---

## 12. QA Acceptance Checklist
- [ ] All 16 core/portal hex tokens verified verbatim against `tokens.research.css`.
- [ ] Automated axe-core scan passes WCAG 2.2 AA contrast (`>= 4.5:1` text, `>= 3:1` UI borders/focus rings).
- [ ] Epistemic hatch pattern distinguishes `UNKNOWN` from `VERIFIED_ABSENT` even in grayscale print preview.
- [ ] Complementary suppression hatch visibly differs from primary `k < 5` suppression hatch.
- [ ] Compact (`14px` / `32px` rows) renders cleanly at `1280x720`, `1440x900`, and `1920x1080` without horizontal clipping.
- [ ] Zero raw shadow tokens on static cards; focus ring `#4F46E5` visible on every interactive element.
- [ ] RTL smoke check confirms logical margins and `<bdi dir="ltr">` wrapping on HGVS strings and `<5` badges.
- [ ] `prefers-reduced-motion: reduce` verified to halt all animations and set durations to `0ms`.
