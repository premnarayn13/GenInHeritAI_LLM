# 17 — Case Copilot Chat, Pondering Trace, Decision Journal & Calculation Cards

```text
==============================================================================================================
 DOCUMENT : 17_case_copilot_chat_and_calculation_cards.md
 PORTAL   : GenInherit Care (Clinician Mode — /care/chat & persistent Assistant Dock Ctrl+/)
 IDEOLOGY : "The Case Room" — deterministic orchestration, never a chatbot, zero free-form clinical Python.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : /v1/conversations/*, /v1/runs/* (SSE persist-first replay), F001–F105, 12 intents T01–T12,
            48 role×intent plans, Idempotency-Key, clarify/cancel endpoints, AES-256-GCM encrypted messages
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Design Stance

**Case Copilot** is not a generic free-text chatbot — it is the **conversational front door to the deterministic Phase-3 orchestration graph**. Every clinician message becomes an auditable, idempotent **Run** that:

1. Classifies intent across **`T01`–`T12`** (or safely redirects `OUT_OF_SCOPE`).
2. Selects **5–8 functions** (`Quick`/default cap `8`) or up to **`12` functions** (`Deep` mode) from the **105-function registry (`F001`–`F105`)** across **48 role×intent plans**.
3. Executes strictly gated envelope & domain steps, streaming **persist-first redacted SSE events** (`Last-Event-ID` safe replay — never exposing raw payloads in trace rows).
4. Renders a **structured `AnswerBundle` skeleton** — never a naked prose paragraph — with `CertaintyStrip`, `EvidenceChips`, embedded `ChartFrame` visuals, and mandatory **`What would change this`**.
5. Keeps **the clinician in charge**: offers **`Record My Decision`** (**Decision Journal** — strictly clinician-authored, never AI-written) and **Fixed Clinical Calculation Cards** (reviewed deterministic calculators — **NO free-form Python execution** for safety and regulatory governance).

---

## 2. Shell Modes: Dock, Side Panel & Full-Page Case Chat

- **Full-Page Route:** `/care/chat` (and `/care/families/:familyId/chat?conversationId=`)
- **Dock Mode (`Ctrl+/`):** Compact bottom bar floating cleanly inside any Care page; expands into a `440px` right-hand **Side Panel** keeping the Pedigree Studio or Ledger visible beside the thread.
- **Role Personality ("Case Copilot"):** Concise, evidence-first, never reassuring without verified data. Always distinguishes **Observed / Inferred / Unknown**.
- **Hard Guardrails (Never):** Never recommends treatment, never prescribes medication, never marks anything as a diagnosis, never releases blocks to Family mode, never mutates the Ledger, and never executes arbitrary Python code.

### 2.1 High-Fidelity ASCII Wireframe — Full-Page Case Chat (Desktop 1440px)

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [FAM-042 Smith-Cohort v] [v7 · a91f0c]  [AES-256-GCM Encrypted] [SYNTHETIC DATA]     |
+--------------------+-----------------------------------------------------------------+---------------------+
| CONVERSATIONS      | CASE COPILOT — Thread: "LMNA inheritance & future child"        | TOOLS & JOURNAL     |
| [+ New Thread]     | --------------------------------------------------------------- | Tabs: [Calc][Journ.]|
| [Search tokens...] | YOU (14:08) · Quick · Anchored to v7                            | ------------------- |
|                    | "How did @III-1 inherit #LMNA c.1521G>A, and what's the risk?"  | FIXED CALCULATORS   |
| • LMNA inheritance |                                                                 | (No free Python!)   |
|   v7 · 4 turns     | +- STRUCTURED ANSWER BUNDLE (run_84d2 · plan_hash: e9a2…) -----+|                     |
| • Lab conflict?    | | [Intent: T03 Deduce]  [Plan: 7 fns v]  [Ledger v7] [↗ Export] || [Kinship φ]         |
|   v7 · 2 turns     | | [✦ Weighing inheritance patterns… 2.8s ▾]  (PonderingPanel)   || [Carrier + Age]     |
| • What-if II-3 neg | |   ✓ Scoping family record                        0.12s        || [Penetrance Adj.]   |
|   v6 · ⚠ stale     | |   ✓ Peeling untested relatives (F051)            0.64s        || [Hardy-Weinberg]    |
|                    | |   ✓ Auditing draft against lattice (F065)        0.41s        ||                     |
| SUGGESTED HUNTS    | | ------------------------------------------------------------- || ------------------- |
| (from P01–P16):    | | HEADLINE: Autosomal dominant leads, but UNRESOLVED (Δ=0.14)   || DECISION JOURNAL    |
| • Explain P02 gap  | | CertaintyStrip: [ ● Observed 6 | ◐ Inferred 3 | ◌/// Unk. 2 ] || (Clinician-authored)|
| • Compare Lab A/B  | |                                                               || +1 Note (14:11)     |
| • Test II-3 what-if| | BODY: I-1 and III-1 carry heterozygous LMNA [● EV-004]        || "Ordering II-3 seq. |
|                    | | [● EV-011]; II-3 has not been tested [◌/// F018]. De novo     || prior to counseling |
|                    | | remains strained until maternal status resolves [F054].       || — Dr. Nair"         |
|                    | |                                                               || [+ Record Decision] |
|                    | | VISUAL: [ChartFrame: Mini Pedigree Overlay (F091)] [Table]    ||                     |
|                    | | WHAT WOULD CHANGE THIS: II-3 HET → AD 94%; II-2 WT → De novo  ||                     |
|                    | | MINIMUM TEST: Targeted LMNA seq for ◌/// II-3 (0.78 bits)     ||                     |
|                    | | ACTIONS: [+ Report] [⊞ Tune] [★ Flag 2nd Op.] [Record Dec.]   ||                     |
|                    | | FOOTER: Decision support only · [👍][👎][Unclear] [Why this?] ||                     |
|                    | +---------------------------------------------------------------+|                     |
|                    |                                                                 |                     |
|                    | +- CHIPCOMPOSER (Ctrl+/) --------------------------------------+|                     |
|                    | | [@III-1] [#LMNA]  Ask about this family, or type / command... ||                     |
|                    | | Mode: (*Quick*) ( Deep ≤12 ) ( Explain-steps )  [📎] [Send ↑] ||                     |
|                    | +---------------------------------------------------------------+|                     |
+--------------------+-----------------------------------------------------------------+---------------------+
```

---

## 3. PonderingPanel & Complete 21 Thinking Words Vocabulary

While a run executes, the **PonderingPanel** displays a calm, animated (or static under reduced motion) headline cycling through our **exact 21 curated clinical thinking/pondering words** matched deterministically to the live `F001`–`F105` phase & function executing:

| # | Pondering Word | Phase / Triggered Functions | Example Expanded Trace Label |
| :-: | :--- | :--- | :--- |
| 1 | **Listening** | `run.started` / request ingest | `"Listening to your question…"` |
| 2 | **Distilling** | `F003` `classify_intent` | `"Distilling intent (T01–T12)…"` |
| 3 | **Parsing** | `F004` `extract_entities` | `"Parsing people, genes & variants…"` |
| 4 | **Scoping** | `F001`, `F002`, `F005` | `"Scoping permissions & family record…"` |
| 5 | **Gathering** | `F013`–`F016`, `F018`–`F019` | `"Gathering verified ledger facts…"` |
| 6 | **Tracing** | `F017`, `F029`, `F069` | `"Tracing provenance & pedigree paths…"` |
| 7 | **Indexing** | `F076`, `F039`–`F042`, `F082` | `"Indexing ClinVar, gnomAD & HPO…"` |
| 8 | **Cross-checking** | `F021`, `F022`, `F024`, `F038` | `"Cross-checking assays, conflicts & homology…"` |
| 9 | **Honing** | `F012`, `F034`, `F047`, `F048` | `"Honing local subpedigree & locus class…"` |
| 10 | **Weighing** | `F050`, `F044`, `F049` | `"Weighing inheritance patterns…"` |
| 11 | **Eliminating** | `F050` falsifiers, `F054`, `F059` | `"Eliminating impossible modes…"` |
| 12 | **Peeling** | `F051`, `F052`, `F053` | `"Peeling carrier posteriors…"` |
| 13 | **Calibrating** | `F060`, `F067`, `F072` | `"Calibrating bounds & penetrance…"` |
| 14 | **Drafting** | `F062`, `F063`, `F064` | `"Drafting structured deduction…"` |
| 15 | **Auditing** | `F065`, `F026`, `F032` | `"Auditing draft against biology rules…"` |
| 16 | **Reconciling** | `F066`, `F022` | `"Reconciling overrides & conflicts…"` |
| 17 | **Verifying** | `F099`, `F102`, `F103` | `"Verifying citations & certainty language…"` |
| 18 | **Composing** | `F100`, `F101`, `F088` | `"Composing concise clinical summary…"` |
| 19 | **Framing** | `F090`–`F098` | `"Framing pedigree & risk visuals…"` |
| 20 | **Polishing** | Final formatting & sanitization | `"Polishing structured answer layout…"` |
| 21 | **Finalizing** | `F105`, `answer.ready`, `run.completed` | `"Finalizing & recording audit trail…"` |

### 3.1 Redaction & Streaming Rules (Persist-First SSE)
- Every event is persisted to `run_events(run_id, seq)` before streaming (`id: N`, `event: <type>`, `data: <single-line JSON>`).
- **All 16 `EventType` values supported:**
  - Lifecycle: `run.started`, `phase.started`, `entities.resolved`, `clarification.requested`, `plan.created`, `answer.ready`, `run.completed`, `run.failed`, `run.cancelled`, `heartbeat`
  - Step trace (**strictly redacted** — zero raw inputs/outputs!): `step.started`, `step.completed`, `step.failed`, `step.skipped`
  - Output deltas: `visual.ready`, `narrative.delta` (rendered **word-group by word-group**, never jerky single-char flicker)
- **Reconnect:** Sends `Last-Event-ID` / `?after_seq=` on disconnect — deduplicating by monotonic `seq`.
- **Cooperative Cancel:** Always-visible subtle `Stop` button calls `POST /v1/runs/{run_id}/cancel`.
- **Degradable Step Skip:** If Tier 2 model or narrator (`F063`, `F100`) is unavailable, the row shows calm amber `skipped: model unavailable — deterministic template used (F101)`.

---

## 4. ChipComposer (`@`, `#`, `/`), Modes & Clarifications

### 4.1 Mention & Slash Command Triggers

| Trigger | Scope | Glassmorphic Picker Shows | Example Token |
| :-: | :--- | :--- | :--- |
| **`@`** | People | Non-ghost + ghost pedigree IDs with epistemic badge | `@III-1`, `@II-3` |
| **`#`** | Entities | Genes, normalized HGVS variants, HPO phenotypes | `#LMNA`, `#HP:0001639` |
| **`/`** | Commands | `/plan`, `/hunt`, `/tune`, `/calc`, `/compare`, `/export` | `/hunt conflicts` |

### 4.2 Execution Mode Chips
- **`Quick`** *(default)*: Concise deterministic plan (`≤ 8` selectable functions). Fast triage under 3s.
- **`Deep`**: Expands planner cap to **`≤ 12` functions**, including literature/knowledge lookups (`F039`–`F042`, `F082`) and special mechanism gates (`F054`–`F059`).
- **`Explain-steps`**: Expands `PonderingPanel` automatically with one-line rationale beneath each executed function row (`F098` reasoning flow visual).

### 4.3 Clarification Option Chips
When `clarification.requested` fires (e.g., ambiguous `"she"` or low classifier confidence), crisp tappable **option chips** appear directly inside the thread:
`[● II-2 (Unaffected sister)]  [◌/// II-3 (Mother, untested)]  [Cancel]`
Clicking sends `POST /v1/runs/{run_id}/clarify` (`{ choice }`) and resumes the exact run seamlessly.

---

## 5. Fixed Clinical Calculation Cards (NO Free-Form Python!)

For patient-safety, reproducibility, and regulatory clarity, **clinicians do NOT receive a free-form Python sandbox**. Instead, Case Copilot provides **4 reviewed, deterministic Calculation Cards** (fixed formulas, editable validated inputs, `Show Formula` transparency toggle, copy-to-note output):

```text
+--------------------------------------------------+  +--------------------------------------------------+
| 🧮 KINSHIP & INBREEDING (φ / F)          [fx]   |  | 🧮 CARRIER POSTERIOR WITH AGE            [fx]   |
| Relation: (●) Full sib  ( ) 1st cousin  ( ) Custom|  | Prior risk (P₀): [ 0.500 ]  Penetrance λ: [0.72] |
| Common ancestors: 2   Paths: n1=1, n2=1          |  | Age-elapsed frac: [ 0.65 ]  Current status: [Unaf]|
| ------------------------------------------------ |  | ------------------------------------------------ |
| Kinship φ = 0.2500   |  Offspring F = 0.2500     |  | Adjusted P(carrier | unaff., age):  ◐ 34.4%      |
| Relationship coeff (2φ): 0.5000                  |  | Bounds (λ ± 0.15): [ 27.1% – 41.2% ]             |
| [Show formula]  [Insert in Note]  [Reset]        |  | [Show Bayes formula]  [Insert in Note]           |
+--------------------------------------------------+  +--------------------------------------------------+
| 🧮 PENETRANCE CONDITIONER               [fx]   |  | 🧮 HARDY-WEINBERG CARRIER FREQUENCY      [fx]   |
| Disease incidence (prevalence q²): [ 0.00025 ]   |  | Allele freq (q): [ 0.0158 ]  (from gnomAD F040)  |
| Modifier factor (sex/age):         [ 0.80    ]   |  | Assumed HWE: Equilibrium, panmictic pop.         |
| ------------------------------------------------ |  | ------------------------------------------------ |
| P(affected | genotype+): ◐ 64.0% [56–72%]        |  | Carrier (2pq): ◐ 3.11%  (~1 in 32)  | WT: 96.86% |
| [Show formula]  [Insert in Note]                 |  | Caveat: Population stratification (check F040)   |
+--------------------------------------------------+  +--------------------------------------------------+
```

---

## 6. Decision Journal (Clinician-Authored — Never AI-Written)

The **Decision Journal** answers governance audits (*"Why did the care team choose X when the AI flagged UNRESOLVED?"*).
- **Strict Authorship Rule:** Every entry carries a locked author badge (`Dr. A. Nair · Clinician`), timestamp, ledger version (`v7`), optional linked claim IDs (`EvidenceChips`), and free-text **clinical rationale written solely by the clinician** — zero AI auto-fill or ghost-writing button.
- **Categories:** `Working Interpretation` · `Test Order Rationale` · `Defer / Watchful Waiting` · `Second Opinion Request` · `Family Release Note`.
- **Immutability:** Once saved, entries are append-only (addendums create linked follow-up notes, never silent overwrites) and logged via `F105`.

---

## 7. Exact CSS Tokens & Tailwind Specs

```css
/* Case Copilot, PonderingPanel, ChipComposer & Calculation Cards */
.answer-bundle-card {
  background: #FFFFFF;
  border: 1px solid #DCE5F1;
  border-radius: 12px;
  padding: 16px 18px;
}

.pondering-panel {
  background: #F2F7FE;
  border: 1px solid #C9DEFB;
  border-radius: 8px;
  padding: 8px 12px;
}

.pondering-word-shimmer {
  background: linear-gradient(90deg, #0A2A5E 0%, #2F7BEA 50%, #0A2A5E 100%);
  background-size: 200% auto;
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  animation: ponderShimmer 2.4s linear infinite;
}

@keyframes ponderShimmer {
  0%   { background-position: 200% center; }
  100% { background-position: -200% center; }
}

.chip-composer-shell {
  background: #FFFFFF;
  border: 1px solid #DCE5F1;
  border-radius: 12px;
  box-shadow: 0 4px 18px rgba(10, 42, 94, 0.05);
  transition: border-color 140ms ease, box-shadow 140ms ease;
}

.chip-composer-shell:focus-within {
  border-color: #2F7BEA;
  box-shadow: 0 0 0 3px rgba(47, 123, 234, 0.14);
}

.calc-card {
  background: #FFFFFF;
  border: 1px solid #DCE5F1;
  border-radius: 10px;
  padding: 12px;
}

.decision-journal-entry {
  background: #F8FAFD;
  border: 1px solid #DCE5F1;
  border-left: 3px solid #0A2A5E;
  border-radius: 8px;
  padding: 10px 12px;
}

@media (prefers-reduced-motion: reduce) {
  .pondering-word-shimmer {
    animation: none;
    background: none;
    -webkit-text-fill-color: #0A2A5E;
  }
}
```

### 7.1 Tailwind Utility Recipes

| Element | Classes |
| :--- | :--- |
| Mention Chip (`@III-1`) | `inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-[#EBF3FF] border border-[#C9DEFB] text-[#0A2A5E] text-[12px] font-medium` |
| Entity Chip (`#LMNA`) | `inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-[#F0FDFA] border border-[#0D9488]/30 text-[#0F766E] font-mono text-[11.5px]` |
| CertaintyStrip Bar | `flex h-2.5 rounded-full overflow-hidden border border-[#DCE5F1] bg-[#F2F7FE]` |
| Mode Chip (Active) | `px-2.5 py-1 rounded-full bg-[#1252B8] text-white text-[12px] font-semibold` |
| Mode Chip (Inactive) | `px-2.5 py-1 rounded-full bg-[#F2F7FE] text-[#4A5A70] border border-[#DCE5F1] hover:border-[#2F7BEA] text-[12px]` |
| Glassmorphic `@/#//` Menu | `bg-white/95 backdrop-blur-md border border-[#DCE5F1] rounded-[10px] shadow-[0_12px_28px_rgba(10,42,94,0.14)] max-h-[240px] overflow-y-auto p-1` |

---

## 8. TypeScript Prop & Data Contracts

```ts
export type PonderingWord =
  | 'Listening' | 'Distilling' | 'Parsing' | 'Scoping' | 'Gathering'
  | 'Tracing' | 'Indexing' | 'Cross-checking' | 'Honing' | 'Weighing'
  | 'Eliminating' | 'Peeling' | 'Calibrating' | 'Drafting' | 'Auditing'
  | 'Reconciling' | 'Verifying' | 'Composing' | 'Framing' | 'Polishing'
  | 'Finalizing';

export type CopilotMode = 'quick' | 'deep' | 'explain';

export type SseEventType =
  | 'run.started' | 'phase.started' | 'entities.resolved'
  | 'clarification.requested' | 'plan.created' | 'answer.ready'
  | 'run.completed' | 'run.failed' | 'run.cancelled' | 'heartbeat'
  | 'step.started' | 'step.completed' | 'step.failed' | 'step.skipped'
  | 'visual.ready' | 'narrative.delta';

export interface RunTraceStepDTO {
  seq: number;
  fn_id: string;                 // e.g., "F051"
  title: string;                 // redacted trace label from REGISTRY.md
  status: 'started' | 'completed' | 'failed' | 'skipped';
  duration_ms?: number;
  degraded_reason?: string;
  rationale?: string;            // shown in Explain-steps mode
}

export interface AnswerBundleDTO {
  run_id: string;
  conversation_id: string;
  ledger_version: number;
  current_ledger_version: number;
  intent_code: string;           // "T01".."T12"
  plan_hash: string;
  plan_functions: Array<{ fn_id: string; reason: string }>;
  headline: string;
  certainty_counts: { observed: number; inferred: number; unknown: number };
  sections: Array<{
    heading: string;
    body_markdown: string;
    claim_ids: string[];
  }>;
  visuals: Array<{ visual_id: string; type: string; spec: Record<string, unknown> }>;
  what_would_change_this: string[];
  minimum_test_summary?: string;
  disclaimer: string;
  degraded_mode: boolean;
}

export interface DecisionJournalEntry {
  entry_id: string;
  family_id: string;
  ledger_version: number;
  author_id: string;
  author_display: string;
  category: 'WORKING_INTERP' | 'TEST_ORDER' | 'DEFER' | 'SECOND_OPINION' | 'FAMILY_NOTE';
  clinician_rationale: string;   // Strictly human-authored
  linked_claim_ids: string[];
  created_at: string;
  audit_hash_prefix: string;
}

export type CalculatorKind = 'kinship' | 'carrier_age' | 'penetrance' | 'hwe';

export interface ChipComposerProps {
  familyId: string;
  ledgerVersion: number;
  mode: CopilotMode;
  disabled?: boolean;
  offline?: boolean;
  onModeChange: (mode: CopilotMode) => void;
  onSubmit: (payload: {
    question: string;
    mentions: Array<{ kind: 'person' | 'entity' | 'command'; token: string }>;
    mode: CopilotMode;
    idempotencyKey: string;
  }) => void;
  onCancelActiveRun?: () => void;
}
```

---

## 9. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Empty Thread** | Calm welcome card with `Suggested Hunts` generated deterministically from active `P01`–`P16` insights (never LLM-invented fluff). | Click any starter chip to send. |
| **Streaming Run** | PlanCard renders first (`plan.created`), PonderingPanel pulses current word (`Weighing…`), visuals pop into `ChartFrame` as `visual.ready` arrives, prose flows word-group by word-group (`narrative.delta`). | Always-visible **`Stop`** button (`cancel`). |
| **Degraded (Tier 2/Narrator Down)** | Calm blue strip: *"Deterministic mode: F001–F060 calculations verified; narrative rendered via template (`F101`)."* | Zero failure panic. |
| **Required Step Failed** | Answer replaced by clean failure card (`E_TIER1`, `E_DATA`, `E_TIMEOUT`) with `X-Request-ID`. Never presents partial prose as conclusion. | **`Retry Run`** / **`Inspect Ledger`** |
| **Stream Disconnected** | Silent auto-reconnect passing `Last-Event-ID`; subtle pill `"Reconnecting…"` appears only after `>2s` disconnect. Zero duplicate steps. | Manual **`Reconnect now`** after 3 retries. |
| **Ledger Advanced** | Older answer carries amber ribbon: **`Computed at v6 — record is now v7. [Re-run at v7]`**. | One-click replay run. |
| **Offline** | Composer disabled with tooltip `"Case Copilot requires backend orchestration"`; encrypted cached thread history stays readable. Fixed Calculation Cards continue working 100% locally! | Auto-re-enables online. |
| **Reduced Motion** | Pondering word shimmer disabled (`solid #0A2A5E`), prose deltas appear cleanly in paragraph chunks, drawer opens instantly. | Honors `prefers-reduced-motion`. |

---

## 10. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `Ctrl+/` | Toggle / focus Case Copilot dock or composer | App global |
| `Enter` / `Shift+Enter` | Send message / insert newline | Composer focused |
| `@` / `#` / `/` | Open People / Entity / Command glassmorphic picker | Composer focused |
| `Esc` | Close picker → else blur composer / collapse dock | Global |
| `Alt+1` / `Alt+2` / `Alt+3` | Switch mode (`Quick` / `Deep` / `Explain-steps`) | Composer focused |
| `Alt+P` | Expand / collapse **PonderingPanel** trace | Thread focused |
| `Alt+J` | Open **Decision Journal** new entry drawer | Case Chat |
| `Ctrl+Shift+C` | Open **Calculation Cards** drawer | Case Chat |

---

## 11. WCAG 2.2 AA Accessibility Rules

1. **Streaming Without Screen-Reader Spam:** Do **not** wrap raw word-group `narrative.delta` chunks inside `aria-live="assertive"`. Announce lifecycle milestones politely (`"Analyzing… 7 functions planned"`, `"Answer ready"`).
2. **Structured Answer Landmarks:** Every `AnswerBundle` wraps in `<article aria-label="Case Copilot answer, intent T03, ledger version 7">` with semantic headings (`h3`) for Headline, Body, What Would Change This, and Minimum Test.
3. **Mention Picker ARIA:** Uses `role="combobox"` + `aria-activedescendant` + `role="listbox"` so `@`, `#`, `/` selections work fluidly via arrow keys + `Enter`.
4. **Calculator Input Labels:** Every numeric input in Fixed Calculation Cards links to explicit `<label>` + unit + formula region (`aria-describedby`).
5. **Contrast:** Shimmer gradient fallback `#0A2A5E` on `#F2F7FE` (`13.8:1`); `#0F766E` entity chips on `#F0FDFA` (`5.3:1`).

---

## 12. Backend API & Function Registry Mapping

| Feature | Endpoint / Function | Contract |
| :--- | :--- | :--- |
| Conversations CRUD & Search | `POST/GET/DELETE /v1/conversations*` | AES-256-GCM encrypted; metadata search via `entities_json` |
| Start Idempotent Run | `POST /v1/conversations/{id}/runs` | Requires `Idempotency-Key`; returns `202` (`422 E_IDEMPOTENCY` on body mismatch) |
| Stream / Replay Events | `GET /v1/runs/{run_id}/events?after_seq=` | Persist-first SSE + `Last-Event-ID` + heartbeat |
| Fetch Structured Answer | `GET /v1/runs/{run_id}/answer` | Decrypted `AnswerBundle` + citations + disclaimer |
| Clarify / Cancel / Export | `POST /v1/runs/{id}/clarify`, `/cancel`, `/exports` | Cooperative cancel; `json\|csv\|fhir` export |
| Claim Provenance Popover | `GET /v1/claims/{claim_id}/provenance` | Returns confidence basis, plan hash, `ClaimEvidenceRow` |
| Intent & Plan Selection | `F003`, `F004`, `F012` | 12 intents (`T01`–`T12`), 48 role×intent plans, caps 8/12 |
| Audit & Uncertainty | `F065`, `F102`, `F103`, `F105` | Self-verify audit, citations, wording, BLAKE2b log |
| Decision Journal Store | **Backend Extension (UX Plan §12 #8)** | Append-only clinician notes linked to evidence |

---

## 13. Anti-Patterns (Strictly Forbidden)

1. **NEVER give clinicians a free-form Python execution box.** Only reviewed, deterministic **Calculation Cards** are permitted in Care.
2. **NEVER render a wall-of-text LLM reply without `CertaintyStrip`, `EvidenceChips`, and `What would change this`.**
3. **NEVER leak raw Blackboard inputs/outputs, patient names, or prompts into `PonderingPanel` trace rows.**
4. **NEVER auto-write or pre-populate `Decision Journal` clinician rationale with AI prose.**
5. **NEVER omit `Idempotency-Key` on `POST /v1/conversations/{id}/runs`.**
6. **NEVER hide the `Stop` / cancel button during a streaming run.**
7. **NEVER lose trace steps or duplicate events across SSE reconnects** — always key by monotonic `seq`.
8. **NEVER silently swallow `OUT_OF_SCOPE` requests** — show a polite scope redirect referencing qualified clinical judgment.
9. **NEVER let Case Copilot release report blocks or mutate the Ledger directly.**
10. **NEVER use playful slang or emojis inside PonderingPanel or AnswerBundle headlines.** Keep the tone calm, precise, and clinical.

---

## 14. Complete 12 Intents (`T01`–`T12`) — Case Copilot Plan Preview

| Intent | Clinician Question Archetype | Typical Functions Chosen (Cap 8 / Deep 12) | Default Visual (`F090`) |
| :-: | :--- | :--- | :--- |
| `T01` | "What verified facts & lab reports do we have?" | `F013`, `F015`, `F017`, `F021`, `F024` | Provenance list |
| `T02` | "Map carriers across generations." | `F025`, `F030`, `F034`, `F077`, `F091` | Pedigree DAG (`F091`) |
| `T03` | "How did III-1 inherit this?" | `F047`, `F048`, `F050`, `F051`, `F063`, `F065`, `F084` | Pedigree + Lattice |
| `T04` | "Why is X-linked ruled out?" | `F047`, `F050`, `F097`, `F098`, `F102` | Hypothesis lattice |
| `T05` | "What is the recurrence risk for a future child?" | `F051`, `F053`, `F060`, `F067`, `F093` | Risk breakdown (`F093`) |
| `T06` | "Compute kinship / inbreeding / LOD." | `F027`, `F028`, `F044`, `F049`, `F095` | Kinship heatmap |
| `T07` | "Search ClinVar, gnomAD, and ledger variants." | `F035`, `F039`, `F040`, `F076`, `F082` | Evidence table |
| `T08` | "Aggregate carriers per generation." | `F077`, `F078`, `F094` | Segregation heatmap |
| `T09` | "Compare two labs / individuals side by side." | `F014`, `F021`, `F022`, `F038` | Side-by-side Diff |
| `T10` | "Audit MVC admissibility & integrity rules." | `F022`, `F024`, `F026`, `F032`, `F038` | Audit checklist |
| `T11` | "Which minimal test settles this?" | `F083`, `F084`, `F085`, `F086`, `F087` | Ranked test cards |
| `T12` | "What if mother tests negative?" | `F089`, `F050`, `F051`, `F060`, `F097` | Simulation diff |

---

## 15. Persist-First SSE Event Sequence Wireframe (`GET /v1/runs/{id}/events`)

```text
id: 1   event: run.started        data: {"conversation_id":"cnv_42","role":"CLINICIAN","ledger_v":7}
id: 2   event: phase.started      data: {"phase":"scoping","word":"Listening"}
id: 3   event: entities.resolved  data: {"people":["III-1"],"genes":["LMNA"],"ambiguous":false}
id: 4   event: plan.created       data: {"plan_hash":"e9a21f40","fns":["F047","F050","F051","F084","F091"]}
id: 5   event: step.started       data: {"fn_id":"F050","title":"Weighing inheritance patterns"}
id: 6   event: step.completed     data: {"fn_id":"F050","duration_ms":142}   (NO inputs/outputs leaked!)
id: 7   event: visual.ready       data: {"visual_id":"vis_01","type":"pedigree_dag"}
id: 8   event: narrative.delta    data: {"group":"Autosomal dominant leads, "}
id: 9   event: narrative.delta    data: {"group":"but remains UNRESOLVED (Δ = 0.14)."}
id: 10  event: answer.ready       data: {"run_id":"run_84d2","certainty":{"obs":6,"inf":3,"unk":2}}
id: 11  event: run.completed      data: {"duration_ms":2840,"audit_seq":4813}
```

### 15.1 `OUT_OF_SCOPE` Redirect Wireframe (Safety Guard `F007`)
```text
+---------------------------------------------------------------------------------------------------+
| ℹ Outside GenInherit Decision-Support Scope                                                       |
| GenInherit provides genomic pedigree and variant decision support only — not clinical diagnosis,  |
| prescribing, dosage advice, or unrelated tasks. Please consult appropriate clinical guidelines.   |
| [Try instead: "What is the recurrence risk for III-1?"]  [Compare two lab reports]                |
+---------------------------------------------------------------------------------------------------+
```

### 15.2 Fixed Calculation Cards — Reviewed Formula Reference
- **Kinship & Inbreeding:** $\phi_{AB} = \sum_{C} \left(\frac{1}{2}\right)^{n_1 + n_2 + 1} (1 + F_C)$; $F_{\text{offspring}} = \phi_{\text{parents}}$; relationship $r = 2\phi$.
- **Carrier Posterior with Age:** $P(C \mid \text{unaff.}, a) = \frac{P_0 (1 - \lambda f(a))}{P_0 (1 - \lambda f(a)) + (1 - P_0)}$, where $f(a) \in [0, 1]$ is cumulative age-penetrance fraction.
- **Hardy-Weinberg Equilibrium:** $p + q = 1$; carrier frequency $2pq$; homozygous affected $q^2$; notes stratification caveat via gnomAD (`F040`).
- **Input Validation:** Rejects `NaN`, negative frequencies, `p > 1`, or `f(a) > 1` inline with `tabular-nums` rounding (`4` decimals for $\phi$, `1` decimal for `%`).

### 15.3 QA & Safety Acceptance Checklist
- [ ] All 21 pondering words map deterministically to real orchestration phases (`F001`–`F105`).
- [ ] Zero free-form Python editor or code-eval endpoint exists anywhere in Care mode.
- [ ] `Decision Journal` clearly marks entries as **Clinician-Authored** with zero AI draft fill.
- [ ] `Stop` button sends `POST /v1/runs/{id}/cancel` and settles cleanly to `run.cancelled`.
- [ ] Clarification chips resume `awaiting_clarification` runs without losing thread state.
- [ ] Reconnect with `Last-Event-ID` replays missed events with zero duplicate steps or prose flickers.

---

*Next specification: [18_family_mode_portal_and_mobile_ux.md](./18_family_mode_portal_and_mobile_ux.md)*
