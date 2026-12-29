# 20 — Responsive Design, Accessibility, Global States & Complete Backend Map

```text
====================================================================================================
 DOCUMENT  : 20_responsive_accessibility_states_and_backend_map.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo") — Cross-Cutting System Contract
 SCOPE     : All 11 Learn routes (/learn/*) + Tutor Dock + Shared Shell
 DATA MODE : SYNTHETIC DATA ONLY (hard server & client enforcement)
 STANDARDS : WCAG 2.2 AA · Responsive 320px–1920px+ · RTL-ready logical CSS · Reduced-motion safe
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose of This Document

Documents `11–19` specify individual GenInherit Learn screens. This closing contract locks **every cross-cutting engineering guarantee** so the frontend team, backend team, and QA can build `/learn/*` as one cohesive, resilient, accessible system with **zero hidden promises**:
1. Complete **Responsive Matrix** (`320px` phone through `1920px` widescreen).
2. **WCAG 2.2 AA Audit Matrix** & contrast verification table for every Learn token.
3. **Unified State Matrix** (empty, loading, degraded deterministic mode, error, SSE disconnect, offline, exam lockout, reduced motion).
4. **Master Keyboard Shortcut Map** across the entire Learn portal (zero collisions!).
5. **Complete Route-to-Backend API Map** separating **existing `Phase-3_Backend` endpoints** from **new Learning-Service additions** (UX Plan §12).
6. **Global Anti-Patterns & Launch Gate Checklist**.

---

## 2. Locked Design System Reference (Learn Sky-Cyan Hue Shift)

| Token | Hex | Primary Usage | Contrast on `#FFFFFF` | Contrast on `#F2F7FE` |
| :--- | :---: | :--- | :---: | :---: |
| `brand-900` | `#0A2A5E` | Headings, primary text on tint | `13.4:1` (AAA) | `12.5:1` (AAA) |
| `brand-700` | `#1252B8` | Primary actions, active nav, `●` glyph | `6.9:1` (AA+) | `6.4:1` (AA) |
| `brand-500` | `#2F7BEA` | Links, focus rings, chart series | `4.1:1` (UI/Large) | `3.8:1` (UI/Large) |
| `brand-200` | `#C9DEFB` | Selected rows, soft borders | decorative | decorative |
| `brand-50` | `#F2F7FE` | Page tint, subtle panels | background | background |
| `surface` | `#FFFFFF` | Cards, inputs, reading surfaces | surface | — |
| `ink-900` | `#0F1B2D` | Body prose | `16.9:1` (AAA) | `15.7:1` (AAA) |
| `ink-600` | `#4A5A70` | Secondary labels, captions | `6.9:1` (AA+) | `6.4:1` (AA) |
| `ink-400` | `#7A8798` | Disabled / decorative metadata only* | `3.6:1` (*large/icons only) | — |
| `line` | `#DCE5F1` | 1px hairlines, dividers | decorative | decorative |
| `status-ok` | `#0D9488` | Success borders / icons (`#0F766E` for 14px text = `5.4:1`) | `3.7:1` (UI) | `5.4:1` text |
| `status-warn` | `#D97706` | Warnings, `◐` zigzag (`#92400E` for text = `7.1:1`) | `3.2:1` (UI) | `7.1:1` text |
| `status-danger` | `#DC2626` | Blocking errors (`#B91C1C` for 14px text = `6.5:1`) | `4.8:1` (AA) | `4.5:1` (AA) |
| `--portal-accent` | `#0B6B9E` | **Learn** buttons, active tabs, accent links | `5.9:1` (AA) | `5.5:1` (AA) |
| `--portal-accent-bright` | `#0EA5E9` | Hover/selection highlights, ribbon segments | `2.8:1` (UI/fill) | — |
| `--portal-soft` | `#E8F6FD` | **Learn** active callouts, sim banner tint | tint bg | — |

> **Text-Contrast Rule:** Never place `#7A8798` (`ink-400`) on white for readable prose smaller than `18px`; use `ink-600` (`#4A5A70`, `6.9:1`) for all micro-copy, timestamps, and hints. Similarly, pair `#0D9488`/`#D97706` UI accents with darkened foreground ink tokens inside alert cards.

### 2.1 Typography Scale & Density Lock

- **UI / Prose:** `Inter`, `IBM Plex Sans`, system-ui (`16px` Comfortable default in Learn; line-height `1.55–1.65`; measure `65–72ch`).
- **Code / IDs / HGVS / Numbers:** `JetBrains Mono` with `font-variant-numeric: tabular-nums` on every probability, timer, Brier score, memory readout, and confidence bin.
- **Scale:** `12px` (badges/captions) · `14px` (code/dense tables) · `16px` (body default) · `20px` (card titles) · `24px` (section headers) · `32px` (page H1).

---

## 3. Master Responsive Layout Matrix (All 11 Learn Routes)

```text
  Desktop Wide (>=1280px)       Tablet (768px-1279px)          Mobile (320px-767px)
  +---+------------------+---+  +---+----------------------+   +-------------------------+
  | S | TOP BAR          | D |  | I | TOP BAR              |   | [=] Learn [SYNTH] [AK]  |
  | I |------------------| O |  | C |----------------------|   |-------------------------|
  | D |                  | C |  | O |                      |   |  Single-column scroll   |
  | E |  MAIN CANVAS     | K |  | N |  MAIN CANVAS         |   |  >= 44px touch targets  |
  |   |  (split panes)   |   |  |   |  (drawer overlays)   |   |  Bottom nav (5 tabs)    |
  +---+------------------+---+  +---+----------------------+   +-------------------------+
```

| Route | Desktop (`>= 1280px`) | Tablet (`768–1279px`) | Mobile (`320–767px`) |
| :--- | :--- | :--- | :--- |
| `/learn/home` | 2-col dashboard + right calibration rail | 2-col balanced grid | 1-col stack; Daily Problem first |
| `/learn/path` | Interactive branching map + side lesson drawer | Scrollable vertical map | Linear accordion skill list |
| `/learn/cases/:id` | Split Pedigree `55%` \| Worksheet `45%` | Pedigree top / Worksheet bottom | Tabbed `[Pedigree] [Worksheet]` + sticky Check bar |
| `/learn/gym` | 3-col hub; split active drill stage | 2-col hub; stacked active drill | 1-col cards; swipeable zoom pedigree |
| `/learn/whatif` | Pedigree + Controls \| Diff + Ribbon | Stacked Pedigree / Controls | Accordion controls + `44px` tall touch ribbon |
| `/learn/builder` | 3-col (`Palette \| Canvas \| Linter`) | Top bar palette + overlay drawer | **Accessible Tree Table default** + SVG preview tab |
| `/learn/quiz` | Centered `780px` stage + Forecast rail | Centered card + top forecast strip | Full-bleed card; `2×2` thumb SRS rating grid |
| `/learn/code` | 3-col (`Templates \| Cells \| Parity`) | Dropdown templates + overlay drawer | Read/tweak/run focus; `"Best on desktop"` soft note |
| `/learn/concepts` | `68ch` prose + sticky TOC/bridges | Full-width + collapsible TOC | 1-col + scrollable A–Z chips |
| `/learn/progress` | 4-col KPI + 2-col Radar/Calibration | 2-col KPI + stacked charts | Data Tables promoted cleanly above radial SVGs |
| `/learn/notebook` | Split List (`460px`) \| Preview | Narrow List (`340px`) \| Sheet | Master-detail page push navigation |
| `Tutor Dock` | `420px` right dock / Full-Page option | `380px` translucent overlay | Full-screen `100dvh` sheet above soft keyboard |

---

## 4. WCAG 2.2 AA Cross-Cutting Audit Matrix

| Criterion | Learn Implementation Guarantee | Verification Method |
| :--- | :--- | :--- |
| **1.1.1 Non-text Content** | Every SVG pedigree, Sensitivity Ribbon, Radar, Calibration Curve, and Matplotlib plot carries `aria-label` + **Data Table Toggle**. | Automated axe + manual NVDA/VoiceOver pass |
| **1.4.1 Use of Color** | All 6 epistemic states use **distinct shape + fill/hatch/stroke + label** (`●`, `○`, `◌` hatched, `◐` zigzag, half-fill+bar, `⬚` dashed). | Greyscale + deuteranopia filter check |
| **1.4.3 Contrast (Minimum)** | Normal text `>= 4.5:1`, large text & UI components `>= 3:1` (verified in Section 2 table). | Automated contrast audit |
| **1.4.10 Reflow** | Zero 2D page scrolling at `320px` width / `400%` zoom (only internal zoomable pedigree/code scroll containers allowed). | Playwright 320px viewport sweep |
| **2.1.2 No Keyboard Trap** | Code Lab editor advertises `Escape` then `Tab` exit; Tutor Dock restores focus on dismiss. | Keyboard-only E2E walkthrough |
| **2.4.7 / 2.4.11 Focus Visible** | Global `2px solid #2F7BEA` outline with `2px` offset; sticky bars never obscure focused items (`scroll-padding-top: 72px`). | Tab-order visual audit |
| **2.5.7 Dragging Movements** | Pedigree Builder linking & Sensitivity Ribbon dragging have non-pointer alternatives (`Add Child/Link` forms + `Arrow` keys). | Touch/keyboard E2E |
| **2.5.8 Target Size (Min)** | All buttons, chips, and pedigree node invisible hitboxes are `>= 44×44px` (`32px` min on desktop dense alphabet chips). | Computed bounding-box check |
| **4.1.3 Status Messages** | `PonderingPanel`, grading verdicts, tipping points, and cell completions use throttled `aria-live="polite"` regions. | Screen-reader transcript test |
| **2.3.3 Reduced Motion** | `@media (prefers-reduced-motion: reduce)` kills pulses, shakes, ribbon tweens, and 3D flips globally. | OS reduced-motion emulation |

---

## 5. Unified Cross-Portal State & Failure Matrix

| Condition | Banner / Visual Treatment | User Action Offered | Hard Safety Guarantee |
| :--- | :--- | :--- | :--- |
| **SSE run in progress** | `PonderingPanel` headline (coaching phrase) + elapsed timer | `[Cancel]` always visible | Partial unverified conclusions never rendered |
| **Degraded (LLM offline)** | Amber banner: `"Deterministic mode: calculations are live; narrative coaching is limited."` | Engine checks, Gym, What-If, Code Lab still work 100%! | Never fabricates narrative fallback |
| **Required step fails** | Plain failure card + monospace `request_id` | `[Retry]` preserving user inputs | Zero partial result shown as final |
| **SSE disconnects** | Silent auto-reconnect w/ `Last-Event-ID`; amber dot after `8 s` | Manual `[Reconnect]` button | Idempotent replay — zero duplicate steps |
| **Case version drifted** | `"Record updated (saved v2 · now v3)"` badge | `[Open Current]` / `[Compare]` | Historical snapshot preserved read-only |
| **Offline (PWA cached)** | Top slim slate bar: `"Offline — read-only history & local tools active"` | Glossary, cached drafts, Builder lint & cached WASM Code Lab stay usable! | Grading/sync queues cleanly in IndexedDB |
| **Exam lockout active** | Slate-blue shield (`"Exam Mode — hints & coaching locked"`) | Glossary lookup & UI help only | **Server enforces HTTP `403`** on hints/checks |
| **WASM timeout / OOM** | Recovery card: `"Worker cleanly restarted (0 MB leaked)"` | Edit code & re-run | Student cell source never lost |
| **Auth expiring (2 min)** | Calm dialog with silent refresh + countdown | `[Stay Signed In]` | Composer & builder drafts autosaved |
| **Non-synthetic ID probe** | HTTP `403` clean redirect message | `[Return to Case Library]` | Zero clinical/Care-portal data leakage |

---

## 6. Global Keyboard Shortcut Map (Conflict-Free Registry)

| Shortcut | Scope | Action | Collision Check |
| :--- | :--- | :--- | :--- |
| `Ctrl+K` | Global | Command Palette (pages, synthetic cases, concepts, slash commands) | Universal |
| `Ctrl+/` | Global | Toggle Socratic Tutor Dock | Universal |
| `Ctrl+Shift+/` | Global | Toggle Tutor Dock ↔ Full-Page Tutor | Universal |
| `Escape` | Global | Dismiss modal / popover / autocomplete / editor focus (stacked) | Universal |
| `T` | Any visual / chart | Toggle accessible Data Table view (`ChartFrame` / Pedigree) | Safe (ignored inside inputs) |
| `S` | Gym / What-If / Quiz | Save current item / explanation to `/learn/notebook` | Safe (ignored inside inputs) |
| `H` | Gym / Quiz / Case | Request next Hint Ladder rung (when not in Exam mode) | Safe (ignored inside inputs) |
| `Ctrl+Enter` | Forms / Code / Chat | Primary submit (`Check`, `Run cell`, `Send`) | Consistent verb everywhere |
| `Shift+Enter` | Code Lab | Run cell & advance to next cell | Scoped to editor |
| `Ctrl+Z` / `Ctrl+Shift+Z` | Builder / What-If | Undo / Redo edit stack | Scoped to workspace |

---

## 7. Complete Backend API & Learning-Service Map

### 7.1 Existing `Phase-3_Backend` Endpoints Reused (Live in `openapi.snapshot.json`)

| Endpoint | Learn Screens Using It | Core Function Binding |
| :--- | :--- | :--- |
| `POST /v1/auth/token`, `/refresh`, `GET /v1/me` | Login, Portal Guard (`role=student`), top-bar role badge | Role policy enforcement |
| `GET /v1/registry` | Gym, Builder (`R9`), Concepts, Tutor (`[Why?]` names) | Metadata for 105 functions |
| `GET /v1/families` | Case Library (`/learn/cases`, synthetic filter enforced) | Read-only synthetic list |
| `GET /v1/families/{id}/pedigree` | Case Studio, Gym, What-If, Builder templates, Code Lab | `PedigreeSpec` (`F091`) |
| `GET /v1/families/{id}/ledger` | Provenance & assay scope chips across Learn | Observed records & tiers |
| `GET /v1/families/{id}/insights` | Case Studio hints, pattern tags | Detectors `P01–P16` |
| `GET /v1/families/{id}/versions` | Notebook drift badge, What-If baseline badge | Immutable ledger versions |
| `GET /v1/families/{id}/graph` | Case Studio / Tutor relationship explanations | Evidence graph |
| `POST /v1/conversations` & `/{id}/messages` | Socratic Tutor Dock & Full-Page | Thread persistence |
| `POST /v1/conversations/{id}/runs` | Socratic Tutor deterministic check runs | Orchestrator (`F050–F103`) |
| `GET /v1/runs/{run_id}/events` | `PonderingPanel` live SSE trace stream | `plan.created`, `step.*` |
| `POST /v1/runs/{run_id}/cancel` | Cancel button in Tutor / sweeps | Clean cancellation |
| `POST /v1/runs/{run_id}/clarify` | Inline clarification chips in Tutor | Interactive disambiguation |
| `GET /v1/claims/{claim_id}/provenance` | Provenance popovers everywhere | `F102`, `F103` claim trail |

### 7.2 New Learning-Service Endpoints Required (UX Plan §12 Extensions)

| # | Method & Path | Screen(s) | Responsibility & Security Note |
| :-: | :--- | :--- | :--- |
| 1 | `GET /v1/learn/gym/catalog` | Gym Hub (11) | 6 drill families, mastery %, unlocked tiers (answers stripped) |
| 2 | `POST /v1/learn/gym/sessions` | Gym (11) | Generates ordered synthetic micro-drill sets |
| 3 | `POST /v1/learn/gym/attempts` | Gym (11) | Evaluates selection + confidence vs `F050/F051/F053/F060` |
| 4 | `POST /v1/learn/whatif/evaluate` | What-If (12) | Wraps `F089` on **non-persistent copy** (`isPersistent: false`) |
| 5 | `POST /v1/learn/whatif/sweep` | What-If (12) | **New Sweep fn (§12.2):** bounded grid (`<= 25 pts`, `<= 3 s`) |
| 6 | `GET /v1/learn/whatif/presets` | What-If (12) | Curated pedagogical perturbation presets |
| 7 | `GET/PUT /v1/learn/builder/drafts/{id}` | Builder (13) | Saves synthetic builder graphs with PHI heuristic strip |
| 8 | `POST /v1/learn/builder/validate` | Builder (13) | Server-side authoritative `R1–R9` + `F050` validation |
| 9 | `POST /v1/learn/builder/drafts/{id}/export-case` | Builder (13) | Promotes valid draft into private synthetic Case Studio item |
| 10 | `GET /v1/learn/srs/summary` | Quiz (14), Home | Due queue, Repair lane count, 7-day forecast, retention % |
| 11 | `POST /v1/learn/quiz/sessions` & `/attempts` | Quiz (14) | Diagnostic/adaptive/exam-readiness items + grading |
| 12 | `POST /v1/learn/srs/review` | Quiz (14) | FSRS schedule commit (`1–4`); enforces `Easy` lock |
| 13 | `GET /v1/learn/code/templates` & `/notebooks/{id}` | Code Lab (15) | Template manifests + notebook JSON (**no code exec on server!**) |
| 14 | `POST /v1/learn/code/verify-parity` | Code Lab (15) | Numeric parity check against `F051/F053/F060` (values only) |
| 15 | `GET /v1/learn/concepts`, `/{slug}`, `/glossary` | Concepts (16) | Versioned, i18n-keyed concept & A–Z glossary API |
| 16 | `GET /v1/learn/hint-budget` & `POST /tutor/hints` | Tutor (17) | Atomic token accounting + **server-side Exam lockout (`403`)** |
| 17 | `GET /v1/learn/progress` & `POST /export` | Progress (18) | Mastery, Radar, Calibration ECE/Brier, hashed PDF/JSON export |
| 18 | `GET/POST/PATCH/DELETE /v1/learn/notebook/entries` | Notebook (19) | Sanitized SVG archive, tags, personal notes, bulk export |

### 7.3 Explicit Architectural Boundary (Student WASM vs Research Container)

```text
  GenInherit LEARN (/learn/code)            GenInherit RESEARCH (/research/code)
  +-------------------------------+         +-----------------------------------+
  | Browser WebAssembly (Pyodide) |         | Server-Side Container Sandbox     |
  | Dedicated Web Worker          |         | Function family F106-F108         |
  | Synthetic JSON ONLY           |         | De-identified cohort aggregates   |
  | 10s wall / 256MB RAM / No net |         | Suppression checks (<5 hidden)    |
  | Zero server Python execution! |         | Dedicated threat model & ADR      |
  +-------------------------------+         +-----------------------------------+
```

---

## 8. Global Performance Budgets

| Metric | Target | Enforcement |
| :--- | :---: | :--- |
| Initial route shell LCP (non-WASM pages) | `< 1.8 s` | Code-split per route; preload Inter/JetBrains Mono |
| Cumulative Layout Shift (CLS) | `< 0.05` | Reserved skeleton sizes for charts, cards & pedigrees |
| Interaction to Next Paint (INP) | `< 150 ms` | Debounced R1–R9 lint (`120 ms`) & sweep scrub (`200 ms`) |
| Pyodide WASM cold load | Non-blocking | Notebook prose renders in `< 400 ms`; Worker warms async |
| Local `R1–R9` pedigree validation | `< 25 ms` | Pure TS topological check (no network round-trip) |
| Offline first-load shell | `< 2 s` | Service Worker precaches shell, glossary & epistemic assets |

---

## 9. Cross-Portal Anti-Patterns (Final Gate)

1. **Never** leak real patient data, Care-portal families, or clinical diagnoses into any `/learn/*` endpoint or mock fixture.
2. **Never** hide the persistent `SYNTHETIC DATA` pill on any Learn screen, dialog, or exported PDF/Markdown bundle.
3. **Never** draw `◌` (unknown) visually identical to `○` (verified absent) anywhere — including `16px` inline icons.
4. **Never** trust client-side state alone for `Exam` lockout, Hint Budget tokens, or non-synthetic ID rejection.
5. **Never** replace deterministic biology engine checks (`F050`, `F051`, `F053`, `F060`, `R1–R9`) with ungrounded LLM outputs.
6. **Never** send arbitrary student Python code to backend servers — keep Code Lab 100% browser WASM.
7. **Never** gate learning progression on speed, raw login counts, or public leaderboards; measure **calibrated reasoning** and **misconception recovery**.
8. **Never** present a bare percentage without confidence bounds (`[low–high]`) or sample count (`n`), especially on `n < 5` calibration bins.

---

## 10. Pre-Launch Acceptance Sign-Off (Definition of Done for `/learn/*`)

- [ ] **Design System Parity:** Verified sky-cyan accent shift (`#0B6B9E`, `#0EA5E9`, `#E8F6FD`) harmonizes with Care & Research blue-white tokens.
- [ ] **Epistemic Integrity:** Greyscale & deuteranopia screenshots confirm all 6 glyphs are unmistakably distinguishable across every screen.
- [ ] **Security Gate:** Penetration check confirms `student` role receives `403` on `/care/*`, `/research/*`, real family IDs, and `Exam`-locked `/hints`.
- [ ] **WASM Sandbox Audit:** Verified zero outbound network requests from Pyodide Worker; `while True` cleanly terminates at `10 s`.
- [ ] **Accessibility Audit:** Zero critical/serious axe-core issues; full keyboard-only pass completed across Docs 11–19.
- [ ] **Offline & Degraded Mode:** Tested disconnecting LLM (deterministic banner works) and disconnecting Wi-Fi (cached Glossary, Builder, Notebook & WASM Code Lab stay usable).
- [ ] **i18n Audit:** Zero hardcoded UI strings outside message catalogs; RTL smoke test (`dir="rtl"`) passes with CSS logical properties.
- [ ] **Synthetic Watermark Audit:** Every export (`.ipynb`, `.md`, `.json`, printable PDF) includes `SYNTHETIC DATA ONLY` provenance footer.

---

## 11. Shared Tailwind Token Preset (`tailwind.learn.preset.ts`)

Every component across Documents `11–19` consumes this single locked token configuration so the sky-cyan **Learn** portal cannot drift away from the shared **GenInherit** blue-white foundation:

```ts
// tailwind.learn.preset.ts
export const learnThemePreset = {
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
          'ok-ink': '#0F766E',
          warn: '#D97706',
          'warn-ink': '#92400E',
          danger: '#DC2626',
          'danger-ink': '#B91C1C',
        },
        portal: {
          accent: '#0B6B9E',
          bright: '#0EA5E9',
          soft: '#E8F6FD',
        },
      },
      fontFamily: {
        sans: ['Inter', 'IBM Plex Sans', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      borderRadius: {
        card: '10px',
        ctrl: '8px',
      },
      fontSize: {
        xs: ['12px', { lineHeight: '1.4' }],
        sm: ['14px', { lineHeight: '1.5' }],
        base: ['16px', { lineHeight: '1.6' }],
        lg: ['20px', { lineHeight: '1.35' }],
        xl: ['24px', { lineHeight: '1.25' }],
        '2xl': ['32px', { lineHeight: '1.2' }],
      },
    },
  },
};
```

### 11.1 Global Reduced-Motion & Print Guard CSS

```css
/* Applied once in app-shell.css */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

/* Global Focus Ring (WCAG 2.4.7 & 2.4.11) */
:focus-visible {
  outline: 2px solid #2F7BEA;
  outline-offset: 2px;
}

html {
  scroll-padding-top: 72px; /* prevents sticky top bar from hiding focused targets */
}
```

---

## 12. Shared Epistemic SVG Pattern Definitions (`<EpistemicSvgDefs />`)

Mounted exactly once inside the root Learn layout so every pedigree, quiz card, concept widget, What-If ribbon, and calibration low-`n` bin shares **identical** hatch/zigzag patterns:

```html
<svg width="0" height="0" aria-hidden="true" focusable="false" class="sr-only">
  <defs>
    <!-- Unknown (◌): subtle 45° grey-blue diagonal hatch — NEVER confused with absent (○)! -->
    <pattern id="geninherit-unknown-hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="8" height="8" fill="#F3F6FA" />
      <line x1="0" y1="0" x2="0" y2="8" stroke="#94A3B8" stroke-width="2" />
    </pattern>

    <!-- Conflicting (◐): amber zigzag border accent -->
    <pattern id="geninherit-conflict-split" width="16" height="16" patternUnits="userSpaceOnUse">
      <rect width="8" height="16" fill="#FFFFFF" />
      <rect x="8" width="8" height="16" fill="#FEF3C7" />
    </pattern>

    <!-- Inferred: smooth blue-to-white posterior gradient -->
    <linearGradient id="geninherit-inferred-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#2F7BEA" />
      <stop offset="50%" stop-color="#2F7BEA" />
      <stop offset="50%" stop-color="#FFFFFF" />
      <stop offset="100%" stop-color="#FFFFFF" />
    </linearGradient>

    <!-- Low-n Calibration Bin (n < 5) -->
    <pattern id="geninherit-low-n-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
      <rect width="6" height="6" fill="#FFFFFF" />
      <line x1="0" y1="0" x2="0" y2="6" stroke="#7A8798" stroke-width="1.5" />
    </pattern>
  </defs>
</svg>
```

---

## 13. Approved Learn Thinking / Pondering Vocabulary (Canonical Table)

Only the 10 approved coaching-tone phrases below may appear inside `PonderingPanel` headlines across `/learn/*`:

| # | Approved Phrase | Typical Screen(s) | Engine / Worker Trigger |
| :-: | :--- | :--- | :--- |
| 1 | `Listening` | Socratic Tutor (17) | Parsing composer text, `@mentions`, `#genes` |
| 2 | `Tracing clues` | Case Studio, Tutor (17) | Reading observed evidence & assay scope |
| 3 | `Honing your hint` | Gym (11), Quiz (14), Tutor (17) | Selecting L1 / L2 / L3 hint ladder rung |
| 4 | `Checking the lattice` | Gym (11), What-If (12), Builder (13), Tutor (17) | Executing `F050` falsification rules |
| 5 | `Weighing hypotheses` | What-If (12), Tutor (17) | Scoring competing modes & margins |
| 6 | `Peeling posteriors` | Gym (11), What-If (12), Tutor (17) | Computing `F051` / `F060` probabilities |
| 7 | `Mapping your step` | Gym (11), Quiz (14), Builder (13), Progress (18), Notebook (19) | Diffing student attempt vs engine proof |
| 8 | `Framing feedback` | Gym (11), Quiz (14), Code (15), Tutor (17), Progress (18) | Formatting concise misconception guidance |
| 9 | `Running cell` | Code Lab (15) | Pyodide Web Worker execution |
| 10 | `Verifying against engine` | Gym (11), Builder (13), Code (15), Notebook (19) | Exact scalar / schema / version verification |

> **Style Guard:** Never use clinical/robotic jargon like `"Computing Bayesian graph convergence"`, `"Tokenizing prompt"`, or `"LLM hallucination check"` inside Learn UI copy.

---

## 14. Learning-Service Database Entities (Backend Proposal Overview)

To support new endpoints in Section 7.2 without altering existing Care ledger tables:

| Table Name | Primary Key | Key Columns | Privacy / Retention Rule |
| :--- | :--- | :--- | :--- |
| `learn_gym_sessions` | `session_id` | `user_id`, `family_id`, `tier`, `created_at` | Scoped strictly to `user_id` |
| `learn_attempts` | `attempt_id` | `user_id`, `source`, `item_id`, `correct`, `confidence_pct`, `brier_delta`, `error_code`, `hints_used` | Feeds Radar & Calibration Curve |
| `learn_srs_cards` | `(user_id, card_id)` | `stability_days`, `ease_factor`, `due_at`, `state`, `error_code` | FSRS scheduler state |
| `learn_hint_ledger` | `event_id` | `user_id`, `date_utc`, `delta`, `reason` (`hint_l1`/`earn_back`) | Atomic budget accounting |
| `learn_builder_drafts` | `draft_id` | `user_id`, `title`, `graph_json`, `lint_summary`, `exported_case_id` | Synthetic-only; PHI-scanned |
| `learn_code_notebooks` | `notebook_id` | `user_id`, `template_id`, `cells_json`, `updated_at` | Max 1 MB; **no server execution** |
| `learn_notebook_entries` | `entry_id` | `user_id`, `kind`, `snapshot_json`, `sanitized_svg`, `personal_note`, `tags[]`, `pinned` | XSS-sanitized SVG allow-list |
| `learn_exam_windows` | `window_id` | `user_id`, `exam_id`, `locked_until`, `submitted_at` | Server source of truth for `403` lockout |

---

## 15. Offline Caching & Service Worker Strategy

| Asset / Data Class | Cache Strategy | Max TTL / Cap | Offline Behavior |
| :--- | :--- | :--- | :--- |
| App Shell JS/CSS/Fonts | `Cache-First` (versioned) | Next deploy | Instant load |
| Epistemic SVG defs + Core Glossary (`R1–R9`) | `Precache` | App bundle | **100% offline** |
| Pyodide WASM + NumPy/Matplotlib wheels | `Cache-First` (opt-in on first Code Lab visit) | ~45 MB cap | **100% offline Code Lab!** |
| Pedigree Builder Drafts | `IndexedDB` + background sync | 100 drafts | Full draw + local lint |
| Due Quiz Queue (up to 20 cards) | `Network-First` w/ IDB fallback | 48 h | Study + queue grades offline |
| Progress Summary & Notebook (last 20) | `Stale-While-Revalidate` | 7 days | Read-only + local note edits |
| Socratic Tutor / What-If Server Sweeps | `Network-Only` | — | Cleanly disabled w/ explanation |

---

## 16. Recommended Implementation Order (Aligned with UX Plan §13 Phase U4)

```text
  Stage 1 (Core Reuse) : Lock learnThemePreset + <EpistemicSvgDefs /> + PonderingPanel + ChipComposer
  Stage 2 (Practice)   : Build Gym (11) -> What-If Lab + Sweep (12) -> Quiz & FSRS (14)
  Stage 3 (Authoring)  : Build Concepts (16) -> Pedigree Builder R1-R9 (13) -> Notebook (19)
  Stage 4 (AI & Meta)  : Wire Socratic Tutor + Hint Ladder + Exam Lockout (17) -> Progress (18)
  Stage 5 (WASM Lab)   : Ship Code Lab Pyodide Worker + Parity Check (15)
  Stage 6 (Hardening)  : Full WCAG 2.2 AA sweep, RTL test, offline PWA audit, 403 security pentest
```

---

## 17. Cross-Cutting Telemetry Namespace (Zero-PII Analytics Contract)

All Learn events emit through a single typed wrapper (`trackLearnEvent`) that enforces **zero free-text user input, zero email/name fields, and zero clinical identifiers**:

| Prefix | Source Spec | Example Events | Retention Window |
| :--- | :--- | :--- | :---: |
| `learn.gym.*` | Doc 11 | `session_started`, `attempt_checked`, `hint_requested`, `drill_completed` | 180 d (rolled up) |
| `learn.whatif.*` | Doc 12 | `mutation_applied`, `ribbon_scrub_committed`, `predict_first_checked`, `snapshot_saved` | 180 d |
| `learn.builder.*` | Doc 13 | `node_added`, `lint_violation_triggered`, `quick_fix_applied`, `exported_to_case` | 180 d |
| `learn.quiz.*` / `learn.srs.*` | Doc 14 | `attempt_submitted`, `grade_committed`, `misconception_repaired`, `offline_sync_flushed` | 365 d (SRS history) |
| `learn.codelab.*` | Doc 15 | `kernel_ready`, `cell_executed`, `cell_timeout`, `parity_checked`, `notebook_exported` | 180 d |
| `learn.concepts.*` | Doc 16 | `article_opened`, `level_changed`, `widget_toggled`, `glossary_searched` | 180 d |
| `learn.tutor.*` | Doc 17 | `dock_toggled`, `ask_first_answered`, `hint_unlocked`, `why_step_opened`, `exam_lock_blocked` | 180 d |
| `learn.progress.*` | Doc 18 | `viewed`, `radar_spoke_clicked`, `calibration_table_toggled`, `export_generated` | 365 d |
| `learn.notebook.*` | Doc 19 | `entry_saved`, `note_edited`, `exported`, `flashcard_created` | 180 d |

### 17.1 Automated CI Gates Before Any `/learn/*` PR Merges

```text
  [1] token-audit      : Fails if hardcoded hex outside learnThemePreset appears in src/learn/**
  [2] epistemic-check  : Fails if unknown node glyph omits `geninherit-unknown-hatch` pattern
  [3] axe-wcag-22      : Runs Playwright + axe-core across Docs 11-19 at 1280px & 320px viewports
  [4] wasm-csp-test    : Asserts zero outbound network calls inside Pyodide Worker on `import requests`
  [5] exam-lock-api    : Asserts HTTP 403 on `/v1/learn/tutor/hints` while `exam_window` is active
  [6] synth-guard      : Asserts HTTP 403 when non-synthetic family ID is passed to Learn endpoints
  [7] i18n-extract     : Verifies 0 unwrapped UI strings in Learn JSX components
  [8] bundle-budget    : Enforces LCP < 1.8s & initial non-WASM chunk < 220 KB gzipped
```

---

## 18. Complete Learn Spec Index (Files 11–20)

| File | Route / Scope | Primary Signature Component |
| :--- | :--- | :--- |
| [11_reasoning_gym_micro_drills.md](./11_reasoning_gym_micro_drills.md) | `/learn/gym` | Clickable Mini-Pedigree + Confidence Check |
| [12_what_if_lab_and_sensitivity_ribbon.md](./12_what_if_lab_and_sensitivity_ribbon.md) | `/learn/whatif` | Non-Persistent Diff + **Sensitivity Ribbon** |
| [13_pedigree_builder_and_live_r1_r9_linter.md](./13_pedigree_builder_and_live_r1_r9_linter.md) | `/learn/builder` | NSGC Grid Canvas + **Live R1–R9 Linter** |
| [14_quiz_review_and_spaced_repetition.md](./14_quiz_review_and_spaced_repetition.md) | `/learn/quiz` | FSRS Queue + Misconception Repair Lane |
| [15_code_lab_wasm_python_notebooks.md](./15_code_lab_wasm_python_notebooks.md) | `/learn/code` | **Pyodide WASM Worker** + Engine Parity |
| [16_concepts_encyclopedia_and_interactive_glossary.md](./16_concepts_encyclopedia_and_interactive_glossary.md) | `/learn/concepts` | 3-Level Prose + Interactive Mini-Pedigrees |
| [17_socratic_tutor_chat_and_hint_ladder.md](./17_socratic_tutor_chat_and_hint_ladder.md) | Dock (`Ctrl+/`) | Ask-First Loop + **3-Level Hint Ladder** |
| [18_my_progress_misconception_radar_and_calibration.md](./18_my_progress_misconception_radar_and_calibration.md) | `/learn/progress` | **Misconception Radar** + Calibration Curve |
| [19_notebook_saved_explanations_and_export.md](./19_notebook_saved_explanations_and_export.md) | `/learn/notebook` | Provenance Vault + Multi-Format Export |
| **20_responsive_accessibility_states_and_backend_map.md** | All `/learn/*` | Cross-Cutting System & API Contract |

---

*End of GenInherit Learn UI/UX Design Specifications (Documents 11–20).*
