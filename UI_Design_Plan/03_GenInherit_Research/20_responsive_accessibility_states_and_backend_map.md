# 20 — Responsive Breakpoints, Accessibility, System States & Backend Map

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Scope:** Cross-portal engineering contract covering Files `01`–`19`  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose

This capstone specification guarantees that every route inside **GenInherit Research** behaves as one cohesive, resilient, WCAG 2.2 AA–compliant, backend-grounded production system — rather than 10 disconnected mockups.

It locks down:
1. **Responsive Layout Matrix** (`360px` phone through `1920px+` ultrawide research workstation).
2. **Global WCAG 2.2 AA & Assistive-Tech Contract** (contrast matrix, epistemic non-color rules, focus management, keyboard map, chart-to-table parity).
3. **Unified System States** (empty, loading, streaming SSE reconnect, error codes, offline cache, reduced motion, forced colors).
4. **Complete End-to-End Backend API Map** explicitly separating **Existing Phase-3 FastAPI (`/v1/*`)**, **Existing Tier-2 Model Server (`serve_model.py` `:9001`)**, and **Proposed Research Service (`/v1/research/*`)**.
5. **Performance Budgets, Telemetry Events & Security/Privacy Verification Matrix**.

---

## 2. Responsive Breakpoint Matrix

| Tier | Width | Shell Grid | Left Rail / Filters | Right Inspector / Copilot | Data Tables & Plots |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Ultrawide** | `>= 1600px` | 3-col fluid (`280px \| 1fr \| 380px`) | Always docked | Always docked (`380px`) | Dual side-by-side plots (Volcano + QQ); full ledger |
| **Desktop** *(Primary)* | `1280px–1599px` | 3-col (`264px \| 1fr \| 320px`) | Docked (`264px`) | Docked (`320px`) | Full interactive plots + virtualized ledger |
| **Laptop / Compact** | `1024px–1279px` | 2-col (`1fr \| 340px` overlay) | Slide-over drawer (`[Filters]`) | Right sheet on selection | Min plot width `560px`; pinned horizontal scroll |
| **Tablet** | `768px–1023px` | Single-col + sticky topbar | Bottom/left drawer | Modal sheet (`400px`) | Plots stack above table; secondary columns collapse |
| **Mobile** *(Read-First)* | `< 768px` (`360px` min) | Single-col + bottom tab bar | Full-screen sheet | Full-screen sheet | Plots convert to summary cards + spark CIs; Code Studio switches to read-only viewer |

### Mobile (`360px`) Wireframe — Observatory / Model Lab Fallback

```text
+-----------------------------------+
| [=] Research  [k>=5]  [Copilot]   |
+-----------------------------------+
| Pattern Observatory · SWP-884     |
| Recipe: 8f31c9a20b  [● Sealed]    |
| 38/1,248 pass BH q<0.05 (14 mask) |
+-----------------------------------+
| [Filters (5)]  [View: Cards v]    |
+-----------------------------------+
| PKD1 x Renal Cyst           [AD]  |
| log2OR +2.68  [2.0 .. 3.3]        |
| q_BH: 1.40e-08 ●   Stab: 0.96     |
| [● 61% | ○ 26% | ◌ 13%]           |
+-----------------------------------+
| HTT x Chorea                [AD]  |
| log2OR +3.12  [2.4 .. 3.8]        |
| q_BH: 2.00e-07 ●   Stab: 0.94     |
+-----------------------------------+
| [//] Suppressed Cell (k<5)        |
| 14 cells hidden for anonymity.    |
+-----------------------------------+
| (Patterns) (Analyses) (Lab) (More)|
+-----------------------------------+
```

> **Mobile Honesty Rule:** Complex multi-cell authoring (`Code Studio`, `Sweep Matrix Composer`, `Journal Figure Millimeter Layout`) renders in **read + inspect + approve mode** on `< 768px` with a calm banner: *"Full interactive editing optimized for desktop (≥ 1024px)."* No cramped unusable 360px IDE!

---

## 3. Exact Responsive CSS Custom Properties

```css
/* src/styles/research-layout.css */
:root {
  /* Locked Core Palette */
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
  --status-ok:     #0D9488;
  --status-warn:   #D97706;
  --status-danger: #DC2626;

  /* Research Portal Accent */
  --portal-accent:        #2D3A8C;
  --portal-accent-bright: #4F46E5;
  --portal-soft:          #EEF0FC;

  /* Typography & Density */
  --font-sans: "Inter", "IBM Plex Sans", system-ui, -apple-system, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
  --text-xs: 12px;
  --text-sm: 14px; /* Research compact default */
  --text-md: 16px;
  --text-lg: 20px;
  --text-xl: 24px;
  --text-2xl: 32px;

  /* Shell Metrics */
  --topbar-h: 52px;
  --footer-h: 32px;
  --rail-w: 264px;
  --inspector-w: 320px;
  --z-sticky: 20;
  --z-drawer: 40;
  --z-modal: 60;
  --z-toast: 80;
}

@media (max-width: 1023px) {
  :root { --topbar-h: 56px; }
  button, a, [role="tab"] { min-height: 44px; min-width: 44px; }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

@media (forced-colors: active) {
  .suppressed-cell,
  .confusion-cell[data-kind="suppressed"] {
    forced-color-adjust: none;
    background: Canvas;
    color: CanvasText;
    border: 2px dashed CanvasText;
  }
  .fdr-threshold-line,
  .tau-vertical-rule {
    stroke: Highlight;
    stroke-width: 3px;
  }
  :focus-visible {
    outline: 3px solid Highlight !important;
    outline-offset: 2px;
  }
}
```

---

## 4. WCAG 2.2 AA Contrast & Non-Color Audit Matrix

| Foreground | Background | Ratio | Usage | Result |
| :--- | :--- | :-: | :--- | :-: |
| `#0F1B2D` (`ink-900`) | `#FFFFFF` (`surface`) | **16.9:1** | Primary prose, KPI numbers | AAA |
| `#0A2A5E` (`brand-900`) | `#FFFFFF` | **13.7:1** | Headings, locked pills | AAA |
| `#4A5A70` (`ink-600`) | `#FFFFFF` | **6.9:1** | Subtitles, axis labels | AA+ |
| `#2D3A8C` (`portal-accent`) | `#EEF0FC` (`portal-soft`) | **8.9:1** | Active chips, recipe tags | AAA |
| `#FFFFFF` | `#2D3A8C` (`portal-accent`) | **9.8:1** | Primary buttons, locked badge | AAA |
| `#1252B8` (`brand-700`) | `#F2F7FE` (`brand-50`) | **6.7:1** | Links, rail badges | AA+ |
| `#92400E` (amber text ink) | `#FFFBEB` (warn bg) | **7.1:1** | Post-hoc / warning / `◐` text | AAA |
| `#0F766E` (teal text ink) | `#ECFDF5` (ok bg) | **5.4:1** | `BIT_IDENTICAL` / `FDR pass` | AA |
| `#991B1B` (danger ink) | `#FEF2F2` (danger bg) | **7.2:1** | Privacy block / hash mismatch | AAA |

> **Strict Color Rule:** Bare `#D97706` (`status-warn`) and `#0D9488` (`status-ok`) are used for **icons, borders, strokes, and chart fills** — small body text on light tints always uses the darker ink pair (`#92400E` / `#0F766E` / `#991B1B`) to guarantee ≥ 4.5:1 AA contrast everywhere.

### Locked Epistemic Non-Color Encoding Check

| State | Glyph | Stroke / Fill Pattern | Accessible Text Label |
| :--- | :-: | :--- | :--- |
| Verified present | `●` | Solid `#1252B8` circle | `"Verified present"` |
| Verified absent | `○` | Hollow `2px` `#1252B8` ring | `"Verified absent"` |
| Unknown | `◌` | Dotted ring + 45° grey-blue hatch | `"Unknown (never counted as absent)"` |
| Conflicting | `◐` | Amber `#D97706` half-zigzag | `"Conflicting evidence"` |
| Inferred | *(bar)* | Half-filled gradient + `36×6px` bar | `"Inferred, probability XX percent"` |
| Ghost / Planned | `⬚` | Dashed `#94A3B8` rounded box, `60%` opacity | `"Planned target, not measured"` |
| Suppressed (`<k`) | `[//]` | Diagonal grey-blue hatch, value omitted | `"Suppressed below k anonymity threshold"` |

---

## 5. Unified Global Keyboard Shortcut Map

| Global Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `Cmd/Ctrl + K` | Command palette (jump route, cohort, analysis, model rung, recipe hash) | All routes |
| `Cmd/Ctrl + J` | Toggle Research Copilot Plan-First drawer | All routes |
| `g p` | Go to Pattern Observatory (`/research/patterns`) | All routes |
| `g a` | Go to Analyses (`/research/analyses`) | All routes |
| `g c` | Go to Compare & Repro (`/research/compare`) | All routes |
| `g n` | Go to Code Studio Notebooks (`/research/code`) | All routes |
| `g m` | Go to Model Lab Ladder (`/research/models`) | All routes |
| `g r` | Go to Reports & Bundles (`/research/reports`) | All routes |
| `g s` | Go to Governance & Privacy (`/research/governance`) | All routes |
| `?` | Open Keyboard Shortcuts & Epistemic Legend modal | All routes |
| `Esc` | Close topmost modal/drawer/brush without losing drafts | All routes |

*(Single-key shortcuts automatically suspend while focus is inside `<input>`, `<textarea>`, `[contenteditable]`, or CodeMirror/Monaco editors.)*

---

## 6. Global System States & Error Code Catalog

### SSE Stream Resilience (`Last-Event-ID`)
Every streaming Research view (`Patterns`, `Analyses`, `Compare Repro`, `Code Studio`, `Reports Bundle`, `Copilot`) shares one resilient EventSource hook:
- Automatically reconnects with exponential backoff (`500ms -> 1s -> 2s -> 4s -> 8s` cap, max 6 retries) passing `Last-Event-ID`.
- On reconnect, displays subtle non-destructive pill: `"Reconnecting stream (attempt 2/6) · resuming from event #42"`.
- If stream fails permanently, falls back cleanly to polling `GET .../status` every `5s` without dropping partial results.

### Standardized API Error Handling Matrix

| HTTP | Error Code | User-Facing Copy (Calm & Precise) | UI Action |
| :-: | :--- | :--- | :--- |
| `401` | `AUTH_EXPIRED` | `"Session expired. Sign in again to continue — local drafts preserved."` | Opens SSO re-auth modal without losing page |
| `403` | `SCOPE_DENIED` | `"Missing scope prereg:lock. Request PI role or create an Analysis draft."` | Links to `/research/governance?tab=access` |
| `409` | `ANALYSIS_LOCKED` | `"Preregistered analysis is cryptographically sealed and cannot be edited in place."` | Launches Amendment / Post-Hoc Fork choice |
| `409` | `DIFF_BELOW_K_BLOCKED` | `"Comparison blocked: cohort difference is below k-anonymity minimum."` | Renders privacy hatch card; strips deltas |
| `403` | `SANDBOX_ROW_ACCESS_DENIED` | `"Aggregate views only. Raw row access is blocked in Code Studio."` | Offers safe `coh_agg_*` query template |
| `422` | `RESEARCH_SUPPRESSION_BLOCKED` | `"Slice yields <5 families in too many cells for reliable inference."` | Suggests `[Broaden Slice]` or `[Pool Rare MOI]` |
| `429` | `RESEARCH_BUDGET_EXCEEDED` | `"Rate or DP ε budget reached. Resets in 18m."` | Displays read-only cached views + timer |
| `503` | `MODEL_TIER2_UNAVAILABLE` | `"Tier-2 152M model server unreachable. Showing verified 2026-12-29 snapshot."` | Shows stale badge + `[Ping /health]` |

---

## 7. Complete Backend API & Research-Service Integration Map

### 7A. Existing Verified Phase-3 Backend Routes (`Implementation/Phase-3_Backend/app/main.py`, prefix `/v1`)

| Method & Path | Router File | Research Portal Usage |
| :--- | :--- | :--- |
| `GET /v1/health/live` | `health.py` | Global shell heartbeat indicator |
| `GET /v1/health/ready` | `health.py` | Pre-flight readiness check (DB + Tier-2 model) |
| `GET /metrics` | `health.py` | Prometheus telemetry scraped by ops |
| `POST /v1/auth/token` | `auth.py` | Bearer JWT authentication |
| `POST /v1/auth/refresh` | `auth.py` | Silent session token refresh |
| `GET /v1/me` | `auth.py` | Active user identity, roles, scopes |
| `GET /v1/registry` | `auth.py` | Exposes all **105** deterministic BIE functions (Copilot, Code SDK docs, Recipes) |
| `GET /v1/admin/audit/verify` | `admin.py` | Audit chain integrity (`File 12`, `File 13`, `File 17`, `File 19`) |
| `GET /v1/admin/jobs` | `admin.py` | Async worker visibility (`File 19`) |
| `POST /v1/conversations` · `GET` · `DELETE` | `conversations.py` | Research Copilot thread persistence (`File 18`) |
| `POST /v1/conversations/{id}/runs` | `runs.py` | Plan-First Copilot run dispatch (`202 Accepted`) |
| `GET /v1/runs/{id}/events` | `runs.py` | SSE event envelope (`plan.created`, `run.completed`) |
| `GET /v1/runs/{id}/answer` | `runs.py` | Structured claims, visuals, disclaimer |
| `POST /v1/runs/{id}/{clarify|cancel}` | `runs.py` | Interactive plan refinement & safe abort |
| `POST /v1/runs/{id}/exports` | `runs.py` | Proven export pattern (`json`, `csv`, `fhir`) |
| `GET /v1/claims/{claim_id}/provenance` | `runs.py` | Clickable claim-to-recipe lineage |
| `GET /v1/families*` · `/ingestions*` | `families.py`, `ingestions.py` | **BLOCKED in Research UI** — Clinician Portal only (enforced by RBAC & Research BFF!) |

### 7B. Existing Verified Tier-2 Model Server (`serve_model.py`, `http://127.0.0.1:9001`, Bearer auth)

| Method & Path | Verified Baseline (`PERFORMANCE_REPORT.md`) | Research Portal Usage |
| :--- | :--- | :--- |
| `GET /health` | `200 OK`, `healthy=True, rung="152M"`, `269.88 ms` | Model Lab live status pill (`File 15`) |
| `POST /generate` | `200 OK`, `363.29 ms` HTTP (`310.8 ms` model) | Read-only sanity probes (`File 15`) & Copilot reasoning |
| `POST /adapters/load` | `cached: False -> True` | Adapter telemetry check |
| `POST /repair` | Deterministic `verdict`/`margin` override | Risk–Coverage override comparison (`File 16`) |

> **Important Security Rule:** Browser clients **never** call `http://127.0.0.1:9001` directly. All Tier-2 traffic proxies through the Phase-3 Backend / Research BFF so `MODEL_API_KEY` stays strictly server-side and `NO_PROXY=127.0.0.1,localhost` is honored centrally.

### 7C. Proposed Research-Service API Surface (New `/v1/research/*` Microservice / Router)

| Method & Path | Primary Spec File | Responsibility |
| :--- | :-: | :--- |
| `POST /v1/research/patterns/sweep` | File 11 | Execute k-anonymized hypothesis sweep + FDR correction |
| `GET /v1/research/patterns/sweeps/{id}/events` | File 11 | SSE progress (`batch.scored`, `fdr.sealed`) |
| `GET /v1/research/patterns/sweeps/{id}` | File 11 | Masked signals, Q–Q curve, `recipe_sha256` |
| `GET/POST/PATCH /v1/research/analyses` | File 12 | Draft/list lifecycle (`409` on locked edits) |
| `POST /v1/research/analyses/{id}/{preflight|lock|amendments|runs}` | File 12 | Pre-flight, seal ceremony, fork-on-deviation, execution |
| `GET /v1/research/compare` | File 13 | Recipe diff, flip matrix, cohort drift (runs `ΔN >= k` guard) |
| `POST /v1/research/analyses/{id}/repro-check` | File 13 | Clean-room determinism audit + Ed25519 certificate |
| `GET/POST /v1/research/code/notebooks` | File 14 | Versioned `.gynb` notebooks |
| `POST /v1/research/code/sessions` · `/{id}/execute` | File 14 | Rootless `network=none` Python/SQL sandbox + sanitizer |
| `GET /v1/research/models/ladder` · `/{rung_id}` | File 15 | Progressive ladder (`30M->152M->248M`) & model cards |
| `GET/POST /v1/research/models/{rung_id}/calibration*` | File 16 | Reliability bins, risk-coverage, `T*` preview, MOI slices |
| `GET/POST/PATCH /v1/research/reports` · `/figures` | File 17 | Live-token manuscripts & journal-preset rendering |
| `POST /v1/research/reports/{id}/{gate|bundles}` | File 17 | Release gate PII/k scan + `.tar.zst` SHA256SUMS archive |
| `POST /v1/research/copilot/{propose|plans/{id}/execute}` | File 18 | Plan-First DAG proposal, prompt firewall, multiplicity ledger |
| `GET/POST/DELETE /v1/research/governance/*` · `/tokens` | File 19 | DP privacy budget, metadata suppression log, reveal-once tokens |

---

## 8. Performance Budgets & Verification Targets

| Metric | Target | Enforcement Mechanism |
| :--- | :-: | :--- |
| Initial Route JS (gzipped) | `<= 220 KB` | Route-based lazy chunks (Monaco/CodeMirror & SVG export lazy) |
| Volcano Plot Frame Rate (10k pts) | `>= 55 fps` | Canvas2D scatter + SVG axis/label overlay |
| Ledger Table Scroll (`5,000` rows) | `<= 16 ms/frame` | `@tanstack/react-virtual` fixed `36px` row height |
| CLS (Cumulative Layout Shift) | `<= 0.02` | Reserved plot heights, `tabular-nums`, fixed-width KPI slots |
| LCP on Desktop Broadband | `<= 1.8 s` | SSR shell + parallel cohort snapshot hydration |
| Memory Leak Guard (Code Studio) | `0` orphaned SSE/WS | AbortController cleanup on route unmount |

---

## 9. Shared Research TypeScript Envelope (`@geninherit/research-contracts`)

```ts
export interface ResearchApiMeta {
  request_id: string;
  recipe_sha256: string | null;
  k_floor_enforced: number;
  cohort_snapshot_id: string | null;
  privacy_scan_passed: boolean;
  generated_at_iso: string;
  cache_status: 'live' | 'cached' | 'offline_snapshot';
}

export interface ResearchEnvelope<T> {
  data: T;
  meta: ResearchApiMeta;
}

export interface ResearchErrorEnvelope {
  error: {
    code:
      | 'AUTH_EXPIRED'
      | 'SCOPE_DENIED'
      | 'ANALYSIS_LOCKED'
      | 'DIFF_BELOW_K_BLOCKED'
      | 'SANDBOX_ROW_ACCESS_DENIED'
      | 'RESEARCH_SUPPRESSION_BLOCKED'
      | 'RESEARCH_BUDGET_EXCEEDED'
      | 'MODEL_TIER2_UNAVAILABLE';
    message: string;
    request_id: string;
    retryable: boolean;
    retry_after_seconds?: number;
    remediation_route?: string;
  };
}
```

---

## 10. Anti-Patterns & Cross-Portal Guardrails

1. **NEVER** mount `/v1/families/*` or `/v1/ingestions/*` clinical endpoints inside the Research portal bundle or BFF proxy.
2. **NEVER** leak `individual_id`, `family_id`, `patient_name`, or unmasked small-cell integers into error messages, Redux/Zustand stores, analytics telemetry, or browser `console.log`.
3. **NEVER** render charts without accessible tabular mirrors and non-color pattern encodings.
4. **NEVER** silently swallow `offline` or `stale` states — always show exact snapshot timestamp and hash.
5. **NEVER** let CSS animations block reduced-motion users from seeing numeric progress or instant focus rings.

---

## 11. Portal-Wide Release Acceptance Checklist

- [ ] Automated CI test verifies **zero** clinical route calls (`/v1/families/*`) originate from Research frontend bundle.
- [ ] Axe-core / Playwright accessibility suite passes `0` critical/serious violations across Files `11`–`19` at `1440px`, `1024px`, and `360px`.
- [ ] Color contrast automated scan confirms `>= 4.5:1` body text and `>= 3.0:1` UI controls across all themes and forced-colors mode.
- [ ] Differential privacy & k-anonymity integration tests confirm stripped JSON payloads for all suppressed cells and `|A Δ B| < k` comparisons.
- [ ] Phase-3 backend `check_openapi.py` and `check_registry.py` remain green as `/v1/research/*` routers are added.
- [ ] End-to-end live Playwright smoke test exercises `Patterns -> Lock Analysis -> Compare Repro -> Model Lab (r04_150m) -> Build Bundle -> Governance Audit Verify`.

---

## 12. Shared Design-System & Component Inventory (`@geninherit/research-ui`)

Single source of truth imported across Files `11`–`19` so visual drift is impossible:

| Component | Primary Usage | Epistemic / Privacy Guarantee |
| :--- | :--- | :--- |
| `EpistemicGlyph` | All tables, plots, tooltips, legends | Renders exact locked `●`, `○`, `◌` (with hatch), `◐`, inferred bar, `⬚` |
| `SuppressedCell` | Observatory, Confusion, Code Out, Drift | Renders diagonal hatch + screen-reader label; accepts NO `value` prop! |
| `RecipeHashPill` | Header banners, Reports, Copilot citations | Truncates to 10 chars, click copies full 64-hex digest, `Unsealed` amber state |
| `PonderingPill` | Sweeps, Analyses, Repro, Code, Copilot | Accepts strictly the 10-word quantitative `PonderingPhase` union |
| `PrivacyMeterChip` | Persistent app shell topbar | Live `k >= 5` lock + DP `ε` fill bar (`ok` / `warn` / `danger`) |
| `AccessibleChartFrame` | Every SVG/Canvas2D visualization | Enforces sibling `[Chart] / [Data Table]` toggle + required `alt_text` |
| `PostHocBanner` | Analyses, Reports, Figure captions | Real DOM text warning (never CSS pseudo-element only) |
| `ReproBadge` | Compare, Analyses, Reports Bundle | 4-tier non-color icon + text label |
| `SSEStatusBanner` | All streaming views | Unified `Last-Event-ID` reconnect progress + polling fallback |
| `KAnonymityEmptyCard` | Sparse slice / `ΔN < k` / `0` rows | Calm educational remediation CTAs (`[Broaden Slice]`, `[Pool Rare MOI]`) |

---

## 13. Frontend Architecture & Route Guard Matrix (Next.js App Router)

```text
src/app/(research)/research/
├── layout.tsx                 # Research shell, topbar, privacy meter, Cmd+J Copilot drawer
├── patterns/page.tsx          # File 11 — Pattern Observatory & Multiple Testing
├── analyses/
│   ├── page.tsx               # File 12 — Analyses Index
│   └── [id]/page.tsx          # File 12 — Lifecycle Workspace & Prereg Lock
├── compare/page.tsx           # File 13 — Diff, Compare & Repro Checks
├── code/
│   ├── page.tsx               # File 14 — Notebook Starter Gallery
│   └── [notebookId]/page.tsx  # File 14 — Sandboxed Python/SQL Notebook
├── models/
│   ├── page.tsx               # File 15 — Ladder, Cards & Scaling Curves
│   └── [rungId]/
│       ├── page.tsx           # File 15 — Rung Detail Model Card
│       └── calibration/page.tsx # File 16 — Calibration, Risk-Coverage & Errors
├── reports/
│   ├── page.tsx               # File 17 — Report Library
│   └── [reportId]/page.tsx    # File 17 — Live-Token Manuscript & Figure Composer
├── bundles/[bundleId]/page.tsx # File 17 — Repro Bundle Manifest & Gate
├── copilot/page.tsx           # File 18 — Full-Page Plan-First Research Copilot
└── governance/page.tsx        # File 19 — Access, Privacy Budget, Suppressions, Tokens, Audit
```

### Build-Time Boundary Lint (`eslint` / `import-linter` Parity)
- Disallow importing any Clinician-portal component (`02_GenInherit_Clinician/*`) or calling `/v1/families/*` or `/v1/ingestions/*` inside `src/app/(research)/**`.
- Mirrors Phase-3 backend's existing `import-linter` architecture discipline (`tests/architecture/test_layers.py`).

---

## 14. Unified Offline, Loading & Error Recovery Patterns

| Pattern | Exact Behavior |
| :--- | :--- |
| **Skeleton Discipline** | Every skeleton matches final layout box height/width (`±2px`) to maintain `CLS <= 0.02`. |
| **Stale-While-Revalidate** | Cached sealed recipes (`recipe_sha256` immutable!) load instantly with `● Sealed · Cached`; mutable lists (`Analyses`, `Suppressions`) refresh silently and show subtle timestamp `"Synced 12:19Z"`. |
| **Offline Detection** | Listens to `navigator.onLine` + heartbeat probe; shows calm top strip (`--brand-50`): `"Offline — reading cached sealed artifacts. Interactive runs, sealing, and token edits paused."` |
| **Chunk-Load Recovery** | Error boundary catches stale deploy chunk hash errors (`ChunkLoadError`) with calm `[Reload Latest App]` button preserving unsaved notebook/draft text in IndexedDB. |
| **Graceful Degradation** | If Tier-2 model server (`:9001`) is down or running `MODEL_MODE=mock`, Model Lab & Reports stay 100% functional on verified `2026-12-29` artifacts with explicit `◐ mock / offline` badge. |

---

## 15. Cross-Portal Telemetry Event Catalog (Zero-PII Verified)

Every emitted frontend telemetry payload passes a strict allowlist schema (never includes query strings, patient/family IDs, code text, or prompt text):

| Event Name | Allowed Fields |
| :--- | :--- |
| `research.page_view` | `route_key`, `viewport_tier` (`mobile\|tablet\|laptop\|desktop\|ultrawide`) |
| `research.sweep_completed` | `duration_ms`, `correction`, `m_bucket`, `suppressed_count_bucket` |
| `research.analysis_locked` | `analysis_state`, `has_co_reviewer`, `preflight_warn_count` |
| `research.repro_finished` | `tier`, `wall_time_ms` |
| `research.privacy_block_shown` | `error_code`, `surface` (never blocked query!) |
| `research.bundle_exported` | `preset_id`, `archive_format`, `has_disclosed_post_hoc` |
| `research.copilot_plan_approved` | `grid_run_count`, `epistemic_class` (never prompt text!) |

---

## 16. Complete End-to-End Integration Smoke Script Overview

1. **Auth & Scope Check:** `POST /v1/auth/token` → verify `GET /v1/me` grants Research scopes and rejects `/v1/families` (`403`).
2. **Pattern Sweep -> Prereg Lock:** Sweep cohort (`SWP-884`) → confirm `k >= 5` stripped payloads → create & seal `ANL-0104` → confirm `PATCH` returns `409`.
3. **Compare & Repro:** Compare `ANL-0102` vs `ANL-0102-A` → confirm `ΔN < k` guard triggers on near-identical pair → trigger clean-room repro check → assert `BIT_IDENTICAL`.
4. **Model Lab Live Tier-2:** Verify `GET /health` returns `healthy=True, rung="152M"` → assert `r04_150m` numbers exact → click amber `XLR` probe -> confirm deep link into Calibration Confusion Matrix.
5. **Reports & Governance:** Run release gate → confirm `SHA256SUMS` bundle downloads → verify `GET /v1/admin/audit/verify` shows `● INTACT` → assert zero console errors & `0` serious Axe violations.

---

## 17. Complete Spec Index & Traceability Matrix (`03_GenInherit_Research`)

| File # | Spec Document | Primary Route(s) | Key Real Grounding |
| :-: | :--- | :--- | :--- |
| `11` | [11_pattern_observatory_and_multiple_testing.md](./11_pattern_observatory_and_multiple_testing.md) | `/research/patterns` | `k>=5`, BH/BY/Holm/Storey, `◌` hatch policy |
| `12` | [12_analyses_lifecycle_and_prereg_lock.md](./12_analyses_lifecycle_and_prereg_lock.md) | `/research/analyses/:id` | RFC 8785 SHA-256 lock + `/v1/admin/audit/verify` |
| `13` | [13_analysis_diff_compare_and_repro_checks.md](./13_analysis_diff_compare_and_repro_checks.md) | `/research/compare` | `|A Δ B| < k` guard + Ed25519 Repro Cert |
| `14` | [14_code_studio_sandbox_notebooks.md](./14_code_studio_sandbox_notebooks.md) | `/research/code/:notebookId` | `network=none`, `coh_agg_*`, `Ctrl+M` Tab escape |
| `15` | [15_model_lab_cards_ladder_and_scaling_curves.md](./15_model_lab_cards_ladder_and_scaling_curves.md) | `/research/models/:rungId` | Real `r04_150m` (`151,996,416`, `0.3485`/`0.3049`, `464ms`, `2.47s`) |
| `16` | [16_model_lab_calibration_risk_coverage_and_errors.md](./16_model_lab_calibration_risk_coverage_and_errors.md) | `/research/models/:rungId/calibration` | `◌ pending` honesty + `XLR/XLD/MT` probe drift |
| `17` | [17_reports_journal_figures_and_repro_bundles.md](./17_reports_journal_figures_and_repro_bundles.md) | `/research/reports/:reportId` | Live tokens, 4 journal presets, `SHA256SUMS` bundle |
| `18` | [18_research_copilot_plan_first_and_sweeps.md](./18_research_copilot_plan_first_and_sweeps.md) | `/research/copilot` + `Cmd+J` | Plan-First DAG, 105 BIE fns, prompt firewall |
| `19` | [19_access_privacy_suppression_log_and_api_tokens.md](./19_access_privacy_suppression_log_and_api_tokens.md) | `/research/governance` | DP `ε` meter, reveal-once tokens, metadata log |
| `20` | [20_responsive_accessibility_states_and_backend_map.md](./20_responsive_accessibility_states_and_backend_map.md) | Portal-wide | WCAG 2.2 AA matrix, breakpoints, exact `/v1/*` map |

---

## 18. Phase-4 Implementation Rollout Order (Recommended Sequence)

| Sprint | Deliverables | Exit Gate |
| :-: | :--- | :--- |
| **Sprint 1** | Shared `@geninherit/research-ui` tokens, `EpistemicGlyph`, `SuppressedCell`, App Shell, Governance Auth/Audit (`File 19` + `File 20`) | Axe `0` violations, `/v1/me` & `/v1/admin/audit/verify` wired live |
| **Sprint 2** | Model Lab Ladder & Calibration (`File 15` + `File 16`) | Live `r04_150m` `/health` + `/generate` probe + exact `PERFORMANCE_REPORT.md` parity |
| **Sprint 3** | Pattern Observatory (`File 11`) + Analyses Lifecycle (`File 12`) | `k>=5` stripped payload tests + `409 ANALYSIS_LOCKED` verified |
| **Sprint 4** | Compare & Repro (`File 13`) + Reports & Bundles (`File 17`) | Differencing guard + offline `sha256sum -c SHA256SUMS` green |
| **Sprint 5** | Research Copilot (`File 18`) + Code Studio Sandbox (`File 14`) | Plan-First gate + `network=none` container + `Ctrl+M` keyboard audit green |

### Final Non-Negotiable Principles
1. **Every number has a recipe (`recipe_sha256`).**
2. **No individual is ever visible (server-stripped `k >= 5` + secondary suppression).**
3. **Unknown (`◌`) is never visually or statistically disguised as Verified Absent (`○`).**
4. **Measured truth (`●`) is always visibly separated from Inferred preview and Planned target (`⬚`).**
5. **Exploratory post-hoc work (`◐`) is never laundered into Preregistered confirmatory claims (`●`).**
