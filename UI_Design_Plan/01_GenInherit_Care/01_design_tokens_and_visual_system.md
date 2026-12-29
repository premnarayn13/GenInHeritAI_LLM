# 01 — Design Tokens & Visual System (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode default; `PATIENT_MEDIATED` Family mode tokens included)
> **Scope**: Canonical design tokens, color architecture, typography, bento grid geometry, elevation, glassmorphism, motion physics, density modes, CSS custom properties, Tailwind v4 `@theme` configuration, TypeScript token contracts, accessibility contrast matrices, and anti-patterns.
> **Ideology**: *"Every statement shows how sure we are, and why."*
> **Backend anchor**: Phase-3 FastAPI (`105` functions `F001–F105`, `12` intents, `48` role×intent plans, `P01–P16` detectors, `6` ingestion parsers + `R1–R9` validators, FHIR R4 export, RS256 JWT + MFA, RFC 9457 errors, persist-first SSE).

---

## 1. Visual Architecture & Design Principles

GenInherit Care is built as a **calm, clinical-grade blue-and-white workspace**—think modern diagnostic cockpit crossed with an editorial Swiss monograph. Extraordinary visual polish comes from restraint, optical alignment, crisp `1px` hairlines, tabular numerals, bento density rhythm, and selective glassmorphic overlays—never neon gradients or heavy drop shadows.

### 1.1 Five Non-Negotiable Visual Laws

| # | Law | Practical Rule | Clinical Rationale |
| :-: | :--- | :--- | :--- |
| 1 | **Calm by default, vivid by meaning** | ≥ 88% of viewport pixels are `surface` (`#FFFFFF`) or `brand-50` (`#F2F7FE`). High-saturation blue/amber/red appear only on active controls, epistemic markers, and alerts. | Reduces cognitive fatigue during 6–8 hour genetic counselling clinic blocks. |
| 2 | **Hairlines over shadows** | Structural separation uses `1px solid var(--line)` (`#DCE5F1`). Drop shadows exist *exclusively* on floating overlays (popovers, command palette, drawers, modals, toasts). | Keeps dense multi-panel workspaces (Pedigree Studio + Drawer + Assistant) razor sharp. |
| 3 | **Never color alone** | Every epistemic state pairs color + geometric glyph + fill/hatch pattern + text label. Every status alert pairs color + icon + text prefix. | Protects CVD users (~8% of male clinicians) and survives monochrome PDF printing. |
| 4 | **Numbers align optically** | Every posterior, recurrence interval, age, count, HGVS coordinate, timestamp, elapsed timer, and ledger version sets `font-variant-numeric: tabular-nums lining-nums`. | Prevents jitter during SSE live updates and makes column comparison instant. |
| 5 | **Motion explains state** | Transitions last `120–200ms` with `cubic-bezier(0.2, 0.8, 0.2, 1)`. Spring physics govern drawers only. Full `prefers-reduced-motion: reduce` parity disables spatial travel and shimmer sweeps. | Respects vestibular comfort while preserving clear cause-and-effect feedback. |

### 1.2 Surface Layer Stack Diagram

```text
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 600: TOAST / SYSTEM BANNER (Degraded Mode, Session Lock, Offline Retry)                  |
|   bg: rgba(255,255,255,0.92) + backdrop-filter: blur(16px) | shadow: var(--shadow-overlay-lg)     |
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 500: COMMAND PALETTE (Ctrl+K) & CRITICAL MODALS (Release Confirm, Rollback, MFA)          |
|   scrim: rgba(10,42,94,0.28) + backdrop-filter: blur(4px) | radius: 14px | border: brand-200      |
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 400: GLASSMORPHIC POPOVERS (ProvenancePopover, EvidenceChip preview, Notification Tray)   |
|   bg: rgba(255,255,255,0.88) + backdrop-filter: blur(14px) saturate(150%) | shadow: var(--shadow-md)|
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 300: SPRING DRAWERS (Context Drawer, Tune What-If Drawer, Assistant Side Panel)           |
|   bg: #FFFFFF | left-border: 1px solid #DCE5F1 | shadow: var(--shadow-drawer)                     |
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 100: STICKY CHROME (Top Bar 56px, Sidebar 248px / 64px, Version Scrubber Dock)            |
|   bg: rgba(255,255,255,0.85) + backdrop-filter: blur(12px) | border-bottom: 1px solid #DCE5F1     |
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 10:  BENTO CARDS & TABLES (surface #FFFFFF on brand-50 #F2F7FE canvas)                    |
|   shadow: none | border: 1px solid #DCE5F1 | radius: 10px (hover border: #C9DEFB)                 |
+---------------------------------------------------------------------------------------------------+
| Z-INDEX 0:   APP CANVAS (brand-50 #F2F7FE with optional 0.025 opacity clinical dot-grid in Studio)|
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Locked Color Token System

### 2.1 Core Brand, Portal, Neutral & Status Tokens

These exact hex values are **locked across all Care specifications** and must never be improvised in feature stylesheets.

| Token | Hex | RGB | Primary Role | Contrast vs `#FFFFFF` | Contrast vs `#F2F7FE` |
| :--- | :--- | :--- | :--- | :-: | :-: |
| `--brand-900` | `#0A2A5E` | `10, 42, 94` | Headings on tint, modal scrim base, high-authority accents, table headers | `13.42:1` (AAA) | `12.51:1` (AAA) |
| `--brand-700` | `#1252B8` | `18, 82, 184` | Primary buttons, active nav rail, verified-present glyph, primary CTA | `6.87:1` (AA+) | `6.40:1` (AA+) |
| `--brand-500` | `#2F7BEA` | `47, 123, 234` | Links, focus rings, interactive hover borders, inferred gradient start, charts | `4.14:1` (AA-lg/UI) | `3.86:1` (UI) |
| `--brand-200` | `#C9DEFB` | `201, 222, 251` | Selected table rows, active card borders, chip outlines, subtle glow ring | `1.34:1` (bg only) | `1.25:1` (bg only) |
| `--brand-50` | `#F2F7FE` | `242, 247, 254` | App canvas background, bento well tint, subtle header strips, code block fill | `1.07:1` (bg only) | `1.00:1` |
| `--surface` | `#FFFFFF` | `255, 255, 255` | Cards, panels, inputs, tables, drawers, pedigree canvas base | `1.00:1` | `1.07:1` |
| `--ink-900` | `#0F1B2D` | `15, 27, 45` | Primary body copy, titles, data values, clinical facts | `17.21:1` (AAA) | `16.04:1` (AAA) |
| `--ink-600` | `#4A5A70` | `74, 90, 112` | Secondary labels, captions, table sub-rows, metadata timestamps | `6.83:1` (AA+) | `6.37:1` (AA+) |
| `--ink-400` | `#7A8798` | `122, 135, 152` | Placeholders, disabled chrome, decorative icons (*never primary clinical text*) | `3.64:1` (UI/lg) | `3.39:1` (UI only) |
| `--line` | `#DCE5F1` | `220, 229, 241` | `1px` hairline borders, row dividers, card edges, panel splitters | `1.26:1` (border) | `1.18:1` (border) |
| `--status-ok` | `#0D9488` | `13, 148, 136` | System healthy, admissibility passed, hash-chain verified, completed step | `3.74:1` (UI/lg) | `3.48:1` (UI) |
| `--status-warn` | `#D97706` | `217, 119, 6` | Stale insights, degraded mode, conflicting report, session lock warning | `3.19:1` (UI/lg) | `2.97:1` (UI) |
| `--status-danger` | `#DC2626` | `220, 38, 38` | Critical error, Mendelian violation, rejected ingestion, destructive action | `4.83:1` (AA) | `4.50:1` (AA) |

> **Text-on-status pairing rule**: Because `--status-ok` (`3.74:1`) and `--status-warn` (`3.19:1`) sit below `4.5:1` for small `12–14px` text on white, pair their icon/dot with darkened ink tokens for body text (`#0F766E` for ok-text `5.47:1`, `#92400E` for warn-text `7.01:1`, `#991B1B` for danger-text `7.93:1`) inside tinted pills (`rgba(..., 0.08)`). Keep raw `#0D9488`, `#D97706`, `#DC2626` for borders, dots, progress rings, and large labels.

### 2.2 Portal Accent Tokens (`Care`)

| Token | Value | Purpose |
| :--- | :--- | :--- |
| `--portal-accent` | `#1252B8` | Care identity hue: active tab underline, brand emblem ring, primary action fill |
| `--portal-accent-bright` | `#2F7BEA` | Focus ring outer halo, active streaming orbital dot, interactive SVG highlights |
| `--portal-soft` | `#EBF3FF` | Active sidebar item background, inferred gradient tail, synthetic/care pill tint |

Sibling portals shift hue within the blue family (`Learn`: sky-cyan, `Research`: indigo) while inheriting every neutral, line, status, and epistemic token identically.

### 2.3 Epistemic Color & Pattern Tokens (Summary)

Full component geometry and SVG hatch definitions live in [04_epistemic_vocabulary_and_signature_components.md](file:///E:/@_Project_Documentations/Chakra/LLM_Forge/UI_Design_Plan/01_GenInherit_Care/04_epistemic_vocabulary_and_signature_components.md). Canonical tokens:

| Token | Value | Meaning | Pattern / Glyph |
| :--- | :--- | :--- | :--- |
| `--epistemic-present` | `#1252B8` | Verified present | `●` Solid filled circle |
| `--epistemic-absent` | `#1252B8` outline on `#FFFFFF` | Verified absent | `○` Hollow ring (`1.75px` stroke) |
| `--epistemic-unknown` | `#7C92B0` | Unknown / untested | `◌` Dotted ring + diagonal hatch (`45deg`, `2px/4px`) |
| `--epistemic-conflict` | `#D97706` | Conflicting reports | `◐` Split circle + zigzag amber outline |
| `--epistemic-inferred-start` | `#2F7BEA` | Inferred posterior (high) | Half-filled gradient circle + probability bar |
| `--epistemic-inferred-end` | `#EBF3FF` | Inferred posterior (tail) | Gradient tail stop (`#2F7BEA -> #EBF3FF`) |
| `--epistemic-ghost` | `#7A8798` at `0.55` opacity | Ghost (anecdote only) | `⬚` Dashed ring, faded label |

---

## 3. Canonical CSS Custom Properties (`tokens.css`)

```css
/* ============================================================================
   GenInherit Care — Locked Design System Tokens (v1.0)
   Source of truth shared across Care Clinician & Family modes
   ============================================================================ */
:root {
  /* Core Brand */
  --brand-900: #0A2A5E;
  --brand-700: #1252B8;
  --brand-500: #2F7BEA;
  --brand-200: #C9DEFB;
  --brand-50:  #F2F7FE;

  /* Surfaces & Ink */
  --surface: #FFFFFF;
  --ink-900: #0F1B2D;
  --ink-600: #4A5A70;
  --ink-400: #7A8798;
  --line:    #DCE5F1;

  /* Status (raw for marks/borders; paired -text for <=14px copy) */
  --status-ok:          #0D9488;
  --status-ok-text:     #0F766E;
  --status-ok-soft:     rgba(13, 148, 136, 0.09);
  --status-warn:        #D97706;
  --status-warn-text:   #92400E;
  --status-warn-soft:   rgba(217, 119, 6, 0.10);
  --status-danger:      #DC2626;
  --status-danger-text: #991B1B;
  --status-danger-soft: rgba(220, 38, 38, 0.08);

  /* Portal Accent — CARE */
  --portal-accent:        #1252B8;
  --portal-accent-bright: #2F7BEA;
  --portal-soft:          #EBF3FF;

  /* Epistemic Palette */
  --epistemic-present:        #1252B8;
  --epistemic-absent-bg:      #FFFFFF;
  --epistemic-absent-stroke:  #1252B8;
  --epistemic-unknown:        #7C92B0;
  --epistemic-unknown-bg:     #F4F7FB;
  --epistemic-conflict:       #D97706;
  --epistemic-inferred-start: #2F7BEA;
  --epistemic-inferred-end:   #EBF3FF;
  --epistemic-ghost:          #7A8798;

  /* Glassmorphism (overlays & sticky chrome ONLY) */
  --glass-bg:          rgba(255, 255, 255, 0.86);
  --glass-bg-strong:   rgba(255, 255, 255, 0.94);
  --glass-border:      rgba(201, 222, 251, 0.72);
  --glass-blur-chrome: blur(12px) saturate(140%);
  --glass-blur-pop:    blur(16px) saturate(160%);
  --scrim-modal:       rgba(10, 42, 94, 0.28);

  /* Elevation — zero shadow on resting bento cards */
  --shadow-none:       none;
  --shadow-xs:         0 1px 2px rgba(10, 42, 94, 0.04);
  --shadow-popover:    0 10px 30px -8px rgba(10, 42, 94, 0.14), 0 2px 6px rgba(10, 42, 94, 0.06);
  --shadow-drawer:     -12px 0 36px -12px rgba(10, 42, 94, 0.16), 0 0 0 1px var(--line);
  --shadow-palette:    0 24px 64px -12px rgba(10, 42, 94, 0.24), 0 0 0 1px var(--brand-200);
  --focus-ring:        0 0 0 2px #FFFFFF, 0 0 0 4px #2F7BEA;

  /* Radii */
  --radius-xs:    4px;
  --radius-sm:    6px;
  --radius-ctrl:  8px;
  --radius-card:  10px;
  --radius-modal: 14px;
  --radius-pill:  9999px;

  /* Typography */
  --font-sans: "Inter", "IBM Plex Sans", ui-sans-serif, system-ui, -apple-system, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;

  /* Type Scale (px -> rem assuming 16px root) */
  --text-xs:   0.75rem;   /* 12px */
  --text-sm:   0.875rem;  /* 14px — Care Clinician default body */
  --text-base: 1rem;      /* 16px — Family mode minimum body */
  --text-lg:   1.25rem;   /* 20px */
  --text-xl:   1.5rem;    /* 24px */
  --text-2xl:  2rem;      /* 32px */

  /* Spacing (4px base grid) */
  --space-1: 4px;  --space-2: 8px;  --space-3: 12px; --space-4: 16px;
  --space-5: 20px; --space-6: 24px; --space-8: 32px; --space-10: 40px;
  --space-12: 48px;

  /* Layout Dimensions */
  --topbar-h:          56px;
  --sidebar-w:         248px;
  --sidebar-w-compact: 64px;
  --drawer-w:          380px;
  --drawer-w-wide:     460px;

  /* Motion */
  --ease-clinical: cubic-bezier(0.2, 0.8, 0.2, 1);
  --dur-fast:   120ms;
  --dur-base:   160ms;
  --dur-slow:   200ms;
  --spring-drawer: cubic-bezier(0.16, 1, 0.3, 1);
}

/* Density Mode Overrides */
[data-density="compact"] {
  --body-size: 14px; --body-lh: 1.48;
  --row-h: 36px; --card-pad: 16px; --bento-gap: 12px; --ctrl-h: 34px;
}
[data-density="comfortable"] {
  --body-size: 14px; --body-lh: 1.55;
  --row-h: 44px; --card-pad: 20px; --bento-gap: 16px; --ctrl-h: 38px;
}
[data-density="family"] {
  --body-size: 17px; --body-lh: 1.65;
  --row-h: 52px; --card-pad: 24px; --bento-gap: 20px; --ctrl-h: 48px;
}

@media (prefers-reduced-motion: reduce) {
  :root {
    --dur-fast: 0ms;
    --dur-base: 0ms;
    --dur-slow: 0ms;
  }
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## 4. Tailwind CSS v4 `@theme` Configuration

```css
@import "tailwindcss";

@theme {
  --color-brand-900: #0A2A5E;
  --color-brand-700: #1252B8;
  --color-brand-500: #2F7BEA;
  --color-brand-200: #C9DEFB;
  --color-brand-50:  #F2F7FE;
  --color-surface:   #FFFFFF;
  --color-ink-900:   #0F1B2D;
  --color-ink-600:   #4A5A70;
  --color-ink-400:   #7A8798;
  --color-line:      #DCE5F1;

  --color-status-ok:     #0D9488;
  --color-status-warn:   #D97706;
  --color-status-danger: #DC2626;

  --color-portal-accent:        #1252B8;
  --color-portal-accent-bright: #2F7BEA;
  --color-portal-soft:          #EBF3FF;

  --color-epistemic-unknown:  #7C92B0;
  --color-epistemic-conflict: #D97706;

  --font-sans: "Inter", "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;

  --radius-ctrl:  8px;
  --radius-card:  10px;
  --radius-modal: 14px;

  --shadow-popover: 0 10px 30px -8px rgba(10, 42, 94, 0.14), 0 2px 6px rgba(10, 42, 94, 0.06);
  --shadow-drawer:  -12px 0 36px -12px rgba(10, 42, 94, 0.16), 0 0 0 1px #DCE5F1;
  --shadow-palette: 0 24px 64px -12px rgba(10, 42, 94, 0.24), 0 0 0 1px #C9DEFB;

  --ease-clinical: cubic-bezier(0.2, 0.8, 0.2, 1);
}
```

### 4.1 Reusable Utility Classes

```css
.card-bento {
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  padding: var(--card-pad);
  transition: border-color var(--dur-base) var(--ease-clinical);
}
.card-bento-interactive:hover {
  border-color: var(--brand-200);
}
.glass-popover {
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur-pop);
  -webkit-backdrop-filter: var(--glass-blur-pop);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-popover);
  border-radius: var(--radius-card);
}
.mono-clinical {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums lining-nums;
  font-feature-settings: "zero" 1, "ss01" 1;
}
.tabular {
  font-variant-numeric: tabular-nums lining-nums;
}
.synthetic-pill {
  background: var(--portal-soft);
  border: 1px solid var(--brand-200);
  color: var(--brand-900);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  border-radius: var(--radius-pill);
  padding: 2px 9px;
}
```

---

## 5. Typography Scale & Clinical Micro-Typography

| Style Token | Size | Weight | Line Height | Tracking | Font | Usage |
| :--- | :-: | :-: | :-: | :-: | :--- | :--- |
| `display-page` | `32px` | `600` | `1.18` | `-0.025em` | Sans | Login hero, Family Home greeting, empty-state titles |
| `heading-xl` | `24px` | `600` | `1.25` | `-0.02em` | Sans | Page titles (`Today`, `Families`, `Family Overview`) |
| `heading-lg` | `20px` | `600` | `1.30` | `-0.015em` | Sans | Drawer headers, modal titles, primary card KPI headline |
| `heading-md` | `16px` | `600` | `1.40` | `-0.01em` | Sans | Bento section headers, Family mode body text (`16–18px`) |
| `body-default` | `14px` | `400` | `1.48` | `0` | Sans | Care Clinician default body, table rows, assistant narrative |
| `body-strong` | `14px` | `600` | `1.48` | `-0.005em` | Sans | Table primary cells, hypothesis title, button labels |
| `label-sm` | `12px` | `500` | `1.35` | `0.01em` | Sans | Chips, epistemic badges, table column headers, captions |
| `micro-caps` | `11px` | `600` | `1.20` | `0.06em` | Sans | Sidebar group labels, `SYNTHETIC DATA` pill, tier tags |
| `code-hgvs` | `12.5px` | `500` | `1.40` | `-0.01em` | Mono | `c.1521_1523del`, `NM_000492.4`, `fam_8a2f`, `run_01J...`, `v7` |
| `kpi-figure` | `28px` | `600` | `1.10` | `-0.02em` | Sans (tabular) | Bento counts, posterior point estimates, elapsed timers |

### 5.1 Scientific Formatting Rules
- **Slashed zero** (`font-feature-settings: "zero" 1`) enabled on all `JetBrains Mono` strings to prevent `O`/`0` confusion in HGVS strings (`c.1040G>A`) and run IDs (`req_0O9...`).
- **Gene symbols** render upright in prose or italic only inside strict ACMG report exports (`*LMNA*` / `LMNA c.1621C>T`). Never split an HGVS string mid-token across lines (`white-space: nowrap` inside chip, scrollable overflow on mobile).
- **Numbers & uncertainty**: Never display a bare percentage (`74%`). Always render with interval or basis: `74% (95% CI 61–84%, peeling + age)`.
- **Timestamps**: Use relative display inside worklists (`14m ago`) paired with ISO-8601 UTC tooltip/title (`2026-12-29T18:02:11Z`) and explicit clinic timezone option in Settings.
- **Internationalization (i18n)**: All tokens use logical CSS properties (`margin-inline-start`, `padding-inline`, `border-inline-end`, `inset-inline-end`) so future Tamil, Hindi, and RTL layouts mirror safely without rewriting components.

---

## 6. Bento Grid Geometry & Responsive Breakpoints

```text
DESKTOP (>= 1440px) — 12-column bento grid, gap 12px (compact) / 16px (comfortable)
+------+------+------+------+------+------+------+------+------+------+------+------+
|  01  |  02  |  03  |  04  |  05  |  06  |  07  |  08  |  09  |  10  |  11  |  12  |
+------+------+------+------+------+------+------+------+------+------+------+------+
|<-------- col-span-4 ------->|<-------- col-span-4 ------->|<-------- col-span-4 ------->|
|<----------- col-span-8 -------------------->|<-------------- col-span-4 --------------->|
|<---------------- col-span-6 ---------------->|<---------------- col-span-6 ------------->|
```

| Breakpoint | Width | Sidebar | Context Drawer | Bento Columns | Target Device |
| :--- | :--- | :--- | :--- | :-: | :--- |
| `xl` | `>= 1440px` | Expanded `248px` | Docked `380px` | `12` cols | Clinic widescreen monitor |
| `lg` | `1024–1439px` | Collapsed rail `64px` (hover-peek) | Slide-over `380px` | `12` cols | Laptop / consult room display |
| `md` | `768–1023px` | Off-canvas drawer | Bottom/right sheet | `6` cols | Tablet rounds |
| `sm` | `< 768px` | Bottom tab bar (Family mode) / sheet (Clinician) | Full-screen sheet | `1` col | Patient phone / quick review |

### 6.1 Surface Rhythm & Dot-Grid Canvas

The Pedigree Studio canvas optionally renders an ultra-subtle engineering dot-grid so users orient zoom and pan without visual noise:

```css
.studio-canvas-bg {
  background-color: var(--brand-50);
  background-image: radial-gradient(rgba(18, 82, 184, 0.11) 1px, transparent 1px);
  background-size: 20px 20px;
}
```

At zoom `< 0.65`, automatically fade dot-grid opacity to `0` to prevent moiré aliasing.

---

## 7. Motion Physics & Reduced-Motion Parity

| Interaction | Duration | Curve | Properties Animated | Reduced-Motion Fallback |
| :--- | :-: | :--- | :--- | :--- |
| Button hover / press | `120ms` | `ease-clinical` | `background-color`, `border-color`, `transform: scale(0.985)` | Color change only (`transform: none`) |
| Card hover highlight | `160ms` | `ease-clinical` | `border-color` (`--line` -> `--brand-200`) | Instant border swap |
| Tab underline slide | `180ms` | `ease-clinical` | `transform: translateX()`, `width` | Instant active state swap |
| Popover enter/exit | `150ms` | `ease-clinical` | `opacity`, `transform: translateY(-4px) scale(0.98)` | `opacity` only (`80ms`) |
| Drawer spring open | `320ms` | `spring(stiffness:380, damping:34, mass:0.9)` | `transform: translateX(0)` | Instant mount (`opacity: 1`) |
| Command palette | `140ms` | `ease-clinical` | `opacity`, `transform: scale(0.97)` | `opacity` only |
| Streaming word-group | `160ms` | `ease-clinical` | `opacity: 0 -> 1` on `3–5` word span | Immediate render |
| Shimmer skeleton | `1.5s loop` | `linear` | `background-position` (`#EEF4FC -> #F8FBFF -> #EEF4FC`) | Static `#EEF4FC` pulse-free block |

### 7.1 React Spring Config Constant

```ts
export const CLINICAL_MOTION = {
  ease: [0.2, 0.8, 0.2, 1] as const,
  durations: { fast: 0.12, base: 0.16, slow: 0.2 },
  drawerSpring: { type: 'spring' as const, stiffness: 380, damping: 34, mass: 0.9 },
  chipSpring: { type: 'spring' as const, stiffness: 460, damping: 32 },
  reducedTransition: { duration: 0 },
};
```

---

## 8. TypeScript Token & Theme Contracts

```ts
export type PortalId = 'care' | 'learn' | 'research';
export type CareMode = 'clinician' | 'family';
export type DensityMode = 'compact' | 'comfortable' | 'family';

export type EpistemicState =
  | 'verified_present'
  | 'verified_absent'
  | 'unknown'
  | 'conflicting'
  | 'inferred'
  | 'ghost';

export interface DesignTokens {
  brand: {
    900: '#0A2A5E';
    700: '#1252B8';
    500: '#2F7BEA';
    200: '#C9DEFB';
    50: '#F2F7FE';
  };
  surface: '#FFFFFF';
  ink: {
    900: '#0F1B2D';
    600: '#4A5A70';
    400: '#7A8798';
  };
  line: '#DCE5F1';
  status: {
    ok: '#0D9488';
    warn: '#D97706';
    danger: '#DC2626';
  };
  portal: {
    accent: '#1252B8';
    accentBright: '#2F7BEA';
    soft: '#EBF3FF';
  };
}

export interface CareThemePreferences {
  density: DensityMode;           // Default 'compact' (clinician), 'family' (patient_mediated)
  highContrastBorders: boolean;   // Elevates --line to #9FB3CE for low-vision displays
  reducedMotionOverride: 'system' | 'reduce' | 'allow';
  fontScale: 1.0 | 1.125 | 1.25;  // Applied cleanly via root rem without breaking grids
  showDotGrid: boolean;           // Pedigree Studio background toggle
  locale: 'en' | 'ta' | 'hi';     // English active; Tamil/Hindi planned keys
}

export interface SemanticStatusStyle {
  dotColor: string;
  textColor: string;
  bgSoft: string;
  borderColor: string;
  iconName: 'check-circle' | 'alert-triangle' | 'x-octagon';
  ariaPrefix: string;
}
```

### 8.1 High-Contrast Override (`[data-contrast="high"]`)
When enabled in Settings (or `@media (prefers-contrast: more)`), remap:
- `--line: #94A9C7` (crisp `2.4:1` border separation)
- `--ink-600: #2B3A4E` (`11.2:1` on white)
- `--ink-400: #4A5A70` (`6.83:1` on white)
- `--glass-bg: #FFFFFF` (removes translucency for maximum legibility)
- Focus ring widens to `3px solid #0A2A5E` outside `2px #FFFFFF` gap.

---

## 9. Interactive States & Edge-State Matrix

| State | Visual Representation | User Action / Behaviour |
| :--- | :--- | :--- |
| **Empty (token showcase / new user)** | White card with `brand-50` dashed `1px` well, crisp monochrome SVG emblem, concise heading + single primary CTA. | Clicking CTA opens Settings or starter case. |
| **Loading** | Shimmer skeleton blocks tinted `#EEF4FC -> #F8FBFF` matching exact target line-heights and card radii (zero layout shift `CLS < 0.02`). | Respects reduced-motion with static `#EEF4FC` fill. |
| **Error (theme / font load fail)** | Graceful fallback to `system-ui` / `ui-monospace` with inline `status-warn` toast; RFC 9457 error banners show `title`, safe `detail`, and copyable `request_id` (`X-Request-ID`). | Retry button re-fetches stylesheet/preferences. |
| **Offline** | Top hairline strip switches to `#D97706` with message `"Offline — cached tokens and read-only view active"`. All icons inline SVG so zero missing glyphs. | Auto-clears on `navigator.onLine` + `/v1/health/live`. |
| **Print (`@media print`)** | Strips top bar, sidebar, dot-grid, glass blur, and synthetic tint backgrounds; forces `#0F1B2D` ink, `#FFFFFF` background, visible SVG hatch patterns for Unknown, `1pt` solid borders. | Preserves pedigree legend and `SYNTHETIC DATA` watermark. |
| **Degraded Mode** | Persistent amber-tinted slim banner below Top Bar: `"Deterministic mode: calculations are available, narrative explanations are limited."` | Triggered when `GET /v1/health/ready` reports downstream Tier 2 `degraded`. |

---

## 10. Keyboard & Focus Ergonomics

| Shortcut | Scope | Action |
| :--- | :--- | :--- |
| `Tab` / `Shift+Tab` | Global | Moves focus strictly in DOM visual order; always renders `var(--focus-ring)` (`2px` white + `4px` `#2F7BEA`). |
| `Ctrl+Alt+D` | Care Clinician | Cycles density mode (`compact` ↔ `comfortable`) and persists to user preferences. |
| `Ctrl+Alt+C` | Global | Toggles high-contrast border mode (`data-contrast="high"`). |
| `Ctrl+/` | Global | Toggles Assistant Dock (uses exact same surface and elevation tokens). |
| `Ctrl+K` | Global | Opens Command Palette (`z-index: 500`) over translucent `#0A2A5E/28` scrim. |

Focus rings are **never** clipped inside `overflow: hidden` containers; scrollable bento regions add `scroll-padding: 16px` and `padding: 2px` inside buttons/chips so `:focus-visible` always breathes.

---

## 11. WCAG 2.2 AA Verification Checklist

- [x] **1.4.3 Contrast (Minimum)**: Every body copy token (`ink-900` `17.2:1`, `ink-600` `6.83:1`, `brand-700` `6.87:1`, `brand-900` `13.42:1`) exceeds `4.5:1`. Status text uses darkened `-text` companions.
- [x] **1.4.11 Non-text Contrast**: Active borders, focus rings (`#2F7BEA` `4.14:1`), switch tracks, epistemic strokes, and SVG icons exceed `3:1` against adjacent surfaces.
- [x] **1.4.1 Use of Color**: Zero visual states rely solely on hue; epistemic markers combine glyph + fill/pattern + label.
- [x] **1.4.4 Resize Text & 1.4.10 Reflow**: Supports `200%` browser zoom cleanly down to `320px` CSS width without horizontal scrolling outside pedigree/data tables (which wrap inside labelled scroll containers).
- [x] **2.4.11 Focus Not Obscured**: Sticky Top Bar (`56px`) sets `scroll-margin-top: 72px` on all anchor targets and headings.
- [x] **2.5.8 Target Size (Minimum)**: Clinician controls hit `>= 32px` (padded hit area around `20px` icons); Family mode enforces `>= 48px` touch targets.
- [x] **2.3.3 Animation from Interactions**: Complete `@media (prefers-reduced-motion: reduce)` parity across CSS tokens and Framer Motion config.

---

## 12. Backend API & Function Mappings

The visual system does not invent opaque theme endpoints; it binds to existing Phase-3 contracts:

| UI Surface / Token Source | Backend Endpoint / Source | F-Number / Contract |
| :--- | :--- | :--- |
| Role accent & density default (`clinician` vs `family`) | `GET /v1/me` | `F001` (`authenticate_and_authorize`), `F002` (`resolve_role_and_consent`) |
| `SYNTHETIC DATA` pill visibility | `GET /v1/me` (`feature_flags.synthetic_only`) | Deployment flag |
| Degraded-mode banner styling | `GET /v1/health/ready` (`downstream: "degraded"`) | `F063`, `F066`, `F100` degradable flags |
| Error banner payload rendering | Any failing `/v1/*` route | RFC 9457 `application/problem+json` (`X-Request-ID`) |
| Print / export styling parity | `POST /v1/runs/{run_id}/exports` | `F104` (`export_fhir_report`), CSV formula-neutralized |
| Security response headers respected | All PHI routes (`Cache-Control: no-store`) | No client-side `localStorage` caching of PHI or ledger JSON |
| Immutable visual provenance | `GET /v1/claims/{claim_id}/provenance` | `F017` (`get_provenance_chain`), `F102` (`citation_attacher`) |

---

## 13. Anti-Patterns to Avoid

1. **NO unlabelled hex literals**: Never write `#3b82f6`, `#111827`, or `#e5e7eb` in components. Always consume `--brand-*`, `--ink-*`, `--line`, `--status-*`, `--portal-*`.
2. **NO drop shadows on resting bento cards**: Stacking shadows across 12 cards creates clinical clutter and muddies the visual hierarchy. Shadows belong on overlays only.
3. **NO glassmorphism on primary reading surfaces**: Never apply `backdrop-filter` behind dense tables, pedigree labels, or clinical narratives—only sticky chrome and floating popovers.
4. **NO bare red/amber text on white for small copy**: Raw `#D97706` fails WCAG AA contrast for `12–14px` text. Use `--status-warn-text` (`#92400E`).
5. **NO proportional numerals in data columns**: Never leave counts, posteriors, HGVS positions, or timers in default proportional digits.
6. **NO hidden focus outlines (`outline: none` without replacement)**: Every interactive control must display `--focus-ring` on `:focus-visible`.
7. **NO decorative pulsing/breathing animations**: Idle cards, brand logos, and buttons stay completely still so motion exclusively signals active SSE streaming or user actions.
8. **NO dark-mode inversion hack on pedigrees**: Standard NSGC clinical pedigrees print ink-on-white; if dark mode is ever requested later, it requires dedicated luminance-calibrated tokens—never `filter: invert(1)`.
9. **NO `localStorage` persistence of PHI**: Visual preference keys (`density`, `contrast`, `locale`) are safe to store; clinical records live in memory only and honor `Cache-Control: no-store`.
10. **NO mixing `Care`, `Learn`, and `Research` accents**: Never leak cyan or indigo accents into Care views; Care exclusively uses `--portal-accent: #1252B8` and `--portal-soft: #EBF3FF`.
