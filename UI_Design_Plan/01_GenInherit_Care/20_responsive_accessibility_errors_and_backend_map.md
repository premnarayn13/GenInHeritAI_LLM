# 20 — Responsive System, Accessibility, Error Taxonomy & Backend Map

```text
==============================================================================================================
 DOCUMENT : 20_responsive_accessibility_errors_and_backend_map.md
 PORTAL   : GenInherit Care (Master Cross-Cutting Reference — Docs 01–20)
 IDEOLOGY : "One Truth, Zero Blind Spots" — responsive matrix, WCAG 2.2 AA, all RFC 9457 errors & API map.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : All 34 OpenAPI paths | F001–F105 | P01–P16 | R1–R9 | 6 Parsers | 12 Intents | 16 SSE Events
            18 RFC 9457 Error Codes | 12 Backend Extensions (UX Plan §12)
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose & How This Document Governs Docs 01–20

This closing specification is the **single engineering & QA contract** governing every screen inside **GenInherit Care** (both Clinician mode and Family mode). Frontend architects, accessibility auditors, and backend integrators use this document as the final checklist before shipping any Care view:

1. **Unified Responsive Breakpoint Grid** (`320px` → `1920px`).
2. **Global WCAG 2.2 AA Compliance Matrix** (epistemic shapes, contrast math, focus, screen readers, reduced motion, i18n/RTL).
3. **Exhaustive RFC 9457 Error Handling Table** covering all `18` backend error codes (`application/problem+json`).
4. **Complete OpenAPI (34 routes) & `F001`–`F105` Traceability Map** for Care.
5. **Phase-3+ Backend Extensions Register** (UX Plan §12) so zero screen promises unbuilt APIs silently.
6. **Performance Budgets, Security Headers & Global Anti-Patterns**.

---

## 2. Responsive Breakpoint Matrix (Clinician vs Family Mode)

```text
+---------------+--------------------+-----------------------------+----------------------------+
| Breakpoint    | Width Range        | Care Clinician Mode         | Care Family Mode           |
+---------------+--------------------+-----------------------------+----------------------------+
| XS Mobile     | 320px – 389px      | Emergency read-only cards   | Single-col, 16px, bottom   |
|               |                    | & notifications; banner     | nav, 48px touch targets    |
|               |                    | suggests tablet/desktop for | (0 horizontal overflow!)   |
|               |                    | dense Pedigree/Ledger.      |                            |
| SM Mobile     | 390px – 767px      | Bottom sheet drawer; tables | Primary target viewport!   |
|               |                    | scroll w/ sticky State+ID;  | Card stack, bottom tabs,   |
|               |                    | sidebar = hamburger sheet.  | safe-area padding.         |
| MD Tablet     | 768px – 1023px     | Icon-rail sidebar (64px);   | Centered reading column    |
|               |                    | Context Drawer overlays;    | (max-w-680px); large tree  |
|               |                    | 2-col Bento summary strip.  | with pinch-zoom.           |
| LG Laptop     | 1024px – 1279px    | Full 220px sidebar OR rail; | 240px left calm nav rail   |
|               |                    | Tune/Context Drawer modal   | replaces bottom tabs;      |
|               |                    | slide-over (400px).         | reading column centered.   |
| XL Desktop    | 1280px – 1439px    | Primary Care target! Full   | Calm wide frame; generous  |
|               |                    | sidebar + canvas + 360px    | white space; 17px body.    |
|               |                    | docked drawer / Tune panel. |                            |
| 2XL Wide      | 1440px – 1920px+   | Split views unlocked        | Centered max-w-720px;      |
|               |                    | (Graph+Cards, Composer+     | never stretches prose >    |
|               |                    | Phone Preview); max-w-1680. | 65–70 characters per line. |
+---------------+--------------------+-----------------------------+----------------------------+
```

### 2.1 High-Fidelity ASCII Wireframe — Breakpoint Reflow Strategy

```text
390px (Family Mobile)         768px (Clinician Tablet)              1440px (Clinician Desktop)
+-----------------------+     +----+--------------------------+     +-----+------------------+--------+
| Top: Care Family      |     | R  | Top Bar [v7] [Ctrl+K]    |     | S   | Top Bar [FAM-042][v7]    |
|-----------------------|     | a  +--------------------------+     | i   +------------------+--------+
| Card 1 (17px)         |     | i  | 2×2 Bento Summary        |     | d   | 4×1 Bento Strip  | Context|
| Card 2 (17px)         |     | l  +--------------------------+     | e   +------------------+ Drawer |
| Card 3 (17px)         |     |    | Main Canvas              |     | b   | Main Canvas      | 380px  |
|                       |     |    | (Drawer overlays edge)   |     | a   |                  |        |
|-----------------------|     |    +--------------------------+     | r   +------------------+--------+
| [Home][Tree][Find][? ]|     |    | Dock Bar (Ctrl+/)        |     |     | Assistant Dock (Ctrl+/)   |
+-----------------------+     +----+--------------------------+     +-----+---------------------------+
```

---

## 3. Exact Design Token Lock Sheet & Contrast Verification (WCAG 2.2 AA)

```css
/* Global Locked Tokens — Identical Across All 60 Design Plan Specifications */
:root {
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

  /* Care Portal Accent Shift */
  --portal-accent:        #1252B8;
  --portal-accent-bright: #2F7BEA;
  --portal-soft:          #EBF3FF;
}
```

### 3.1 Verified Contrast Ratios (WCAG 2.2 AA ≥ 4.5:1 Normal / ≥ 3:1 Large & UI)

| Foreground Token | Background Token | Ratio | Pass AA? | Usage Rule |
| :--- | :--- | :-: | :-: | :--- |
| `#0F1B2D` (`ink-900`) | `#FFFFFF` (`surface`) | `16.8:1` | ✓ AAA | Primary body text, headings, tabular metrics |
| `#0A2A5E` (`brand-900`) | `#EBF3FF` (`portal-soft`) | `12.6:1` | ✓ AAA | Active pills, `SYNTHETIC DATA` pill, headers |
| `#4A5A70` (`ink-600`) | `#FFFFFF` (`surface`) | `6.8:1` | ✓ AA | Secondary labels, caveats, table headers |
| `#1252B8` (`brand-700`) | `#FFFFFF` (`surface`) | `6.4:1` | ✓ AA | Links, active nav text, primary button fill |
| `#FFFFFF` | `#1252B8` (`brand-700`) | `6.4:1` | ✓ AA | Primary CTA button text |
| `#92400E` (amber-text) | `#FEF6E7` (amber-soft) | `6.7:1` | ✓ AA | Stale/Conflict badges (**never** bare `#D97706` small text!) |
| `#0F766E` (teal-text) | `#CCFBF1` (teal-soft) | `5.2:1` | ✓ AA | Released / Added badges |
| `#991B1B` (red-text) | `#FEF2F2` (red-soft) | `7.0:1` | ✓ AA | Falsifier / Retired / Error text |
| `#7A8798` (`ink-400`) | `#FFFFFF` (`surface`) | `3.6:1` | UI/Large | **Icons, placeholders, borders ONLY — never small body text!** |

### 3.2 WCAG 2.2 AA Gate Checklist (Required Before Any Care Release)
- [ ] Every epistemic state uses **shape + pattern + text** (`●`, `○`, dotted diagonal-hatch `◌`, zigzag amber `◐`, half-gradient `Inferred`, dashed `⬚`).
- [ ] **Focus Not Obscured (WCAG 2.4.11):** Sticky headers (`z-10`), Assistant Dock (`z-30`), and Family Bottom Nav (`z-40`) apply `scroll-padding-top` / `scroll-padding-bottom` so Tab focus is never hidden behind bars.
- [ ] **Target Size Minimum (WCAG 2.5.8):** Desktop controls ≥ `24×24px` (`36px` preferred); Family mode controls ≥ `48×48px`.
- [ ] **Dragging Movements Alternative (WCAG 2.5.7):** Reports block reorder ships `Move Up`/`Move Down` buttons; Version Scrubber uses native `<input type="range">` + `[`/`]` keys; Pedigree pan/zoom provides buttons.
- [ ] **Redundant Entry / Auth (WCAG 3.3.7–3.3.8):** Magic-link + code Family login allows paste & autocomplete; MFA supports copy/paste TOTP codes.
- [ ] **ChartFrame Parity:** Every chart/pedigree/graph exposes plain-text alt summary + **`Data Table` toggle** + monochrome print stylesheet.
- [ ] **Reduced Motion:** `@media (prefers-reduced-motion: reduce)` kills shimmer sweeps, spring slides, and animated dashes globally.
- [ ] **RTL & i18n Safety:** Use CSS logical properties (`margin-inline-start`, `border-inline-start`, `text-start`) for future Tamil & Hindi localization.

---

## 4. Complete RFC 9457 Error Taxonomy (`application/problem+json`)

Every API failure serializes without stack traces or ledger PHI (`E_INTERNAL` suppresses `detail` & `extra`). Every error card in **GenInherit Care** renders: **calm title**, **actionable next step**, and **`Copy Request ID` (`X-Request-ID`)**.

| Error Code | HTTP | Meaning | Care UI Behavior (Clinician) | Family Mode Copy |
| :--- | :-: | :--- | :--- | :--- |
| `E_AUTH` | `401` | Invalid/expired JWT | Silent refresh via `/v1/auth/refresh`; on fail redirect to `/login` preserving route | *"Please sign in again using your link."* |
| `E_POLICY` | `403` | Role forbidden | Clean restricted state; hide action (never tease disabled controls) | Never shown (`released_view` only) |
| `E_SCOPE` | `404` | Family/record out of scope | Calm `"Record not found or outside your authorized scope"` + link to Families | *"This update is not available."* |
| `E_VALIDATION` | `422` | Schema / `extra="forbid"` / NFKC | Highlight field / JSON path only; never echo raw PHI | Friendly plain prompt to re-type |
| `E_IDEMPOTENCY` | `422` | Same `Idempotency-Key`, different body | Regenerate fresh key + show `"Duplicate request conflict; retry"` | Handled transparently by client |
| `E_CONFLICT` | `409` | Optimistic lock version mismatch | Show **`Re-diff against latest vN`** banner (Doc 15 §6.2) | Transparent retry |
| `E_SLOT` | `200` | Missing clarification slot | Render clickable **clarification option chips** inline (Doc 17 §4.3) | Escalates to care team |
| `E_DATA` | `200` | Insufficient MVC data | Show amber `NEEDS_DATA` list + **`Add via Ingestion`** (no panic) | *"Your care team is still reviewing."* |
| `E_RATE` | `429` | Rate limit (`Retry-After`) | Disable submit button with live countdown timer (`tabular-nums`) | *"Please wait a moment and try again."* |
| `E_TIMEOUT` | `504` | Step/request timeout | Show partial-safe failure card + **`Retry Run`** / lower mode to `Quick` | *"Taking longer than usual — try again."* |
| `E_CONTRACT` | `500` | Internal contract mismatch | Generic error card + **`Copy Request ID`** | *"Something went wrong on our side."* |
| `E_TIER1` | `502` | Biology engine client error | Replace answer with failure card; zero fabricated numbers | *"Unable to load right now."* |
| `E_TIER2` | `502` | Model server error | **Degrade gracefully** to deterministic template (`F101`) with calm blue banner | Transparent |
| `E_LLM` | `502` | Narrator LLM error | **Degrade gracefully** to `F101` template narrator; keep verified stats | Transparent |
| `E_RESOURCE` | `413` | File `>5MB` / JSON depth `>20` / VCF `>5k` | Inline upload error explaining exact limit + split tip (Doc 15) | N/A (upload disabled in Family) |
| `E_BUDGET` | `504` | Compute/token budget exhausted | Suggest switching `Deep` → `Quick` or shrinking sweep grid | N/A |
| `E_INTERRUPTED` | `503` | Server restart / cancelled job | Show `"Stream interrupted"` + auto-reconnect with `Last-Event-ID` | *"Connection paused — reconnecting."* |
| `E_INTERNAL` | `500` | Unhandled server error | Suppress `detail`/`extra`; calm card + **`Copy Request ID`** | *"Something went wrong — please try again."* |

---

## 5. TypeScript Shared Error & Responsive Hook Contracts

```ts
export type ProblemErrorCode =
  | 'E_AUTH' | 'E_POLICY' | 'E_SCOPE' | 'E_VALIDATION' | 'E_IDEMPOTENCY'
  | 'E_CONFLICT' | 'E_SLOT' | 'E_DATA' | 'E_RATE' | 'E_TIMEOUT'
  | 'E_CONTRACT' | 'E_TIER1' | 'E_TIER2' | 'E_LLM' | 'E_RESOURCE'
  | 'E_BUDGET' | 'E_INTERRUPTED' | 'E_INTERNAL';

export interface Rfc9457ProblemDTO {
  type: string;
  title: string;
  status: number;
  detail?: string;          // Omitted on E_INTERNAL
  code: ProblemErrorCode;
  request_id: string;       // Mirrors X-Request-ID header
  retry_after_seconds?: number;
  invalid_paths?: Array<{ path: string; code: string }>;
}

export interface ErrorBannerProps {
  problem: Rfc9457ProblemDTO;
  portalMode: 'clinician' | 'family';
  onRetry?: () => void;
  onAction?: { label: string; handler: () => void };
}

export type CareBreakpoint = 'xs' | 'sm' | 'md' | 'lg' | 'xl' | '2xl';

export interface ResponsiveShellState {
  breakpoint: CareBreakpoint;
  isMobile: boolean;        // < 768px
  isCompactRail: boolean;   // 768px..1023px
  supportsSplitPane: boolean; // >= 1280px
  prefersReducedMotion: boolean;
}
```

---

## 6. Master Backend Route Map — All 34 OpenAPI Paths in Care

| OpenAPI Route | Method | Primary Care Screen(s) | Roles |
| :--- | :-: | :--- | :--- |
| `/v1/auth/token`, `/v1/auth/refresh` | `POST` | Login, Portal Chooser, Silent Refresh | Public |
| `/v1/me` | `GET` | Shell role badge, Settings, Route guard | All |
| `/v1/registry` | `GET` | Case Copilot PlanCard metadata | All |
| `/v1/families` | `GET` | Today, Families list, Context Switcher | Scoped |
| `/v1/families/{id}` | `GET` | Family Overview, MVC completeness pill | Scoped |
| `/v1/families/{id}/ledger` | `GET` | **Ledger Explorer (Doc 11)**, Family Findings (Doc 18) | Scoped |
| `/v1/families/{id}/versions` | `GET` | **Ledger Scrubber (Doc 11)**, Timeline & Versions | Scoped |
| `/v1/families/{id}/pedigree` | `GET` | Pedigree Studio, **Family Tree (Doc 18)** | Non-Researcher |
| `/v1/families/{id}/insights` | `GET` | **Insights Hub (Doc 12)**, Today Stale Card | Clinician/Admin |
| `/v1/families/{id}/graph` | `GET` | **Property Graph Explorer (Doc 12)** | Clinician/Admin |
| `/v1/families/{id}/graph/explain` | `GET` | **Explain Connection Path (Doc 12)** | Clinician/Admin |
| `/v1/families/{id}/ingestions` | `POST` | **Ingestion Wizard Upload (Doc 15)** | Clinician/Admin |
| `/v1/ingestions/{id}` | `GET` | **Validation & Diff (Doc 15)** | Clinician/Admin |
| `/v1/ingestions/{id}/events` | `GET` | **Ingestion SSE Stream (Doc 15)** | Clinician/Admin |
| `/v1/ingestions/{id}/commit` | `POST` | **Optimistic Commit (Doc 15)** | Clinician/Admin |
| `/v1/ingestions/{id}/reject` | `POST` | **Reject Ingestion (Doc 15)** | Clinician/Admin |
| `/v1/conversations` | `GET`/`POST` | **Case Copilot Thread List (Doc 17)** | Scoped |
| `/v1/conversations/search` | `GET` | **Metadata-token search (Doc 17)** | Scoped |
| `/v1/conversations/{id}` | `GET`/`DELETE` | Thread load / scoped soft-delete | Owner |
| `/v1/conversations/{id}/messages` | `GET` | Cursor-paginated decrypted messages | Owner |
| `/v1/conversations/{id}/runs` | `POST` | **Case Copilot Run**, What-If `T12`, Family Guide | Owner |
| `/v1/runs/{id}` | `GET` | Plan DAG & `plan_hash` inspector | Owner |
| `/v1/runs/{id}/events` | `GET` | **Persist-first SSE Trace (Doc 17)** | Owner |
| `/v1/runs/{id}/answer` | `GET` | **AnswerBundle (Doc 17)** | Owner |
| `/v1/runs/{id}/clarify` | `POST` | **Clarification Chips (Doc 17)** | Owner |
| `/v1/runs/{id}/cancel` | `POST` | Cooperative cancel button | Owner |
| `/v1/runs/{id}/exports` | `POST` | **Reports Exports: `json\|csv\|fhir` (Doc 16)** | Owner |
| `/v1/claims/{id}/provenance` | `GET` | Global `ProvenancePopover` & Claim Links | Owner |
| `/v1/admin/audit/verify` | `GET` | **BLAKE2b Chain Verify (Doc 19)** | Admin |
| `/v1/admin/jobs` | `GET` | **Background Jobs Monitor (Doc 19)** | Admin |
| `/v1/health/live`, `/v1/health/ready` | `GET` | Degraded mode detection banner | Public |
| `/metrics` | `GET` | Internal ops only (never exposed to Care UI) | Internal |

---

## 7. `F001`–`F105` Function Group Mapping Across Care Docs 11–19

| Function Range | Domain | Care Screens Powered |
| :--- | :--- | :--- |
| `F001`–`F012` | Envelope: Auth, Consent, Intent `T01`–`T12`, Entities, Safety, Plan | All Runs, **Case Copilot (Doc 17)**, **Family Guide (Doc 18)** |
| `F013`–`F024` | Ledger Reads, Untested, Ghosts, Assay Scope, Conflicts, Versions, MVC | **Ledger Explorer (Doc 11)**, **Ingestion (Doc 15)** |
| `F025`–`F034` | Pedigree DAG, Integrity, Kinship, Inbreeding, Paths, Subpedigree | Pedigree Studio, **Insights Graph (Doc 12)**, **Family Tree (Doc 18)** |
| `F035`–`F046` | Normalization, Liftover, MANE, Homology, ClinVar/gnomAD/HPO, ACMG, Seg. | **Ledger Drawer (Doc 11)**, **Insights (Doc 12)**, **Deep Copilot (Doc 17)** |
| `F047`–`F060` | Chr/Ploidy Gates, Lattice (`F050`), Peeling (`F051`), Special Gates, Recurrence | **Risk & Tests (Doc 13)**, **What-If Tune (Doc 14)** |
| `F061`–`F068` | Model Adapter, Prompt Tokens, Generate, Masks, Self-Verify Audit, Calib. | **Case Copilot (Doc 17)**, **ConfidenceBands (Doc 13)** |
| `F069`–`F075` | Phenotype Timeline, Onset Dist., HPO Sim., KM Curve, Anticipation, Phenocopy | **Ledger (Doc 11)**, **Risk KM Chart (Doc 13)**, **Insights P07/P11 (Doc 12)** |
| `F076`–`F078` | Family Search & Generation/Gene Aggregates | **Insights (Doc 12)**, Global Search |
| `F079`–`F081` | Cohort Filtering/Pooling | *Research portal only — absent in Care UI* |
| `F082`–`F089` | Literature, Panels, Next Best Test, Cascade, Surveillance, Counselling, Scenario | **Risk & Tests (Doc 13)**, **What-If (Doc 14)**, **Reports (Doc 16)** |
| `F090`–`F098` | Visual Specs (`Pedigree`, `KM`, `Recurrence`, `Heatmaps`, `Timeline`, `Lattice`, `Flow`) | **ChartFrame** visuals across Docs 11–18 |
| `F099`–`F105` | Role Policy Filter, Narrator/Template, Citations, Uncertainty Guard, FHIR, Audit | **Reports (Doc 16)**, **Copilot (Doc 17)**, **Family (Doc 18)**, **Audit (Doc 19)** |

---

## 8. Phase-3+ Backend Extensions Referenced in Care (UX Plan §12)

To avoid promising unbuilt endpoints, the frontend gates these features behind feature flags from `GET /v1/me`:

| Feature | Care Doc | Current Phase-3 Support | Planned Extension |
| :--- | :-: | :--- | :--- |
| Parameter Sweep Grid | Doc 14 | Single scenario (`F089`) | Batched sweep API (grid cap + runtime cap) |
| Block-Level Release & Revoke | Doc 16, 18 | `released_view` role filter | Granular block store + Preview-as-family metadata |
| Two-Key Retirement Co-Sign | Doc 15 | Single clinician commit (`409` lock) | Multi-approver workflow flag |
| Decision Journal | Doc 17 | UI drawer contract ready | Append-only clinician notes table + evidence links |
| Notifications Service | Doc 11, 15, 19 | Poll / badge state | Event-driven notifications feed |
| Glossary & i18n Content API | Doc 18, 19 | Local English JSON seed | Managed multilingual CMS (`en`, `ta`, `hi`) |

---

## 9. Performance Budgets & HTTP Security Headers

| Metric / Header | Target / Required Value |
| :--- | :--- |
| **LCP (Initial Care Route)** | `≤ 1.8s` on standard clinic broadband |
| **INP (Filter / Drawer / Slider)** | `≤ 100ms` (sliders debounce backend calls at `180ms`) |
| **CLS (Layout Stability)** | `≤ 0.05` (shimmer skeletons mirror exact final box dimensions!) |
| **SSE Time-to-First-Event** | `≤ 400ms` (`run.started` / `Listening…`) |
| **Bundle Budget (Care Shell)** | `≤ 250 KB` gzipped initial JS (lazy-load Graph/Charts/PDF) |
| **PHI Route Headers** | `Cache-Control: no-store`, `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Request-ID` |
| **XSS & CSP Posture** | Strict CSP, zero `dangerouslySetInnerHTML` on un-sanitized markdown or narratives |

---

## 10. Master Top-10 Global Care Anti-Patterns (Final QA Gate)

1. **NEVER render `STRICT_UNKNOWN` visually identical to `VERIFIED_ABSENT` anywhere in Care or Family mode.**
2. **NEVER display a bare percentage without a `ConfidenceBand` (bounds + basis + assumptions) in Clinician mode.**
3. **NEVER allow inline mutation of the Family Ledger — all edits flow through validated Ingestion (`R1`–`R9`).**
4. **NEVER give clinicians a free-form Python execution box — use fixed deterministic Calculation Cards only.**
5. **NEVER let AI prose auto-release to Family mode or auto-author clinician `Decision Journal` notes.**
6. **NEVER confuse Simulation Mode (`What-If`) with live verified clinical records (always striped banner + dashed frame).**
7. **NEVER leak raw PHI, variant strings, or stack traces into validation errors, SSE trace rows, audit metadata, or `.ics` calendars.**
8. **NEVER ignore `prefers-reduced-motion`, keyboard-only workflows, or `Data Table` toggles on charts/graphs.**
9. **NEVER show `"Access denied"` / `"hidden items"` teasers to invited Family mode members.**
10. **NEVER hide the `SYNTHETIC DATA` pill or intended-use disclaimer while running on synthetic/pre-clinical data.**

---

## 11. Complete 15 Signature Shared Components Contract (Care Configuration)

Every page in **GenInherit Care** (`01`–`19`) composes strictly from this shared component library:

| # | Signature Component | Care Clinician Configuration | Care Family Mode Configuration |
| :-: | :--- | :--- | :--- |
| 1 | **`EpistemicBadge`** | `●` / `○` / `◌///` / `◐` / Half-grad / `⬚` | Simplified: *Found / Not found / Not tested yet* |
| 2 | **`CertaintyStrip`** | Mandatory on every `AnswerBundle` (Obs/Inf/Unk) | Hidden (plain wording instead) |
| 3 | **`ConfidenceBand`** | Required on every % (point + CI + basis) | Hidden unless clinician opts in |
| 4 | **`EvidenceChip`** | Clickable pill -> `ProvenancePopover` | Simplified `"From care team note Apr 12"` |
| 5 | **`ProvenancePopover`** | Glassmorphic claim → record → tier → hash | Hidden (no internal IDs) |
| 6 | **`PlanCard`** | Expandable 5–8 (Deep ≤12) fn DAG | Hidden |
| 7 | **`PonderingPanel`** | 21 curated words + redacted durations | Calm `"Looking at your care team's notes…"` |
| 8 | **`HypothesisCard`** | Compatible / Strained / Impossible + falsifiers | Hidden |
| 9 | **`PedigreeCanvas`** | 4 overlays + ghost toggle + lasso + export | Simplified tree, tap-for-plain-card |
| 10 | **`VersionScrubber`** | Integer `v1..vN` slider + hash preview | Hidden |
| 11 | **`DiffViewer`** | Added / Changed / Retired (`+`/`~`/`−`) | Hidden |
| 12 | **`SuppressionBadge`** | Shown only if viewing cross-cohort ref | Hidden |
| 13 | **`RecipeCard`** | Plan hash + seed + model rung metadata | Hidden |
| 14 | **`ChartFrame`** | Title, alt summary, **Data Table toggle**, export | Simple visual with Read-Aloud caption |
| 15 | **`ChipComposer`** | `@` / `#` / `/` + Quick/Deep/Explain modes | Plain single-line question box + quick taps |

---

## 12. All 16 Persist-First SSE `EventType` Definitions (Shared Client Hook)

| Group | Event Name | Payload Contract | UI Handler |
| :--- | :--- | :--- | :--- |
| Lifecycle | `run.started` | `{conversation_id, role}` | Init `PonderingPanel` → `Listening` |
| Lifecycle | `phase.started` | `{phase, word}` | Advance pondering word highlight |
| Lifecycle | `entities.resolved` | `{people, genes, ambiguous}` | Highlight `@`/`#` pills on active thread |
| Lifecycle | `clarification.requested` | `{prompt, options[]}` | Render clickable clarification chips |
| Lifecycle | `plan.created` | `{plan_hash, fns[]}` | Render collapsible `PlanCard` |
| Lifecycle | `answer.ready` | `{run_id, certainty}` | Mount `AnswerBundle` skeleton + `CertaintyStrip` |
| Lifecycle | `run.completed` | `{duration_ms, audit_seq}` | Freeze timer, switch status to complete |
| Lifecycle | `run.failed` | `{code, request_id}` | Replace with RFC 9457 failure card |
| Lifecycle | `run.cancelled` | `{at_seq}` | Calm `"Stopped by user"` footer note |
| Lifecycle | `heartbeat` | `{ts}` | Keep-alive (no visual noise) |
| Step Trace | `step.started` | `{fn_id, title}` | Append active step row (redacted!) |
| Step Trace | `step.completed` | `{fn_id, duration_ms}` | Mark ✓ + `tabular-nums` ms |
| Step Trace | `step.failed` | `{fn_id, code}` | Mark ✕ (required stops run) |
| Step Trace | `step.skipped` | `{fn_id, reason}` | Mark amber skipped (`F101` fallback) |
| Output | `visual.ready` | `{visual_id, type}` | Mount `ChartFrame` visual inline |
| Output | `narrative.delta` | `{group}` | Append word-group smoothly (`no flicker`) |

---

## 13. Delivery Phasing & End-to-End Care Verification Matrix

### 13.1 UI Build Order Alignment (UX Plan §13)

| Phase | Care Deliverables | Exit Gate |
| :-: | :--- | :--- |
| **U0** | Locked tokens, shell, 15 signature components, `ChartFrame`, WCAG 2.2 AA kit | Storybook + axe-core 0 violations |
| **U1** | Login, MFA, Portal Chooser, Role guard, Assistant Dock (`PonderingPanel` + SSE) | Mock SSE replay + reconnect test pass |
| **U2** | Today, Families, Overview, Pedigree Studio, **Ledger (11)**, **Insights/Graph (12)**, **Risk (13)** | Unknown≠Absent audit + `ConfidenceBand` check |
| **U3** | **What-If (14)**, **Ingestion/Review (15)**, **Reports/Release (16)**, **Copilot/Calc (17)**, **Family (18)**, **Audit/Settings (19)** | E2E `upload → commit v+1 → deduce → release → Family view` |
| **U6** | Print views, i18n keys (`en` + `ta`/`hi` RTL prep), perf budgets, usability tests | LCP ≤1.8s, INP ≤100ms, CLS ≤0.05 |

### 13.2 End-to-End Clinical Smoke Test Script (Acceptance Suite)
1. Sign in as `CLINICIAN` with MFA → confirm `SYNTHETIC DATA` pill and `RS256` role badge appear.
2. Open `FAM-042` → inspect **Ledger (Doc 11)** → confirm zero inline edit buttons, `◌///` hatch on `II-3`, CNV warning on `EV-011`.
3. Scrub Version Scrubber `v7 → v4` → verify amber historical banner → return to `v7`.
4. Open **Insights (Doc 12)** → verify `P01`–`P16` render (including `insufficient_data`) → switch to Graph → run `Explain Connection` (`III-1` ↔ `EV-011`).
5. Open **Risk & Tests (Doc 13)** → verify `UNRESOLVED` banner when `Δ < 0.25`, `ConfidenceBand` bounds on recurrence, `IMPOSSIBLE` modes visible with falsifiers.
6. Launch **Tune Panel (Doc 14)** → toggle `II-3 = HET` → confirm striped simulation banner, dashed border, before→after diff, and zero save-to-ledger button.
7. Upload `.xml` in **Ingestion (Doc 15)** → verify instant rejection → upload valid `.vcf` → verify `R1`–`R9` check + structural diff + optimistic lock commit (`expected_parent_version`).
8. Run **Case Copilot (Doc 17)** → verify 21-word `PonderingPanel` → verify Fixed Calculation Card (`no free Python!`) → save a human-authored `Decision Journal` entry.
9. Assemble & **Preview as Family (Doc 16)** → release 3 blocks (no `%`) → verify Family Mode mobile `390px` (Doc 18) shows `"not tested yet"`, Read-Aloud works, out-of-scope question escalates cleanly.
10. Open **Audit (Doc 19)** as `ADMIN` → click `Verify Chain Now` → verify BLAKE2b chain `verified: true` with UTC timestamp; trigger `Ctrl+Shift+L` idle lock and confirm DOM `inert`.

### 13.3 Cross-Document Care Navigation Index (`11`–`20`)
- [11_ledger_explorer_and_immutability_ux.md](./11_ledger_explorer_and_immutability_ux.md) — Immutable records, assay scopes, `STRICT_UNKNOWN` hatch, Version Scrubber
- [12_insights_hub_and_property_graph_explorer.md](./12_insights_hub_and_property_graph_explorer.md) — `P01`–`P16` detectors, bounded subgraph, `Explain Connection`
- [13_risk_predictions_hypothesis_board_and_tests.md](./13_risk_predictions_hypothesis_board_and_tests.md) — Hypothesis Board, `ConfidenceBand`, `F054`–`F059`, Next Best Test
- [14_what_if_simulation_and_tune_panel.md](./14_what_if_simulation_and_tune_panel.md) — Non-persistent `F089` Tune Panel, sensitivity ribbon, simulation watermark
- [15_ingestion_wizard_validation_and_review_queue.md](./15_ingestion_wizard_validation_and_review_queue.md) — 6 parsers, `R1`–`R9`, SSE progress, `409` optimistic locking, two-key
- [16_reports_composer_and_family_release_centre.md](./16_reports_composer_and_family_release_centre.md) — FHIR R4 (`F104`), CSV neutralization, `Preview as Family`, release/revoke
- [17_case_copilot_chat_and_calculation_cards.md](./17_case_copilot_chat_and_calculation_cards.md) — 21 pondering words, `ChipComposer`, Decision Journal, fixed calculators
- [18_family_mode_portal_and_mobile_ux.md](./18_family_mode_portal_and_mobile_ux.md) — Mobile-first `16–18px` Family portal, Family Guide, Read-Aloud, `.ics`
- [19_audit_compliance_and_settings.md](./19_audit_compliance_and_settings.md) — BLAKE2b hash-chain verify, jobs monitor, AES-256-GCM, auto-lock, settings
- [20_responsive_accessibility_errors_and_backend_map.md](./20_responsive_accessibility_errors_and_backend_map.md) — Master matrix, WCAG 2.2 AA, 18 RFC 9457 errors, 34 OpenAPI paths

---

## 14. Complete Care vs Other Portals Isolation Boundary & RBAC Matrix

Because GenInherit runs three distinct portals on one verified backend, every **Care** frontend route guard mirrors server-side RBAC enforcement (`F001`, `F002`, `F099`). **Menu items the role cannot use are absent — never shown disabled.**

| Capability / Resource | Care (`CLINICIAN`) | Care (`PATIENT_MEDIATED`) | Care (`ADMIN`) | Learn (`STUDENT`) | Research (`RESEARCHER`) |
| :--- | :-: | :-: | :-: | :-: | :-: |
| Full Family Ledger (`v1..vN`) | ✓ Scoped | Released only | ✓ Scoped | Synthetic only | Pooled `<5` supp. |
| Pedigree Studio (4 overlays) | ✓ | Simplified tree | ✓ | Synthetic only | ✕ Absent |
| Insights (`P01`–`P16`) & Graph | ✓ | ✕ Absent | ✓ | Synthetic only | Cohort agg. only |
| Hypothesis Board & Next Test | ✓ | ✕ Absent | ✓ | Synthetic only | ✕ Absent |
| What-If Tune (`F089`) | ✓ Copy only | ✕ Absent | ✓ | What-If Lab | Sensitivity sweep |
| Ingestion & Commit (`R1`–`R9`) | ✓ | ✕ Absent | ✓ | Pedigree Builder | ✕ Absent |
| Reports & Release Centre | ✓ | Read released | ✓ | Export PDF only | Repro bundle |
| Free-Form Python Sandbox | **✕ NEVER** | **✕ NEVER** | **✕ NEVER** | Synthetic Wasm | Server container |
| Fixed Calculation Cards | ✓ | ✕ Absent | ✓ | ✓ | ✓ |
| Decision Journal (Human Note) | ✓ | ✕ Absent | ✓ | ✕ Absent | Analysis log |
| BLAKE2b Audit Verify | ✕ Absent | ✕ Absent | ✓ | ✕ Absent | Self activity |

---

## 15. Complete Deterministic Validation & Error Code Quick-Card (`R1`–`R9` + `P01`–`P16`)

### 15.1 All 9 Integrity Rules Summary (Shared Across Ingestion Doc 15 & Pedigree Lint)
- **`R1`** Sex / Karyotype compatibility (`MALE` + `46,XX` w/o SRY; `FEMALE` + `46,XY`).
- **`R2`** Lifespan & parent-child age bounds (`death >= birth`; gap `[12, 90]` years).
- **`R3`** Acyclic biological DAG (zero ancestor cycles).
- **`R4`** Unique IDs & foreign-key reference integrity.
- **`R5`** Genome build (`GRCh38` / `GRCh37`) & strict epistemic/zygosity enums.
- **`R6`** Ploidy vs zygosity consistency (e.g., X non-PAR hemizygosity).
- **`R7`** Edge types (`NUCLEAR_MOTHER`, `NUCLEAR_FATHER`, `GESTATIONAL_CARRIER`, `SOCIAL_PARENT`).
- **`R8`** Evidence provenance linkage & tier rules (`T1`, `T2`, `T3`).
- **`R9`** Twin group & zygosity consistency (`MZ`, `DZ`, `UNKNOWN`).

### 15.2 All 16 Relationship Pattern Detectors Quick-Index (Insights Doc 12)
| Code | Detector | Code | Detector |
| :-: | :--- | :-: | :--- |
| `P01` | Vertical transmission | `P09` | Co-segregation (`F044`) |
| `P02` | Skipped generation | `P10` | Shared variants |
| `P03` | Male-to-male transmission | `P11` | Genotype-phenotype discordance |
| `P04` | Sex bias (binomial test) | `P12` | Testing gap (`F084`/`F085`) |
| `P05` | Consanguinity loop (`F028`) | `P13` | Conflict propagation (`F022`) |
| `P06` | Maternal-line only (mtDNA) | `P14` | Fragile inference (`F089`) |
| `P07` | Anticipation signal (`F073`) | `P15` | Cohort shift (reference) |
| `P08` | Branch clustering (`F034`) | `P16` | Mendelian inconsistency (neutral copy) |

---

## 16. Client State Management, Caching & Offline Safety Contract

```text
+---------------------------------------------------------------------------------------------------+
| STATE LAYER              | STORAGE POLICY                    | PHI SAFETY RULE                    |
| -------------------------+-----------------------------------+----------------------------------- |
| Access Token (RS256 15m) | In-memory React ref only          | Never persisted to localStorage    |
| Refresh Token (Opaque)   | HttpOnly Secure SameSite cookie   | Rotated atomically via /refresh    |
| Query Cache (Ledger/Run) | Memory-only (TanStack Query)      | Cleared instantly on logout / lock |
| Unsaved Composer Draft   | Session memory (encrypted cache)  | Wiped on sign-out or session end   |
| Display Preferences      | Server profile + safe local hint  | Non-PHI only (density, theme, lang)|
| Family `.ics` Export     | Generated client-side Blob        | Zero gene/variant/diagnosis strings|
+---------------------------------------------------------------------------------------------------+
```

### 16.1 Reduced-Motion Global CSS Baseline (Included Once at App Root)
```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

### 16.2 Global Focus Ring Standard (WCAG 2.2 AA Focus Appearance)
```css
:focus-visible {
  outline: 2px solid #2F7BEA;
  outline-offset: 2px;
  border-radius: 4px;
}
```

### 16.3 Release Sign-Off Checklist (Care Portal Engineering Gate)
- [ ] All 34 OpenAPI routes match `openapi.snapshot.json` (zero undocumented endpoints called).
- [ ] All 18 RFC 9457 error codes mapped to clean non-PHI problem banners with `X-Request-ID` copy.
- [ ] Locked design tokens (`#0A2A5E`, `#1252B8`, `#2F7BEA`, `#C9DEFB`, `#F2F7FE`, `#FFFFFF`, `#0F1B2D`, `#4A5A70`, `#7A8798`, `#DCE5F1`, `#0D9488`, `#D97706`, `#DC2626`) match across every screen.
- [ ] Care portal accent (`--portal-accent: #1252B8`, `--portal-accent-bright: #2F7BEA`, `--portal-soft: #EBF3FF`) verified on active nav, primary CTAs, and focus indicators.
- [ ] `STRICT_UNKNOWN` visually distinct from `VERIFIED_ABSENT` on every table, pedigree, graph, report, and Family card.
- [ ] `SYNTHETIC DATA` pill visible across all Care Clinician and Family screens until production flag toggles off.
- [ ] All automated `axe-core`, keyboard-navigation, `200%` zoom, and grayscale print checks green.
- [ ] Zero free-form Python execution surface exposed to clinicians or family members.
- [ ] Zero git changes performed by design-spec authoring; ready for UI implementation Phase `U0`.

---

*End of GenInherit Care UI/UX Specification Suite (`01`–`20`).*
