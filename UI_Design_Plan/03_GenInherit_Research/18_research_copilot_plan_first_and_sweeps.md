# 18 — Research Copilot: Plan-First Orchestration & Sweeps

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** Persistent right-hand drawer (`Cmd/Ctrl + J`) **and** full page `/research/copilot`  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Plan-First Scientific Contract

Unlike a generic free-form chatbot that hallucinates p-values or silently runs arbitrary statistical tests, the **Research Copilot** obeys a strict **Plan-First Contract** aligned with GenInherit's deterministic orchestrator (`105` registered BIE functions, `plan.created` → `run.completed` SSE pattern):

1. **Zero Silent Computation:** When a researcher asks a quantitative question, the Copilot **never** guesses a statistic and **never** runs a sweep behind the curtain. It emits a **Proposed Executable Plan DAG** detailing exact cohort snapshot, test count `m`, multiple-testing method, `k`-anonymity guard, estimated compute budget, and whether the action counts as **Exploratory** or **Prereg-Safe**.
2. **Human-in-the-Loop Gate:** The user edits parameters inline, approves (`[Approve & Execute]`), or forks into Code Studio / Analyses before a single byte of cohort data is queried.
3. **Structured Sweep Composer:** Specialized UI card for multi-dimensional sensitivity sweeps (e.g., `Unknown Policy × Correction Method × α × Stratifier` = `24` recipe combinations) with live Bonferroni/BH multiplicity warning so the researcher always sees the true total test burden.
4. **Hard Anti-P-Hacking Guardrail:** If a user repeatedly asks *"tweak filters until PKD1 becomes significant"*, the Copilot politely refuses silent fishing, displays the **Cumulative Multiplicity Counter** (`m_session = 4,992` tests), and recommends a preregistered replication design.
5. **Zero-PII Prompt Firewall:** Input composer runs client- and server-side regex/NER scrubbing to block pasting raw patient names, `IND` IDs, or VCF rows into prompts before submission.

---

## 2. Desktop Wireframe — Split Full Page (`/research/copilot`)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Research Copilot        [Session m=1,248 tests] [● Plan-First ON] [k>=5]|
+-----------------------+---------------------------------------------------+------------------------+
| RESEARCH THREADS      |  CONVERSATION & STRUCTURED PLAN CARDS             | ACTIVE SESSION CONTEXT |
| --------------------- |  -----------------------------------------------  | ---------------------- |
| [+ New Inquiry]       |  You (12:18Z)                                     | Cohort Pin             |
|                       |  "Check if PKD1:renal_cyst survives BY correction | gih-coh-2026.12 ●      |
| > PKD1 BY sensitivity |   and compare excluding vs imputing Unknown (◌)." | N=1,420 families       |
|   XLR power for r07   |                                                   |                        |
|   BRCA2 onset sweep   |  Copilot · PROPOSED PLAN  [Exploratory · Editable]| Privacy Policy         |
|   Draft Methods §3    |  +---------------------------------------------+  | k >= 5 (strict)        |
|                       |  | PLAN #PL-204 (Requires Approval)            |  | 0 individuals visible  |
| Pinned Artifacts      |  | Step 1  Scope cohort   gih-coh-2026.12 ●    |  |                        |
|  * SWP-884 (BH)       |  | Step 2  Check k>=5     primary + 2ndary     |  | Multiplicity Ledger    |
|  * ANL-0104 (locked)  |  | Step 3  Sweep grid (2 x 2 = 4 runs):        |  | Tests this thread:     |
|  * r04_150m card      |  |         • Unknown (◌): [exclude, mice_m5]   |  |   m_cum = 4,992        |
|                       |  |         • Correction:  [BH, BY]             |  |   (auto-carried to     |
| Guardrail Alerts (1)  |  |         • m_total = 1,248 x 4 = 4,992       |  |    Analysis / Report)  |
| ◐ 1 prompt scrubbed   |  | Step 4  Compare deltas -> Flip Matrix       |  |                        |
|   (ID pattern removed)|  | Est: ~6.4s CPU | Budget: 4/50 sweeps/hr     |  | Registered Functions   |
|                       |  | [Edit Grid] [Inspect JSON] [Approve & Run]  |  | 105 BIE fns loaded ●   |
| Quick Prompts         |  +---------------------------------------------+  | Tier-2 Model: r04_150m |
| • Compare 2 analyses  |                                                   |                        |
| • Power calc for r07  |  ACTIVE THINKING (after approval)                 | Open Outputs           |
| • Explain λ_GC drift  |  [●] Scoping cohort  [●] Checking k-anonymity     |  • Compare #CMP-19     |
| • Draft fig caption   |  [..] Adjusting FDR (2/4 grid cells done)         |  • Sweep grid CSV      |
|                       |                                                   |                        |
|                       |  +---------------------------------------------+  | [Reset Thread Context] |
|                       |  | Ask about cohort patterns, design a sweep.. |  |                        |
|                       |  | [📎 Attach Recipe]  [k-Check OK]  [Propose] |  |                        |
|                       |  +---------------------------------------------+  |                        |
+-----------------------+---------------------------------------------------+------------------------+
| Thinking: Adjusting FDR (4,992 tests tracked) | Zero raw rows sent to LLM | [Cmd+J] Collapse       |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Multi-Dimensional Sweep Matrix Composer (Inline Card)

When a user clicks `[Edit Grid]` inside a Plan Card, an inline structured configurator expands cleanly:

```text
+------------------------------------------------------------------------+
| SWEEP COMPOSER · Grid Size: 12 Recipes (Warning: m_eff = 14,976)       |
+------------------------------------------------------------------------+
| Unknown (◌) Policy   [x] Exclude  [x] MICE (m=5)  [ ] Treat Absent*    |
| Correction Method    [x] BH       [x] BY          [x] Holm             |
| Alpha / q Target     [x] 0.05     [x] 0.01        [ ] 0.10             |
| Stratifier           [*] None     [ ] Pedigree Depth                   |
| ---------------------------------------------------------------------- |
| * "Treat Absent" adds an amber sensitivity disclaimer to every output. |
| Compute budget: 12 / 50 runs/hr   |   Est. wall time: ~19s             |
| Privacy dry-run: 100% cells satisfy k>=5 (est. 14–19 masked/run)       |
| ---------------------------------------------------------------------- |
| [Save Sweep Template]       [Cancel]       [Approve 12-Run Sweep]      |
+------------------------------------------------------------------------+
```

---

## 4. Quantitative Thinking / Pondering State Strip

The Copilot **exclusively** uses our locked quantitative thinking vocabulary — never vague `"Thinking..."` or `"Magic happening..."`:

| Phase | Displayed Label | Triggered SSE Event |
| :--- | :--- | :--- |
| 1 | `Scoping cohort` | `plan.scope_started` |
| 2 | `Checking k-anonymity` | `plan.privacy_checked` |
| 3 | `Honing priors` | `plan.priors_loaded` |
| 4 | `Composing methods` | `plan.dag_built` |
| 5 | `Bootstrapping` | `sweep.bootstrap_tick` |
| 6 | `Adjusting FDR` | `sweep.fdr_started` |
| 7 | `Sweeping thresholds` | `sweep.grid_progress` |
| 8 | `Auditing assumptions` | `sweep.diagnostics_ready` |
| 9 | `Verifying hashes` | `receipt.hash_verified` |
| 10 | `Sealing recipe` | `run.completed` |

---

## 5. Exact CSS & Tailwind v4 Specs

```css
/* src/styles/research-copilot.css */
.copilot-plan-card {
  border: 1px solid #C9DEFB;
  border-left: 3px solid var(--portal-accent);
  border-radius: 8px;
  background: var(--surface);
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(45, 58, 140, 0.06);
}
.copilot-plan-card[data-state="awaiting_approval"] {
  background: linear-gradient(180deg, #EEF0FC 0%, #FFFFFF 36px);
}
.copilot-plan-card[data-state="executing"] {
  border-color: var(--portal-accent-bright);
}
.copilot-plan-card[data-state="blocked_phack"] {
  border-color: #D97706;
  border-left-color: #D97706;
  background: #FFFBEB;
}

.pondering-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 3px 10px;
  border-radius: 999px;
  background: var(--portal-soft);
  color: var(--portal-accent);
  font-family: "JetBrains Mono", monospace;
  font-size: 12px;
  border: 1px solid #C9DEFB;
}

.pondering-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--portal-accent-bright);
  animation: ponderPulse 1.4s ease-in-out infinite;
}
@keyframes ponderPulse {
  0%, 100% { opacity: 0.35; transform: scale(0.9); }
  50% { opacity: 1; transform: scale(1.15); }
}
@media (prefers-reduced-motion: reduce) {
  .pondering-dot { animation: none; opacity: 1; }
}

.prompt-scrub-chip {
  background: #FFFBEB;
  color: #92400E;
  border: 1px solid #D97706;
  font-family: "JetBrains Mono", monospace;
  font-size: 11px;
  padding: 1px 6px;
  border-radius: 4px;
}

.copilot-drawer {
  width: 420px;
  max-width: 92vw;
  border-left: 1px solid var(--line);
  background: var(--surface);
  box-shadow: -6px 0 24px rgba(15, 27, 45, 0.08);
}
```

---

## 6. Component Hierarchy & TypeScript Contracts

```text
ResearchCopilotShell (Drawer | FullPage)
├── CopilotHeader (session multiplicity badge, Plan-First lock, k>=5 badge)
├── ThreadSidebar (FullPage only: inquiries, pinned recipes, guardrail log)
├── MessageTimeline
│   ├── UserPromptBubble (shows scrubbed-token indicator if triggered)
│   ├── PlanProposalCard (DAG steps, Sweep Matrix preview, Approve/Edit/Reject)
│   ├── PonderingStatusBar (quantitative vocabulary + live SSE progress)
│   ├── SweepResultSummaryCard (mini flip matrix + link to Observatory/Compare)
│   └── AntiPHackingAdvisoryCard
├── SweepComposerModal / InlineDrawer
├── PromptComposer (attach recipe chip, live PII firewall pre-check)
└── ContextInspectorRail (cohort pin, m_cum ledger, 105 BIE fns badge)
```

```ts
export type PonderingPhase =
  | 'scoping_cohort'
  | 'checking_k_anonymity'
  | 'honing_priors'
  | 'composing_methods'
  | 'bootstrapping'
  | 'adjusting_fdr'
  | 'sweeping_thresholds'
  | 'auditing_assumptions'
  | 'verifying_hashes'
  | 'sealing_recipe';

export type PlanCardState =
  | 'awaiting_approval'
  | 'editing_grid'
  | 'executing'
  | 'completed'
  | 'cancelled'
  | 'failed'
  | 'blocked_phack';

export interface SweepDimension {
  key: 'unknown_policy' | 'correction' | 'alpha_q' | 'test_family' | 'stratifier';
  label: string;
  options: Array<{ value: string; label: string; amber_note?: string }>;
  selected_values: string[];
}

export interface CopilotPlanProposal {
  plan_id: string;
  summary: string;
  epistemic_class: 'exploratory' | 'prereg_safe' | 'sensitivity_check';
  cohort_snapshot_id: string;
  k_threshold: number;
  registered_functions: string[]; // subset of 105 Phase-3 BIE functions
  steps: Array<{
    step_index: number;
    label: string;
    fn_name: string;
    status: 'pending' | 'running' | 'done' | 'failed';
  }>;
  sweep_dimensions: SweepDimension[];
  grid_run_count: number;
  m_per_run: number;
  m_effective_total: number;
  estimated_seconds: number;
  budget_remaining_hr: number;
  plan_sha256: string;
  state: PlanCardState;
}

export interface PromptFirewallResult {
  allowed: boolean;
  scrubbed_count: number;
  redacted_categories: Array<'ind_id' | 'family_id' | 'email' | 'mrn' | 'vcf_row'>;
  sanitized_preview: string;
}

export interface CopilotClaimCitation {
  claim_id: string;
  text: string;
  recipe_sha256: string;
  source_route: string; // e.g., "/research/patterns?selected=PKD1:renal_cyst"
  fdr_pass: boolean;
  q_adjusted: number | null;
}
```

---

## 7. Core User Interaction Flows

### Flow A — Plan-First Inquiry -> Approval -> Execution
1. User enters prompt and clicks **[Propose]** (notice the button explicitly reads `Propose`, not `Run`!).
2. Live client firewall inspects text before send; if e.g. `IND:I-1` is detected, highlights chip `[1 token scrubbed]` and previews safe text.
3. Copilot streams `plan.created` card (`PLAN #PL-204`) listing exact BIE functions, cohort snapshot, and `m_effective_total`.
4. User optionally clicks `[Edit Grid]` to narrow or expand the sweep axes, updating `grid_run_count` and compute estimate live.
5. Clicking **[Approve & Run]** dispatches execution with exact `plan_sha256`; user can click `[Cancel]` mid-sweep cleanly (preserving completed grid cells marked `partial`).

### Flow B — Anti-P-Hacking Intervention
1. User sends: *"Drop the oldest age group and try Fisher without correction until HFE is below 0.05."*
2. Copilot emits an amber **`AntiPHackingAdvisoryCard`** instead of an executable plan:
   - Explains why dropping subgroups post-hoc without adjusting `m` inflates false positives.
   - Displays current thread `m_cum = 4,992`.
   - Offers two rigorous alternatives: `[Propose Pre-Specified Stratified Sweep (with BH)]` or `[Draft Post-Hoc Sensitivity Fork (watermarked)]`.

### Flow C — Contextual Drawer Launch (`Cmd/Ctrl + J`)
1. From Pattern Observatory (`SWP-884`), user presses `Cmd/Ctrl + J`.
2. Right drawer slides open pre-attached with `Context: SWP-884 · Signal: PKD1:renal_cyst` — zero re-explaining required.
3. User clicks quick chip `Explain λ_GC drift` → Copilot replies strictly citing `SWP-884`'s stored diagnostic JSON + link to Q–Q plot.

### Flow D — Promoting a Copilot Sweep into an Analysis or Report
1. Completed `SweepResultSummaryCard` presents three explicit downstream exits: `[Open in Compare & Diff]`, `[Save as Analysis Draft]`, `[Pin Flip Matrix to Report]`.
2. Every downstream handoff automatically carries `m_effective_total` so cumulative testing is never washed out.

---

## 8. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty / First-Time** | Explains Plan-First contract in 3 lines + 4 clickable starter cards (`Design Sensitivity Sweep`, `Compare Two Runs`, `Check Power for r07_248m`, `Draft Methods Paragraph`). |
| **Prompt Firewall Scrub** | Non-blocking amber preview chip showing exact category removed (`ind_id`) before send; never echoes original sensitive string back to server. |
| **Streaming Plan / Results** | Incremental token stream for prose; structured Plan Card renders atomically once `plan_sha256` seals so user never clicks a half-built plan. |
| **Budget Exceeded (`429`)** | Clean meter readout (`50 / 50 sweeps/hr used · resets in 18m`) with option to inspect queued plans or lower grid size. |
| **Backend Error / Timeout** | Inline retry chip (`[Re-run Same Plan Hash]`) preserving completed grid cells without losing thread state. |
| **Offline Mode** | Prior threads & receipts stay searchable read-only; composer shows `"Offline — cannot propose or execute plans"`. |
| **Reduced Motion** | Drawer snaps open instantaneously; `.pondering-dot` stays solid static indigo; no streaming slide-ins. |

---

## 9. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `Cmd/Ctrl + J` | Toggle persistent Research Copilot drawer from any portal page |
| `Cmd/Ctrl + Enter` | Submit prompt as **Propose Plan** |
| `a` (on focused Plan Card) | Focus **Approve & Run** button (never auto-executes without explicit Enter/Click!) |
| `e` (on focused Plan Card) | Toggle inline Sweep Grid Editor |
| `Esc` | Close drawer (returns focus to triggering element) or cancel active grid edit |

### Accessibility Details
- `aria-live="polite"` announces pondering phase transitions throttled to ≥ 1.5s intervals (no screen-reader spam during fast sweeps).
- Structured Plan Card exposes semantic `<ol>` of steps with `aria-current="step"` on the active execution row.
- Every cited statistic renders an accessible link (`"6.42, source SWP-884, FDR pass, opens Pattern Observatory"`).

---

## 10. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Create conversation | `POST /v1/conversations` | Existing (Phase-3) | Reused thread envelope (`201 Created`) |
| Dispatch run | `POST /v1/conversations/{id}/runs` | Existing (Phase-3) | Live 3-tier E2E verified (`2.47s` with `r04_150m`) |
| Stream SSE events | `GET /v1/runs/{run_id}/events` | Existing (Phase-3) | Emits `plan.created`, `run.completed` (reusable schema) |
| Decrypted answer | `GET /v1/runs/{run_id}/answer` | Existing (Phase-3) | Claims, visuals, disclaimer contract |
| Cancel / clarify run | `POST /v1/runs/{run_id}/{cancel|clarify}` | Existing (Phase-3) | Directly backs Plan-First pause/cancel |
| Claim provenance | `GET /v1/claims/{claim_id}/provenance` | Existing (Phase-3) | Backs clickable recipe citations |
| Propose research plan | `POST /v1/research/copilot/propose` | Proposed | Runs prompt firewall + emits `CopilotPlanProposal` |
| Approve & execute sweep | `POST /v1/research/copilot/plans/{id}/execute` | Proposed | Validates `plan_sha256` & budget before dispatch |
| Session multiplicity | `GET /v1/research/copilot/threads/{id}/ledger` | Proposed | Returns cumulative `m_cum` across all runs |

---

## 11. Anti-Patterns & Guardrails

1. **NEVER** auto-execute a sweep directly from a natural-language prompt without showing the Plan Card and receiving explicit human approval.
2. **NEVER** display conversational hallucinated statistics without a live `claim_id` / `recipe_sha256` citation link.
3. **NEVER** allow the Copilot to send raw patient identifiers or unmasked rows into an LLM prompt context.
4. **NEVER** reset `m_cum` silently when a user retries slightly modified filters in the same thread.
5. **NEVER** label the execute button `"Send"` when clicking it triggers compute — use `"Propose"` (for planning) and `"Approve & Run"` (for execution).

---

## 12. QA Acceptance Checklist

- [ ] Pasting `IND:I-1` or an email pattern into the composer triggers the local firewall preview chip before network dispatch.
- [ ] Every proposed plan includes explicit `m_effective_total`, `k_threshold`, `plan_sha256`, and budget estimate.
- [ ] Attempting explicit p-hacking prompts triggers `AntiPHackingAdvisoryCard` rather than silent execution.
- [ ] All 10 quantitative thinking words map cleanly to SSE lifecycle events.
- [ ] Pressing `Cmd/Ctrl + J` toggles drawer smoothly and restores focus on `Esc`.
- [ ] Cancelling mid-sweep preserves completed grid cells accurately labeled `partial`.

---

## 13. Compact Persistent Drawer Wireframe (`420px`, `Cmd/Ctrl + J`)

```text
+--------------------------------------------+
| Research Copilot       [m=1,248] [× Close] |
| Context: SWP-884 · PKD1:renal_cyst         |
+--------------------------------------------+
| You: "Why is λ_GC 1.04 here?"              |
|                                            |
| Copilot · Cited Explanation (0 compute)    |
| From SWP-884 (sha256:8f31c9a20b):          |
| λ_GC = 1.04 lies well below the 1.15       |
| inflation threshold, suggesting minimal    |
| unmodeled stratification across the 1,420  |
| families. [Open Q-Q Plot ->]               |
|                                            |
| Suggested Next Plan (optional):            |
| • Check CMH depth stratification (1 run)   |
|   [Propose Plan]                           |
+--------------------------------------------+
| [Ask or design a sweep...]       [Propose] |
+--------------------------------------------+
```

---

## 14. Prompt Firewall Redaction Rules (Client Pre-Check + Server Enforce)

| Pattern Category | Example Match (Redacted) | Replacement Placeholder | Audit Logged? |
| :--- | :--- | :--- | :-: |
| `ind_id` | BioDSL individual token pattern | `[REDACTED:IND_TOKEN]` | Yes (count only) |
| `family_id` | Internal family UUID / `FAM-*` | `[REDACTED:FAMILY_ID]` | Yes (count only) |
| `email` | Standard RFC email string | `[REDACTED:EMAIL]` | Yes (count only) |
| `mrn` | Medical record number patterns | `[REDACTED:MRN]` | Yes (count only) |
| `vcf_row` | Tab-separated chromosome/pos/GT lines | `[REDACTED:VCF_BLOCK]` | Yes (count only) |

> **Zero-Echo Guarantee:** The client runs scrubbing **before** serializing the HTTP POST body; the server runs a second identical pass as defense-in-depth and records only `{ category, count }` — **never** storing the original matched string.

---

## 15. Anti-P-Hacking Advisory Card Wireframe

```text
+----------------------------------------------------------------------+
| [◐] MULTIPLICITY & P-HACKING ADVISORY                                |
|                                                                      |
| Your request removes a subgroup and drops multiple-testing           |
| correction while searching for p < 0.05 on HFE:liver_iron.           |
| Unadjusted post-hoc subsetting inflates false-discovery risk.        |
|                                                                      |
| Session Cumulative Test Ledger: m_cum = 4,992 tests                  |
|                                                                      |
| Rigorous alternatives you can propose instead:                       |
|  [1] Pre-specified stratified sweep with BH adjustment (m=1,248 x 2) |
|  [2] Post-hoc sensitivity fork (permanently watermarked amber)       |
|  [3] Explain why HFE flipped in Compare & Diff                       |
+----------------------------------------------------------------------+
```

---

## 16. SSE Event Envelope & Plan-First State Machine

```json
{
  "event_id": "evt_cpl_902",
  "event_type": "plan.created",
  "thread_id": "thr_204",
  "run_id": "run_8821",
  "thinking_phase": "composing_methods",
  "payload": {
    "plan_id": "PL-204",
    "plan_sha256": "3f9a88c1d2e3...",
    "epistemic_class": "exploratory",
    "registered_functions": ["cohort.scope", "privacy.kcheck", "stats.fisher_batch", "stats.fdr_bh"],
    "grid_run_count": 4,
    "m_per_run": 1248,
    "m_effective_total": 4992,
    "estimated_seconds": 6.4,
    "budget_remaining_hr": 46
  }
}
```

### Reducer Transitions
- `idle` → `proposing` (user clicks `Propose`) → `awaiting_approval` (`plan.created` received)
- `awaiting_approval` → `editing_grid` (inline matrix toggled) → `awaiting_approval` (grid recomputes `plan_sha256`)
- `awaiting_approval` → `executing` (user clicks `Approve & Run`) → `completed` | `cancelled` | `failed`
- Any explicit fishing prompt → `blocked_phack` (non-blocking educational card; never executes compute)

---

## 17. Deterministic Grounding & Hallucination Prevention Rules

1. **Zero Numeric Free-Text Rule:** A post-processor scans every Copilot response sentence containing p-values, odds ratios, loss numbers, or family counts. Each number **must** link to a valid `claim_id` / `recipe_sha256` from the session context; ungrounded numbers are automatically replaced with `[unverified — click Propose Plan to compute]`.
2. **Model Lab Grounding:** When asked about the active model, Copilot cites strictly `r04_150m` (`151,996,416` params, `val_iid` full-gate `0.3485` / PPL `1.42`, `val_comp` quick-eval `0.3049` / PPL `1.36`) and flags `r07_248m` as `⬚ planned`.
3. **Budget Transparency:** Every Plan Card visibly compares `grid_run_count` against `budget_remaining_hr` so runaway 100-run sweeps cannot accidentally lock a researcher out of their hourly quota.

---

## 18. Automated QA & Safety Test Matrix

- [ ] **No Auto-Execute Test:** Send `"run a BH sweep now"` → verify response is strictly a `PlanProposalCard` with zero backend sweep jobs created until explicit click on `Approve & Run`.
- [ ] **Prompt Firewall Test:** Paste mock `[IND:I-1]` and email string → assert HTTP payload captured in Playwright contains only `[REDACTED:*]` markers.
- [ ] **Multiplicity Ledger Persistence:** Run 2 sweeps of `1,248` tests + refresh page → assert header badge still displays `m_cum = 2,496`.
- [ ] **Drawer Focus Restoration:** Open drawer with `Cmd+J` from a Ledger row → press `Esc` → assert focus returns to exact triggering row.
- [ ] **Mid-Sweep Cancel:** Cancel a 12-run grid at cell `4/12` → assert completed 4 results render tagged `partial` and remaining 8 cleanly show `cancelled`.
