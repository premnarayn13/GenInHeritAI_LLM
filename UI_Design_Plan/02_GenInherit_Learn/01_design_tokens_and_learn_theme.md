# GenInherit Learn — 01. Design Tokens & Learn Theme Architecture

```text
================================================================================
 DOCUMENT   : 01_design_tokens_and_learn_theme.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /learn/* (all student & trainee screens, overlays, print views)
 DATA SCOPE : SYNTHETIC DATA ONLY (is_synthetic_family === true enforced)
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "You reason first; the engine checks you; the AI coaches,
               it does not hand over answers."
================================================================================
```

## 1. Visual Architecture & Learn Hue-Shift Rationale

GenInherit uses a **single blue-white epistemic design system** shared across
Care, Learn, and Research so clinicians, trainees, and analysts speak one
visual language for uncertainty. Learn applies a deliberate **sky-cyan hue
shift** inside the blue family (`#0B6B9E` / `#0EA5E9` / `#E8F6FD`) that keeps
every epistemic glyph identical while signalling a safe, synthetic practice
environment.

### 1.1 Portal Identity Comparison

```text
+--------------------+-------------------+--------------------+--------------------+
| Token              | Care (Default)    | Learn (This Spec)  | Research           |
+--------------------+-------------------+--------------------+--------------------+
| --portal-accent    | #1252B8 (Cobalt)  | #0B6B9E (Sky-Cyan) | #3730A3 (Indigo)   |
| --portal-bright    | #2F7BEA           | #0EA5E9            | #6366F1            |
| --portal-soft      | #EBF3FE           | #E8F6FD            | #EEF2FF            |
| Default Body Size  | 14px (Compact)    | 16px (Comfortable) | 14px (Compact)     |
| Card Density       | Tight (12-16px)   | Airy (20-24px)     | Tight (12-16px)    |
| Safety Pill        | Conditional       | ALWAYS ON          | Aggregate-only     |
| Emotional Register | Clinical calm     | Focused dojo       | Lab observatory    |
+--------------------+-------------------+--------------------+--------------------+
```

### 1.2 Theme Anatomy Wireframe (Light Mode Canonical Surface)

```text
+------------------------------------------------------------------------------+
| brand-900 #0A2A5E  Top Hairline Accent Bar (2px gradient -> #0EA5E9)         |
+------------------------------------------------------------------------------+
| SURFACE: #FFFFFF  |  PAGE CANVAS: #F2F7FE (brand-50)                         |
|                                                                              |
|  +---------------------------+   +----------------------------------------+  |
|  | CARD (surface #FFFFFF)    |   | LEARN CALLOUT (portal-soft #E8F6FD)    |  |
|  | 1px solid #DCE5F1 (line)  |   | 1px solid #BAE6FD  | 3px left #0B6B9E  |  |
|  | radius: 12px              |   |                                        |  |
|  |                           |   | [SYNTHETIC DATA] pill (#E8F6FD/#0B6B9E)|  |
|  | H1: ink-900 #0F1B2D       |   | Title: brand-900 #0A2A5E               |  |
|  | Body: ink-600 #4A5A70     |   | Hint link: #0B6B9E hover #0EA5E9       |  |
|  | Meta: ink-400 #7A8798     |   +----------------------------------------+  |
|  |                           |                                               |
|  | [Primary CTA]             |   +----------------------------------------+  |
|  | bg: #1252B8 (brand-700)   |   | GLASSMORPHIC POPOVER (Overlays Only)   |  |
|  | hover: #0A2A5E            |   | bg: rgba(255,255,255,0.82)             |  |
|  |                           |   | backdrop-filter: blur(14px) sat(1.4)   |  |
|  | [Learn Action CTA]        |   | border: 1px solid rgba(201,222,251,.9) |  |
|  | bg: #0B6B9E               |   | shadow: 0 12px 32px rgba(10,42,94,.12) |  |
|  | focus: ring #0EA5E9       |   +----------------------------------------+  |
|  +---------------------------+                                               |
+------------------------------------------------------------------------------+
```

> **Hard Rule:** Glassmorphism (`backdrop-filter: blur(...)`) is permitted
> ONLY on floating overlays (tooltips, provenance popovers, command palette,
> sticky mode switcher). Never place translucent blur over pedigree nodes,
> hatch patterns, or worksheet forms, where it blurs epistemic cues.

---

## 2. Locked Design Tokens (Exact CSS Custom Properties)

### 2.1 Core Brand, Neutral, Status & Portal Tokens

```css
/* styles/tokens.css — Shared GenInherit Core + Learn Portal Layer */
:root {
  /* ---- Core Brand Blues (Locked) ---- */
  --brand-900: #0A2A5E;
  --brand-700: #1252B8;
  --brand-500: #2F7BEA;
  --brand-200: #C9DEFB;
  --brand-50:  #F2F7FE;

  /* ---- Surfaces & Neutrals (Locked) ---- */
  --surface:   #FFFFFF;
  --surface-sunken: #F6FAFF;
  --surface-elevated: rgba(255, 255, 255, 0.86);
  --ink-900:   #0F1B2D;
  --ink-600:   #4A5A70;
  --ink-400:   #7A8798;
  --line:      #DCE5F1;
  --line-strong: #B9CBE3;

  /* ---- Semantic Status (Locked — used sparingly) ---- */
  --status-ok:     #0D9488;
  --status-ok-bg:  #E6F6F4;
  --status-warn:   #D97706;
  --status-warn-bg:#FEF3C7;
  --status-danger: #DC2626;
  --status-danger-bg: #FEE2E2;

  /* ---- Epistemic Vocabulary Palette ---- */
  --epi-present:          #1252B8; /* solid blue fill */
  --epi-present-bg:       #EBF3FE;
  --epi-absent-stroke:    #2F7BEA; /* hollow blue ring */
  --epi-absent-fill:      #FFFFFF;
  --epi-unknown-stroke:   #64748B; /* dotted grey-blue ring */
  --epi-unknown-hatch-a:  #DCE5F1;
  --epi-unknown-hatch-b:  #F2F7FE;
  --epi-conflict-stroke:  #D97706; /* amber zigzag ring */
  --epi-conflict-bg:      #FFFBEB;
  --epi-inferred-high:    #2F7BEA;
  --epi-inferred-low:     #C9DEFB;
  --epi-ghost-stroke:     #94A3B8; /* dashed, faded */
  --epi-ghost-opacity:    0.58;

  /* ---- Typography Scale ---- */
  --font-sans: 'Inter', 'IBM Plex Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --font-mono: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, monospace;

  --text-xs:  0.75rem;   /* 12px */
  --text-sm:  0.875rem;  /* 14px */
  --text-md:  1rem;      /* 16px — Learn default body */
  --text-lg:  1.25rem;   /* 20px */
  --text-xl:  1.5rem;    /* 24px */
  --text-2xl: 2rem;      /* 32px */

  /* ---- Shape, Borders, Shadows ---- */
  --radius-sm:   6px;
  --radius-md:   8px;    /* controls, inputs, chips */
  --radius-lg:   10px;   /* cards, panels */
  --radius-xl:   14px;   /* bento hero, drawers */
  --radius-pill: 9999px;

  --shadow-none: 0 0 #0000;
  --shadow-xs:   0 1px 2px rgba(10, 42, 94, 0.05);
  --shadow-sm:   0 2px 8px rgba(10, 42, 94, 0.06);
  --shadow-pop:  0 12px 32px rgba(10, 42, 94, 0.12), 0 2px 6px rgba(10, 42, 94, 0.05);
  --shadow-drawer: -12px 0 40px rgba(10, 42, 94, 0.10);

  /* ---- Motion Physics ---- */
  --ease-standard: cubic-bezier(0.2, 0.0, 0.0, 1.0);
  --ease-emphasized: cubic-bezier(0.16, 1, 0.3, 1);
  --ease-spring: linear(0, 0.42, 0.88, 1.04, 1.01, 1);
  --dur-fast: 120ms;
  --dur-base: 180ms;
  --dur-panel: 260ms;
  --dur-replay: 420ms;

  /* ---- Z-Index Layers ---- */
  --z-canvas: 0;
  --z-sticky: 20;
  --z-topbar: 40;
  --z-dock: 50;
  --z-drawer: 60;
  --z-popover: 80;
  --z-palette: 100;
  --z-toast: 120;
  --z-gate: 200;
}

/* Learn Portal Scope — Applied to <html data-portal="learn"> */
[data-portal="learn"] {
  --portal-accent:        #0B6B9E;
  --portal-accent-bright: #0EA5E9;
  --portal-accent-hover:  #085580;
  --portal-soft:          #E8F6FD;
  --portal-soft-border:   #BAE6FD;
  --portal-focus-ring:    #0EA5E9;
  --portal-hero-grad:     linear-gradient(135deg, #E8F6FD 0%, #F2F7FE 55%, #FFFFFF 100%);
  --portal-ring-track:    #D8ECF7;
  --portal-body-size:     var(--text-md); /* 16px comfortable default */
  --portal-line-height:   1.55;
  --portal-card-pad:      20px;
  --portal-gutter:        20px;
}

/* Hatch Pattern Utility for Unknown State (CSS fallback for chips/bars) */
.epi-hatch-unknown {
  background-color: var(--epi-unknown-hatch-b);
  background-image: repeating-linear-gradient(
    -45deg,
    var(--epi-unknown-hatch-a) 0px,
    var(--epi-unknown-hatch-a) 3px,
    var(--epi-unknown-hatch-b) 3px,
    var(--epi-unknown-hatch-b) 7px
  );
}

/* Glassmorphic Overlay Surface */
.glass-overlay {
  background: rgba(255, 255, 255, 0.84);
  backdrop-filter: blur(14px) saturate(1.4);
  -webkit-backdrop-filter: blur(14px) saturate(1.4);
  border: 1px solid rgba(201, 222, 251, 0.9);
  box-shadow: var(--shadow-pop);
}

/* Reduced Motion Guardrail */
@media (prefers-reduced-motion: reduce) {
  [data-portal="learn"] {
    --dur-fast: 1ms;
    --dur-base: 1ms;
    --dur-panel: 1ms;
    --dur-replay: 1ms;
  }
}
```

### 2.2 Tailwind CSS v4 / Config Mapping

```ts
// tailwind.learn.preset.ts
import type { Config } from 'tailwindcss';

export const genInheritLearnPreset: Partial<Config> = {
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#F2F7FE',
          200: '#C9DEFB',
          500: '#2F7BEA',
          700: '#1252B8',
          900: '#0A2A5E',
        },
        surface: '#FFFFFF',
        ink: {
          400: '#7A8798',
          600: '#4A5A70',
          900: '#0F1B2D',
        },
        line: '#DCE5F1',
        status: {
          ok: '#0D9488',
          warn: '#D97706',
          danger: '#DC2626',
        },
        portal: {
          accent: 'var(--portal-accent)',       // #0B6B9E in Learn
          bright: 'var(--portal-accent-bright)', // #0EA5E9 in Learn
          soft: 'var(--portal-soft)',            // #E8F6FD in Learn
          border: 'var(--portal-soft-border)',   // #BAE6FD in Learn
        },
      },
      fontFamily: {
        sans: ['Inter', 'IBM Plex Sans', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'monospace'],
      },
      fontSize: {
        xs: ['0.75rem', { lineHeight: '1.35' }],
        sm: ['0.875rem', { lineHeight: '1.45' }],
        base: ['1rem', { lineHeight: '1.55' }],
        lg: ['1.25rem', { lineHeight: '1.35' }],
        xl: ['1.5rem', { lineHeight: '1.25' }],
        '2xl': ['2rem', { lineHeight: '1.2' }],
      },
      borderRadius: {
        control: '8px',
        card: '10px',
        bento: '14px',
      },
      boxShadow: {
        card: '0 1px 2px rgba(10, 42, 94, 0.05)',
        pop: '0 12px 32px rgba(10, 42, 94, 0.12)',
        drawer: '-12px 0 40px rgba(10, 42, 94, 0.10)',
      },
      transitionTimingFunction: {
        dojo: 'cubic-bezier(0.16, 1, 0.3, 1)',
      },
    },
  },
};
```

---

## 3. Typography System & Tabular Numerals

Learn defaults to **16px comfortable body text** with generous leading (`1.55`)
so students reading multi-clause inheritance explanations or HGVS variant
strings experience low visual fatigue.

| Role | Size / Line | Weight | Font Family | Features | Example |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Display / Hero | `32px / 1.2` | 650 | Sans | `tracking: -0.02em` | "Case 14: Maternal Uncle" |
| Page Title (H1) | `24px / 1.25` | 600 | Sans | `tracking: -0.015em` | "Reasoning Studio" |
| Section Head (H2) | `20px / 1.35` | 600 | Sans | `tracking: -0.01em` | "Falsification Lattice" |
| Card Title / Body | `16px / 1.55` | 400 / 600 | Sans | `tabular-nums` for digits | "Posterior P(carrier) = 66.7%" |
| UI Label / Hint | `14px / 1.45` | 500 | Sans | `tabular-nums` | "Hint 1 of 3 · Costs 1 token" |
| Micro / Badge | `12px / 1.35` | 600 | Sans | `uppercase tracking-0.04em` | `SYNTHETIC DATA` |
| Code / HGVS / ID | `13.5px / 1.5` | 500 | JetBrains Mono | `tabular-nums zero` | `c.1521_1523delCTT · F050` |

**Tabular-nums invariant:** Every confidence percentage, posterior bound,
clue-token counter, mastery score, timer, and replay millisecond timestamp MUST
include `font-variant-numeric: tabular-nums;` so counters never jitter horizontally
during live SSE streaming or slider tuning.

---

## 4. Spacing, Bento Grid & Elevation Rules

### 4.1 Spacing Scale (4px Base Unit)

```text
space-1:  4px   (icon-to-label gap, hairline offsets)
space-2:  8px   (chip padding, inline badge gaps)
space-3:  12px  (control stack gap, compact list row padding)
space-4:  16px  (form field spacing, tablet gutter)
space-5:  20px  (Learn default card padding & bento gutter)
space-6:  24px  (page section separation, drawer padding)
space-8:  32px  (hero inner padding, onboarding step gaps)
space-12: 48px  (empty-state vertical breathing room)
```

### 4.2 Bento Grid Rules (12-Column Responsive)

```text
Desktop (>= 1280px): 12 cols, 20px gutter, max-width 1440px (Case Studio uses 100% fluid)
Tablet  (768-1279px): 8 cols, 16px gutter, context drawer becomes slide-over
Mobile  (< 768px):    4 cols, 12px gutter, bottom tab navigation replaces sidebar
```

**Elevation discipline:**
- Resting cards: **zero heavy drop shadow**. Use `1px solid var(--line)` on `#FFFFFF` over `#F2F7FE` canvas.
- Interactive hover card: border shifts from `#DCE5F1` to `#BAE6FD` (`--portal-soft-border`) + subtle `--shadow-xs`.
- Active selected card/node: `1.5px solid #0B6B9E` + `box-shadow: 0 0 0 3px #E8F6FD`.
- Floating overlays (popovers, command palette, tooltips): `--shadow-pop` + `.glass-overlay`.

---

## 5. TypeScript Token & Theme Contracts

```ts
// types/theme.ts
export type PortalId = 'care' | 'learn' | 'research';
export type DensityMode = 'comfortable' | 'compact' | 'large';
export type ContrastMode = 'standard' | 'high';
export type ReadingLevel = 'beginner' | 'intermediate' | 'advanced';

export interface LearnThemePreferences {
  portal: 'learn';
  density: DensityMode;         // default: 'comfortable' (16px)
  contrast: ContrastMode;       // default: 'standard'
  reducedMotion: 'system' | 'on' | 'off';
  readingLevel: ReadingLevel;   // drives Socratic Tutor vocabulary
  showPatternOverlayHelp: boolean; // persistent mini-key on pedigree
  dyslexiaFriendlySpacing: boolean; // increases letter-spacing +0.02em
  locale: 'en' | 'ta' | 'hi';   // RTL-safe logical properties enforced
}

export interface EpistemicTokenSpec {
  state: 'present' | 'absent' | 'unknown' | 'conflicting' | 'inferred' | 'ghost';
  glyph: '●' | '○' | '◌' | '◐' | '◑' | '⬚';
  strokeHex: string;
  fillHexOrPattern: string;
  ariaLabelKey: string;
  neverConfusedWith: string[];
}

export const LEARN_EPISTEMIC_TOKENS: Record<
  EpistemicTokenSpec['state'],
  EpistemicTokenSpec
> = {
  present: {
    state: 'present',
    glyph: '●',
    strokeHex: '#1252B8',
    fillHexOrPattern: '#1252B8',
    ariaLabelKey: 'epistemic.verified_present',
    neverConfusedWith: ['unknown', 'inferred'],
  },
  absent: {
    state: 'absent',
    glyph: '○',
    strokeHex: '#2F7BEA',
    fillHexOrPattern: '#FFFFFF',
    ariaLabelKey: 'epistemic.verified_absent',
    neverConfusedWith: ['unknown', 'ghost'],
  },
  unknown: {
    state: 'unknown',
    glyph: '◌',
    strokeHex: '#64748B',
    fillHexOrPattern: 'url(#geninherit-hatch-unknown)',
    ariaLabelKey: 'epistemic.unknown_untested',
    neverConfusedWith: ['absent', 'ghost'],
  },
  conflicting: {
    state: 'conflicting',
    glyph: '◐',
    strokeHex: '#D97706',
    fillHexOrPattern: '#FFFBEB',
    ariaLabelKey: 'epistemic.conflicting_evidence',
    neverConfusedWith: ['present', 'inferred'],
  },
  inferred: {
    state: 'inferred',
    glyph: '◑',
    strokeHex: '#2F7BEA',
    fillHexOrPattern: 'linear-gradient(90deg, #2F7BEA 50%, #EBF3FE 50%)',
    ariaLabelKey: 'epistemic.inferred_posterior',
    neverConfusedWith: ['present'],
  },
  ghost: {
    state: 'ghost',
    glyph: '⬚',
    strokeHex: '#94A3B8',
    fillHexOrPattern: 'transparent',
    ariaLabelKey: 'epistemic.ghost_anecdote',
    neverConfusedWith: ['absent', 'unknown'],
  },
};
```

---

## 6. Focus Rings, High-Contrast & Print-Safe Modes

### 6.1 Focus-Visible Standard (WCAG 2.2 AA Focus Appearance)

```css
[data-portal="learn"] :focus-visible {
  outline: 2px solid var(--portal-focus-ring); /* #0EA5E9 */
  outline-offset: 2px;
  box-shadow: 0 0 0 4px rgba(14, 165, 233, 0.22);
  border-radius: var(--radius-sm);
}

/* On dark brand-900 headers, switch ring to high-contrast white + cyan */
[data-portal="learn"] .on-dark :focus-visible {
  outline: 2px solid #FFFFFF;
  box-shadow: 0 0 0 4px #0EA5E9;
}
```

### 6.2 High-Contrast Override (`[data-contrast="high"]`)

- `--ink-600` darkens from `#4A5A70` to `#1E293B` (contrast > 13:1 on white).
- `--line` darkens from `#DCE5F1` to `#64748B`.
- `--epi-unknown-hatch-a` deepens to `#94A3B8` so diagonal hatching stays sharp on low-gamut classroom projectors.
- Glassmorphic blur falls back to opaque `#FFFFFF` with `2px solid #0A2A5E` border.

### 6.3 Print-Safe Worksheet Styles (`@media print`)

- Forces white background, removes assistant dock/sidebar/hint budget bar, retains `SYNTHETIC DATA — EDUCATIONAL PRACTICE ONLY` watermark at header and footer.
- Preserves SVG hatch pattern for `unknown` nodes using `print-color-adjust: exact`.

---

## 7. Interaction Flows & Theme Switching

```text
User opens Settings (or presses Ctrl+,)
  --> Density toggle: Comfortable (16px) | Compact (14px) | Large (18px)
        --> Immediately updates <html data-density="..."> without reload
        --> Persists via PATCH /api/learn/v1/preferences
        --> Fallback if offline: localStorage['gi.learn.themePrefs'] + subtle
            "Saved locally — will sync" status dot
```

**Logical CSS properties rule (RTL-safe for future Tamil/Hindi/RTL locales):**
Use `margin-inline-start`, `padding-inline-end`, `border-inline-start-width`,
`inset-inline-end` instead of `left`/`right` across every Learn stylesheet.

---

## 8. Contrast Audit Table (WCAG 2.2 AA Verification)

| Foreground Token | Background Token | Measured Ratio | Requirement | Result |
| :--- | :--- | :--- | :--- | :--- |
| `ink-900` `#0F1B2D` | `surface` `#FFFFFF` | **17.2 : 1** | >= 4.5:1 | PASS |
| `ink-600` `#4A5A70` | `surface` `#FFFFFF` | **7.0 : 1** | >= 4.5:1 | PASS |
| `ink-400` `#7A8798` | `surface` `#FFFFFF` | **3.6 : 1** | Large/decorative only (>=3:1) | PASS* |
| `brand-900` `#0A2A5E` | `brand-50` `#F2F7FE` | **13.1 : 1** | >= 4.5:1 | PASS |
| `brand-700` `#1252B8` | `surface` `#FFFFFF` | **7.1 : 1** | >= 4.5:1 | PASS |
| `portal-accent` `#0B6B9E` | `surface` `#FFFFFF` | **5.8 : 1** | >= 4.5:1 | PASS |
| `portal-accent` `#0B6B9E` | `portal-soft` `#E8F6FD` | **5.3 : 1** | >= 4.5:1 | PASS |
| `#FFFFFF` | `portal-accent` `#0B6B9E` | **5.8 : 1** | >= 4.5:1 | PASS |
| `status-ok` `#0D9488` | `surface` `#FFFFFF` | **3.7 : 1** | Pair with dark text `#0F766E` (5.4:1) | PASS* |
| `status-warn` `#D97706` | `surface` `#FFFFFF` | **3.2 : 1** | Pair with `#92400E` text (7.1:1) | PASS* |
| `status-danger` `#DC2626` | `surface` `#FFFFFF` | **4.8 : 1** | >= 4.5:1 | PASS |

> **Rule for `*` tokens:** Never render 12px/14px body text in `ink-400`, `status-ok`, or `status-warn` alone; use `ink-600`, `#0F766E`, or `#92400E` for readable label copy while reserving bright status hexes for borders, icons, and 3px accent stripes. Also never put white text on `--portal-accent-bright` (`#0EA5E9`) — contrast is only 2.7:1.

---

## 9. States Matrix (Empty, Loading, Error, Offline, Reduced Motion)

| State | Theme Rendering Specification |
| :--- | :--- |
| **Loading (Token CSS / Fonts)** | System UI font fallback with matched `size-adjust` metrics to prevent CLS (`< 0.02`); `--brand-50` canvas renders immediately on first paint. |
| **Empty (No custom prefs)** | Applies Learn canonical defaults: `comfortable` 16px, `standard` contrast, `en`, reduced-motion follows OS. |
| **Error (Prefs API 5xx)** | Uses cached `localStorage` prefs; shows non-blocking banner with `request_id`; never falls back to Care styling. |
| **Offline** | Theme tokens & SVGs served from Service Worker cache; user can switch density/contrast locally. |
| **Reduced Motion** | All spring drawers, replay steps, and shimmer sweeps collapse to instant opacity fade (`<= 1ms` transforms); focus transitions remain immediate. |

---

## 10. Keyboard Shortcuts (Display & Accessibility Controls)

| Shortcut | Action | Context |
| :--- | :--- | :--- |
| `Ctrl+,` / `Cmd+,` | Open Learn Display & Accessibility Settings | Global |
| `Ctrl+Shift+H` | Toggle High-Contrast & Projector Mode | Global |
| `Ctrl+Alt+=` / `-` | Cycle Comfortable (16px) / Large (18px) / Compact (14px) | Global |
| `Escape` | Close topmost popover/sheet, returning focus to trigger | Overlay open |

---

## 11. Backend API & Learning Service Mapping

| UI Capability | Endpoint | Notes |
| :--- | :--- | :--- |
| Load learner theme & reading level | `GET /api/learn/v1/preferences` | New Learning State Service (#3 in UX Plan Sec 12) |
| Save theme/accessibility prefs | `PATCH /api/learn/v1/preferences` | Validates enum values; writes audit event |
| Confirm portal token scope | `GET /me` (existing `auth.py`) | Returns `role: "student"` to lock `data-portal="learn"` |
| Locale & glossary token labels | `GET /api/learn/v1/i18n/{locale}` | New Glossary/Concept Content API (#11) |
| Synthetic-only check | `is_synthetic_family` flag | Server returns `E_SCOPE` if student requests non-synthetic data |

---

## 12. Anti-Patterns (Strictly Forbidden in Learn)

1. **No Rainbow Gamification Palette:** Never introduce neon purples, electric pinks, or candy-orange XP bars that break the calm blue-white epistemic brand.
2. **No Dark-Mode-Only "Hacker" Aesthetic:** Keep white/ice-blue daylight surfaces as default; clinical & genetic education favors high legibility and print fidelity.
3. **No White Text on `#0EA5E9`:** Sky-bright `#0EA5E9` is for focus rings, progress arcs, hover borders, and glowing indicator dots — NEVER a solid button fill behind white copy.
4. **No Red-as-Shame in Practice Mode:** Wrong hypotheses use neutral slate or amber ("Unsupported — let's check why"), reserving `#DC2626` strictly for system errors, security blocks, and impossible Mendelian violations marked clearly as learning feedback.
5. **No Blur Over Hatch Patterns:** Applying glassmorphism over `unknown` nodes turns hatched grey-blue into blurry solid grey — breaking the core invariant.
6. **No Hardcoded `left`/`right` Layout Rules:** Breaks RTL safety for planned multilingual expansions.
7. **No Unstyled `tabular-nums` Omission:** Jumping percentages during live posterior peeling erode learner trust in numerical rigor.
8. **No Hiding `SYNTHETIC DATA` Pill:** Even in screenshots or compact viewports, the synthetic provenance indicator stays visible or pinned in the header.
9. **No Arbitrary Font Sizes Outside Scale:** Stick to `12 / 14 / 16 / 20 / 24 / 32` — never invent `13px`, `15px`, or `17.5px` ad-hoc sizes.
10. **No Decorative Confetti:** Celebrations use restrained sky-cyan mastery ring sweeps (`<= 400ms`), never floating balloons or cartoon fireworks.

---

## 13. Design QA Sign-Off Checklist

- [ ] `<html data-portal="learn">` sets `--portal-accent: #0B6B9E`, `--portal-accent-bright: #0EA5E9`, `--portal-soft: #E8F6FD`.
- [ ] All body prose renders at `16px / 1.55` in Comfortable mode; `JetBrains Mono` renders HGVS strings & function IDs.
- [ ] Unknown (`◌` + hatch) visually distinct from Absent (`○`) in both standard, high-contrast, grayscale, and print views.
- [ ] Focus ring (`#0EA5E9` + 4px glow halo) clearly visible on every interactive control via keyboard tab sweep.
- [ ] All 11 contrast pairings verified >= 4.5:1 for normal text (or paired dark ink for status tokens).
- [ ] `prefers-reduced-motion: reduce` disables spring overshoot and shimmer movement.
