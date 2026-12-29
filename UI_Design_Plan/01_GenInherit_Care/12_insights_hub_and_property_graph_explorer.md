# 12 — Insights Hub & Property Graph Explorer

```text
==============================================================================================================
 DOCUMENT : 12_insights_hub_and_property_graph_explorer.md
 PORTAL   : GenInherit Care (Clinician Mode — /care/families/:id/insights)
 IDEOLOGY : "The Case Room" — surface structural family signals with zero black-box claims.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : GET /v1/families/{id}/insights, GET /v1/families/{id}/graph, GET /v1/families/{id}/graph/explain
            Detectors P01–P16 | Job: insight_recompute | Functions F017, F029, F044, F073, F076
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Design Stance

The **Insights Hub** surfaces all **16 deterministic relationship-pattern detectors (`P01`–`P16`)** and pairs them with a bounded, interactive **Property Graph Explorer** explaining *how* any two people, variants, phenotypes, or evidence records connect across the family graph.

Every detector in GenInherit is a pure deterministic function `(graph, knowledge, params) -> list[DetectedInsight]` — **never** an LLM hallucination. The UI enforces three core clinical truths:

1. **Insufficient Data is an Honest Output.** When a detector has too little evidence (e.g., `P01` with 0 affected parent-child edges, or `P07` anticipation with fewer than 2 generations of onset ages), it renders with status `insufficient_data` — calm, muted, explaining exactly what is missing rather than hiding the card or inventing a weak score.
2. **Stale Insights Never Pretend to be Current.** Whenever the family ledger advances (`v7 → v8`) before the background `insight_recompute` job completes, affected cards drop to `stale` state with a hairline amber badge and one-click refresh indicator.
3. **Every Graph View Is Bounded & Explainable.** Subgraphs respect server-side `MAX_SUBGRAPH_NODES` and `MAX_SUBGRAPH_EDGES` limits centered on a user-chosen anchor node (`?center=&radius=2`) to prevent unreadable hairballs and guarantee fast 60fps interaction. Clicking any two nodes triggers **`Explain Connection`** (`GET /v1/families/{id}/graph/explain?src=&dst=`) rendering the exact shortest provenance path step-by-step.

---

## 2. Route, Shell Integration & Layout Architecture

- **Primary Route:** `/care/families/:familyId/insights`
- **Sub-View Switcher (Segmented Control):** `Detector Cards` | `Property Graph` | `Split View` (default on ≥1440px: `Detector Cards`, with quick toggle to `Property Graph`)
- **Query Parameters:**
  - `view=cards|graph|split`
  - `status=ALL|active|insufficient_data|stale`
  - `category=ALL|transmission|structure|segregation|quality|cohort`
  - `detector=P01..P16`
  - `center=<node_id>` & `radius=1|2|3` (graph mode)
  - `explainSrc=<node_id>&explainDst=<node_id>` (opens Shortest Path Provenance Card)

### 2.1 High-Fidelity ASCII Wireframe — Detector Cards View

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [FAM-042 Smith-Cohort v] [v7 · a91f0c]  [Insights: 11 active · 2 stale] [SYNTHETIC]  |
+------------+-----------------------------------------------------------------------+-----------------------+
| SIDEBAR    | INSIGHTS HUB — Deterministic Pattern Detectors (P01–P16)              | CONTEXT DRAWER (360px)|
|            | --------------------------------------------------------------------- | [X] Close             |
| Family     | VIEW: [* Detector Cards *] [ Property Graph ] [ Split View ]          |                       |
|  Overview  | STATUS: [All (16)] [Active (9)] [Insufficient (5)] [⚠ Stale (2)]      | P02 — SKIPPED GEN.    |
|  Pedigree  | GROUP:  [All] [Transmission] [Structure] [Segregation] [Quality]      | Strength: 2.0 · v1.0  |
|  Ledger    | [Sort: Strength v]  [Search P-code or entity...]  [⟳ Recompute Status]| --------------------- |
| >Insights  | --------------------------------------------------------------------- | PLAIN STATEMENT       |
|  Risk      | +-- ⚠ STALE BANNER (if ledger advanced) ----------------------------+ | Unaffected II-2 links |
|  Timeline  | | 2 insights computed on v6. Job `insight_recompute` queued. [Check]| | affected I-1 & III-1. |
|  Reports   | +-------------------------------------------------------------------+ |                       |
|            |                                                                       | EVIDENCE CHIPS        |
|            | +-- BENTO GRID (3 columns @ 1440px, gap 14px, radius 10px) ---------+ | [● I-1] [○/◌ II-2]    |
|            | | [P01] ACTIVE       4.0 | [P02] ACTIVE       2.0 | [P03] INSUFF.   | | [● III-1] [EV-011]    |
|            | | Vertical transm.       | Skipped generation     | Male-to-male    | |                       |
|            | | 4 affected parent-     | Unaffected bridge II-2 | 0 informative   | | CAVEATS               |
|            | | child edges observed.  | links I-1 -> III-1.    | father-son pairs| | • Incomplete pen. or  |
|            | | [I-1->II-1] [II-1->..] | [I-1] [II-2] [III-1]   | Need paternal   | |   untested status may |
|            | | [Pedigree] [Ask]       | [Pedigree] [Ask]       | testing.        | |   mimic skipping.     |
|            | +------------------------+------------------------+-----------------+ |                       |
|            | | [P05] ACTIVE       0.06| [P12] ACTIVE       HIGH| [P13] ⚠ STALE   | | [Show on Pedigree]    |
|            | | Consanguinity loop     | Testing gap            | Conflict prop.  | | [Open in Graph]       |
|            | | Shared ancestors found | II-3 untested; max     | Computed on v6; | | [Ask Case Copilot]    |
|            | | between II-1 & II-2.   | info-gain node.        | ledger is v7.   | +-----------------------+
|            | | [F=0.0625] [Pedigree]  | [◌ II-3] [Risk & Test] | [⟳ Pending...]  |
|            | +------------------------+------------------------+-----------------+
+------------+-----------------------------------------------------------------------+
```

### 2.2 High-Fidelity ASCII Wireframe — Property Graph Explorer View

```text
+------------------------------------------------------------------------------------------------------------+
| VIEW: [ Detector Cards ] [* Property Graph *] [ Split View ]   Center: [III-1 v]  Radius: ( )1 (●)2 ( )3   |
| Edge Filter: [x] PARENT_OF  [x] CARRIES  [x] HAS_PHENOTYPE  [x] SUPPORTED_BY   [ ] Non-genomic             |
+--------------------------------------------------------------------+---------------------------------------+
|  SVG/CANVAS BOUNDED GRAPH  (28 / 60 max nodes · 34 / 120 edges)    | EXPLAIN CONNECTION                    |
|                                                                    | Src: [● III-1]  ↔  Dst: [EV-011]      |
|      (I-1 ●) ──PARENT_OF──> [II-1 ◐] ──PARENT_OF──> [III-1 ●] ★    | [Swap]  [Explain Shortest Path]       |
|         │                      │                        │  │       | ------------------------------------- |
|      CARRIES                CARRIES               CARRIES  HAS_PH. | PATH (2 hops · verified):             |
|         ▼                      ▼                        ▼  ▼       |                                       |
|    <LMNA c.1521>          <LMNA c.1521>           <LMNA> (HP:1639) |  1. [● III-1]                         |
|         │                   /     \                     │          |     ── CARRIES (VERIFIED_PRESENT) ──> |
|     SUPP_BY          SUPP_BY       SUPP_BY          SUPP_BY        |  2. <VAR: LMNA c.1521G>A>             |
|         ▼              ▼             ▼                  ▼          |     ── SUPPORTED_BY (Tier T1) ──>     |
|     [EV-004]       [EV-009]      [EV-011]           [EV-011]       |  3. [EV-011 · NGS Panel v4]           |
|                                                                    |                                       |
|   ◌/// II-3 (untested — isolated from CARRIES verified edges)      | PROVENANCE NOTES                      |
|   ⬚ III-2 (ghost — dashed edge, faded)                             | • Zero inferred shortcuts in path     |
|                                                                    | • Assay exclusion: No CNV/del         |
|  [Legend: ● Person ○/◌ Unk ◆ Variant ◇ HPO ■ Ev.]  [Fit] [Zoom]   | [Pin Path] [Open Ledger] [Ask Copilot]|
+--------------------------------------------------------------------+---------------------------------------+
```

---

## 3. Complete Catalog of All 16 Deterministic Detectors (`P01`–`P16`)

Every card carries a consistent semantic category badge, deterministic `P-code` (`JetBrains Mono`), plain-language title, strength metric (`tabular-nums`), evidence chips, and caveats.

| Code | Backend Function | Category | Plain-Language Meaning | Key Visual & Action |
| :-: | :--- | :--- | :--- | :--- |
| `P01` | `detect_p01_vertical_transmission` | Transmission | Affected/carrier parent-to-child edges | Highlights parent-child chains on Pedigree |
| `P02` | `detect_p02_skipped_generation` | Transmission | Unaffected bridge linking ancestor & descendant signals | Amber caution note: penetrance vs untested |
| `P03` | `detect_p03_male_to_male` | Transmission | Father-to-son transmission (rules out strict X-linked) | Links directly to Hypothesis Board (`F050`) |
| `P04` | `detect_p04_sex_bias` | Transmission | Skewed male/female affected ratio (binomial test) | Inline `p`-value + CI chip |
| `P05` | `detect_p05_consanguinity_loop` | Structure | Shared ancestor loop between partners | Displays inbreeding coefficient `F` (`F028`) |
| `P06` | `detect_p06_maternal_line_only` | Transmission | Strictly matrilineal transmission (mtDNA signal) | Flags paternal absence caveat |
| `P07` | `detect_p07_anticipation` | Transmission | Earlier onset age in successive generations | Mann-Whitney U chip + links to onset curve (`F073`) |
| `P08` | `detect_p08_branch_clustering` | Structure | Phenotype/variant concentrated in one sub-branch | Highlights branch subpedigree (`F034`) |
| `P09` | `detect_p09_cosegregation` | Segregation | Variant co-travels with phenotype across meioses | Displays LOD / LR summary (`F044`) |
| `P10` | `detect_p10_shared_variants` | Segregation | Multiple relatives sharing candidate variants | Lists shared HGVS chips |
| `P11` | `detect_p11_discordance` | Segregation | Genotype-phenotype mismatch (e.g., affected WT) | Suggests phenocopy (`F074`) or incomplete pen. |
| `P12` | `detect_p12_testing_gap` | Quality | High-value untested relatives (`STRICT_UNKNOWN`) | Primary CTA: **`View Next Best Test`** (`F084`) |
| `P13` | `detect_p13_conflict_propagation` | Quality | Downstream conclusions impacted by lab conflict | Amber border; links to Ledger Conflicts (`F022`) |
| `P14` | `detect_p14_fragile_inference` | Quality | Leading hypothesis flips if 1 fact changes | Links directly to What-If Lab (Doc 14) |
| `P15` | `detect_p15_cohort_shift` | Cohort | Family deviates from reference cohort distribution | Displays suppressed comparison context |
| `P16` | `detect_p16_mendelian_inconsistency` | Quality | Potential non-Mendelian inheritance / parentage flag | Subtle clinical wording — never accuses parentage |

> **Clinical Safety Rule for `P16`:** UI copy uses neutral laboratory terminology (*"Mendelian inconsistency observed — consider sample swap, de novo event, allelic dropout, or parentage verification (`F032`)"*). Never uses accusatory language.

---

## 4. Visual Tokens, Node Shapes & Exact CSS/Tailwind Specs

### 4.1 Property Graph Node Shape Grammar (Color-Blind Safe)

| Node Type | SVG Shape | Fill & Stroke | Label Placement |
| :--- | :--- | :--- | :--- |
| `Individual` | Circle (`r=18`) | Epistemic state fill (`●`, `○`, `◌` SVG `<pattern>` hatch, `◐` zigzag, `⬚` dashed) | Below node, `12px Inter` |
| `Variant` | Diamond / Rotated Square | `#EBF3FF` fill, `1.5px solid #1252B8` | Below node, `JetBrains Mono` |
| `Phenotype` (HPO) | Rounded Hexagon | `#F2F7FE` fill, `1.5px solid #0D9488` | Below node, truncated 18 chars |
| `Evidence` | Rectangle (`rx=4`) | `#FFFFFF` fill, `1.5px solid #0A2A5E`, tiny tier tag (`T1`/`T2`/`T3`) | Inside + below |
| `Gene` / `Locus` | Pill Capsule | `#0A2A5E` fill, `#FFFFFF` text | Centered inside |

### 4.2 Exact CSS Rules

```css
/* Insights Cards & Bounded Property Graph */
.insight-card {
  background: var(--surface, #FFFFFF);
  border: 1px solid var(--line, #DCE5F1);
  border-radius: 10px;
  padding: 14px 16px;
  transition: border-color 140ms ease, background-color 140ms ease;
}

.insight-card:hover {
  border-color: var(--brand-500, #2F7BEA);
}

.insight-card--insufficient {
  background: #F8FAFD;
  border-style: dashed;
  border-color: #C9DEFB;
  color: var(--ink-600, #4A5A70);
}

.insight-card--stale {
  background: #FFFCF5;
  border-color: rgba(217, 119, 6, 0.45);
  box-shadow: inset 3px 0 0 #D97706;
}

.insight-card--conflict {
  box-shadow: inset 3px 0 0 #D97706;
}

.insight-strength-bar {
  height: 5px;
  border-radius: 999px;
  background: #EBF3FF;
  overflow: hidden;
}

.insight-strength-fill {
  height: 100%;
  background: linear-gradient(90deg, #2F7BEA, #1252B8);
  border-radius: 999px;
}

.graph-canvas-wrap {
  background-color: #FFFFFF;
  background-image: radial-gradient(#DCE5F1 1px, transparent 1px);
  background-size: 20px 20px;
  border: 1px solid var(--line, #DCE5F1);
  border-radius: 10px;
}

.graph-edge-verified { stroke: #1252B8; stroke-width: 1.75; }
.graph-edge-absent   { stroke: #2F7BEA; stroke-width: 1.25; stroke-dasharray: 2 3; }
.graph-edge-unknown  { stroke: #7A8798; stroke-width: 1.25; stroke-dasharray: 4 4; }
.graph-edge-conflict { stroke: #D97706; stroke-width: 2.25; }
.graph-edge-path     { stroke: #0D9488; stroke-width: 3.5; filter: drop-shadow(0 0 3px rgba(13,148,136,0.35)); }
.graph-edge-nongen   { stroke: #94A3B8; stroke-width: 1.25; stroke-dasharray: 6 3; opacity: 0.7; }
```

### 4.3 Tailwind Recipes

| Component | Classes |
| :--- | :--- |
| View Switcher Container | `inline-flex p-0.5 rounded-[8px] bg-[#EBF3FF] border border-[#C9DEFB]` |
| Active Segment Button | `px-3 py-1.5 rounded-[6px] bg-white text-[#0A2A5E] text-[13px] font-semibold border border-[#C9DEFB]` |
| Detector Code Pill | `font-mono text-[11px] font-semibold px-1.5 py-0.5 rounded bg-[#EBF3FF] text-[#1252B8] tabular-nums` |
| Stale Badge | `inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-[#FEF6E7] text-[#92400E] text-[11px] font-medium border border-[#D97706]/30` |
| Cap Meter Pill | `font-mono text-[12px] px-2 py-1 rounded-[6px] bg-[#F2F7FE] border border-[#DCE5F1] text-[#4A5A70] tabular-nums` |
| Graph Node Popover | `bg-white/95 backdrop-blur-md border border-[#DCE5F1] rounded-[10px] shadow-[0_12px_28px_rgba(10,42,94,0.12)] p-3` |

---

## 5. TypeScript Prop & Data Contracts

```ts
export type DetectorCode =
  | 'P01' | 'P02' | 'P03' | 'P04' | 'P05' | 'P06' | 'P07' | 'P08'
  | 'P09' | 'P10' | 'P11' | 'P12' | 'P13' | 'P14' | 'P15' | 'P16';

export type InsightStatus = 'active' | 'insufficient_data' | 'stale';

export type InsightCategory =
  | 'transmission'
  | 'structure'
  | 'segregation'
  | 'quality'
  | 'cohort';

export interface DetectedInsightDTO {
  type: DetectorCode;
  title: string;
  strength: number;
  status: InsightStatus;
  entities: string[];
  evidence_ids: string[];
  caveats: string[];
  details: Record<string, string | number | boolean | null | string[]>;
  detector_version: string;
  computed_at_version: number;
  current_ledger_version: number;
  recompute_job_status?: 'idle' | 'queued' | 'running' | 'failed';
}

export type GraphNodeType =
  | 'Individual'
  | 'Variant'
  | 'Phenotype'
  | 'Evidence'
  | 'Gene';

export type GraphEdgeType =
  | 'PARENT_OF'
  | 'PARTNER_OF'
  | 'CARRIES'
  | 'HAS_PHENOTYPE'
  | 'SUPPORTED_BY'
  | 'IN_GENE';

export interface PropertyGraphNode {
  node_id: string;
  node_type: GraphNodeType;
  label: string;
  epistemic_state?: 'VERIFIED_PRESENT' | 'VERIFIED_ABSENT' | 'STRICT_UNKNOWN' | 'CONFLICTING';
  is_ghost?: boolean;
  tier?: 'T1' | 'T2' | 'T3';
  attrs: Record<string, unknown>;
}

export interface PropertyGraphEdge {
  edge_id: string;
  src: string;
  dst: string;
  edge_type: GraphEdgeType;
  state?: 'VERIFIED_PRESENT' | 'VERIFIED_ABSENT' | 'STRICT_UNKNOWN' | 'CONFLICTING';
  non_genomic?: boolean;
  label?: string;
}

export interface PropertySubgraphResponse {
  family_id: string;
  version: number;
  center: string;
  radius: number;
  truncated: boolean;
  limits: { max_nodes: number; max_edges: number };
  nodes: PropertyGraphNode[];
  edges: PropertyGraphEdge[];
}

export interface GraphExplainPathResponse {
  family_id: string;
  src: string;
  dst: string;
  connected: boolean;
  hops: number;
  steps: Array<{
    from_node: PropertyGraphNode;
    edge: PropertyGraphEdge;
    to_node: PropertyGraphNode;
    plain_explanation: string;
  }>;
  provenance_notes: string[];
}

export interface InsightsHubProps {
  familyId: string;
  ledgerVersion: number;
  onShowOnPedigree: (entityIds: string[], detector?: DetectorCode) => void;
  onOpenLedgerRecord: (recordId: string) => void;
  onOpenWhatIf: (focusEntities: string[]) => void;
  onAskCopilot: (prompt: string, entityChips: string[]) => void;
}
```

---

## 6. Interaction Flows

### 6.1 Inspecting a Detector Card
1. User clicks any `DetectedInsightDTO` card → `360px` Context Drawer springs open showing: full plain-language statement, strength explanation, clickable **EvidenceChips** (opening `ProvenancePopover` on hover/click), deterministic **Caveats** list, and raw JSON `details` toggle (for clinical geneticists).
2. **`Show on Pedigree`** switches to `/care/families/:id/pedigree?overlay=insights&highlight=P02&entities=I-1,II-2,III-1`.
3. **`Open in Graph`** switches directly to `Property Graph` view centered on the first entity with `radius=2`.
4. **`Ask Case Copilot`** expands the dock with `@` entity chips and a grounded prompt (e.g., `"Explain why P02 skipped generation fired and what single test resolves it"`).

### 6.2 Bounded Graph Navigation & "Explain Connection"
1. User enters **Property Graph** view. Initial request fetches `?center=<proband_id>&radius=2`.
2. Double-clicking any node **re-centers** the subgraph around that node (`radius` preserved). If the family exceeds `MAX_SUBGRAPH_NODES` or `MAX_SUBGRAPH_EDGES`, a calm top-right pill reads: `Truncated at 60 nodes — double-click a relative or reduce radius to 1`.
3. Shift-clicking (or choosing **Set Source** → **Set Destination** from the node popover) selects two nodes (`src`, `dst`) and invokes `GET /v1/families/{id}/graph/explain?src=...&dst=...`.
4. Matched shortest path edges animate cleanly in `#0D9488` teal stroke (`3.5px`), non-path nodes dim to `30%` opacity, and the **Explain Connection** panel lists each hop with its epistemic state and assay scope caveat.
5. Non-genomic edges (`GESTATIONAL_CARRIER`, `SOCIAL_PARENT`) are hidden by default and only revealed when the user checks **`Non-genomic`** — visually dashed `#94A3B8` so they are never mistaken for biological inheritance paths.

### 6.3 Recompute & Stale Card Tracking
- When any card returns `status: "stale"`, the top banner checks `GET /v1/admin/jobs` (for admins) or shows polite status polling indicator (`insight_recompute`). Once refreshed, cards cross-fade (`180ms`) into `active` status and announce count via `aria-live="polite"`.

---

## 7. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual Specification | Recovery / Next Action |
| :--- | :--- | :--- |
| **Loading (Cards)** | 6 bento skeleton cards with shimmer header pill, 2 body lines, chip row. | Automatic abort on filter changes. |
| **Loading (Graph)** | Centered radial node skeleton (`5` soft pulsing circles connected by hairlines) inside dotted canvas with `"Loading bounded subgraph…"`. | Preserves previous graph dimmed until new center settles. |
| **Empty (All Insufficient)** | Calm banner: *"Not enough verified data yet for active pattern detection."* Lists `P12` testing gap guidance if available. | **`Go to Ledger`** or **`Upload Data`** |
| **No Path Found (Graph)** | Explain Connection panel shows dashed broken link icon: *"No genomic or evidence path connects II-3 and EV-011 within current filters."* | Suggests enabling **`Non-genomic`** edges or widening radius to `3`. |
| **Error (RFC 9457)** | `E_SCOPE` / `E_POLICY` / `E_TIMEOUT` card with `X-Request-ID`, never showing partial graph pretending to be complete. | **`Retry`** + **`Reset center to proband`** |
| **Offline** | Last fetched cards & subgraph cached with `Offline · Stale risk` pill; `Explain Connection` disabled unless path cached. | Re-validates on reconnect. |
| **Reduced Motion** | Graph force layout settles instantly (no bounce/spring ticks); drawer swaps immediately; path highlight applies solid stroke with no animated dash marching. | Respects OS `prefers-reduced-motion`. |

---

## 8. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `V` | Cycle view (`Detector Cards` → `Property Graph` → `Split`) | Outside inputs |
| `S` | Toggle **`Stale only`** filter | Outside inputs |
| `I` | Toggle **`Hide insufficient_data`** | Outside inputs |
| `1` / `2` / `3` | Set Graph radius to `1`, `2`, or `3` | Graph view |
| `Tab` / `Shift+Tab` | Step through accessible graph nodes in topological order | Graph view |
| `Space` | Select node for `Explain Connection` (`1st = src`, `2nd = dst`) | Graph node focused |
| `Enter` | Re-center graph on focused node (or open drawer for card) | Focused |
| `+` / `-` / `0` | Zoom in / out / Fit subgraph to viewport | Graph view |
| `Escape` | Clear Explain Connection highlight → close drawer | Page global |
| `Ctrl+/` | Expand Case Copilot dock with focused insight or path chips | App global |

---

## 9. WCAG 2.2 AA Accessibility Rules

1. **Accessible Graph Alternative:** Every SVG/Canvas Property Graph ships with a **`Data Table Toggle`** (`ChartFrame` pattern) exposing every node and edge in semantic HTML tables (`aria-label="Property graph connections table"`), plus a live-generated plain-text summary (*"Bounded graph centered on III-1 showing 28 nodes and 34 edges; 4 verified carriers"*).
2. **Focus Order & Visibility:** Graph nodes are reachable via keyboard (`role="button"`, `tabindex="0"`) with high-visibility `2px` `#2F7BEA` halo ring (`outline-offset: 3px`).
3. **Color-Blind Safe Edges & Nodes:** Node types differ by *silhouette* (circle / diamond / hexagon / rectangle / capsule), edges differ by *dash pattern + stroke weight*, and `STRICT_UNKNOWN` circles render diagonal SVG `<pattern>` hatch.
4. **Contrast:** Detector code `#1252B8` on `#EBF3FF` (`5.9:1`); stale badge `#92400E` on `#FEF6E7` (`6.7:1`); secondary caveats `#4A5A70` on `#FFFFFF` (`6.8:1`).
5. **Motion Comfort:** Zero continuous floating/jiggling force-simulation loops — simulation runs deterministic capped ticks and freezes immediately upon stabilization.

---

## 10. Backend API & Function Registry Mapping

| Feature | Endpoint / Function | Contract Detail |
| :--- | :--- | :--- |
| Fetch P01–P16 Insights | `GET /v1/families/{family_id}/insights?type=&status=` | Restricted from `PATIENT_MEDIATED` and raw `RESEARCHER` views |
| Bounded Subgraph | `GET /v1/families/{family_id}/graph?center=&radius=2` | Server enforces `MAX_SUBGRAPH_NODES` & `MAX_SUBGRAPH_EDGES` |
| Shortest Provenance Path | `GET /v1/families/{family_id}/graph/explain?src=&dst=` | Returns ordered nodes/edges + plain explanation |
| Relationship Path Calc | `F029` `relationship_path_finder` | Deterministic pedigree path helper |
| Provenance Chain Lookup | `F017` `get_provenance_chain` | Supplies `EvidenceChip` drawer details |
| Co-segregation / LOD | `F044` `segregation_evidence` | Powers `P09` detail readout |
| Anticipation Metric | `F073` `anticipation_detector` | Powers `P07` detail readout |
| Family Search Filter | `F076` `family_search` | Supports searching entities across detector cards |
| Background Recompute | Job `insight_recompute` (`GET /v1/admin/jobs`) | Triggered automatically on ingestion commit (`v+1`) |

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **NEVER render an unbounded full-family graph dump.** Always honor `?center=` and `?radius=` with explicit truncation notice when limits are hit.
2. **NEVER hide `insufficient_data` detectors with no indicator.** Clinicians need to see that `P03` male-to-male or `P07` anticipation were evaluated and lacked data — silence looks like absence of signal.
3. **NEVER draw `GESTATIONAL_CARRIER` or `SOCIAL_PARENT` edges with the same solid line as biological `PARENT_OF` edges.**
4. **NEVER present `P16` Mendelian inconsistency as a definitive claim of non-paternity.** Always list benign biological and lab explanations (de novo, sample swap, dropout, UPD).
5. **NEVER show stale v6 insights without a visible amber `Stale` marker when the ledger is at v7.**
6. **NEVER mix `RESEARCHER` cohort-only `P15` aggregate stats with identifiable family labels in exported reports.**
7. **NEVER ship a graph view without a keyboard-navigable Data Table toggle** for screen-reader and clinical-print workflows.
8. **NEVER animate endless bouncing physics** on the property graph — clinical tools require spatial stability so clinicians memorize node positions.
9. **NEVER let an LLM invent a detector card or alter a detector's deterministic strength score.**
10. **NEVER expose internal raw graph exceptions** — render clean RFC 9457 error cards with `X-Request-ID`.

---

## 12. Deterministic Graph Layout, SVG `<defs>` Hatch & Node Interaction Spec

To guarantee spatial stability across repeated visits (clinicians memorize relative positions inside a family pedigree/graph), the bounded Property Graph uses a **deterministic layered radial layout** seeded strictly from `center` node ID and topological edge sort — **never** random initialization.

```text
+------------------------------------------------------------------------------------------------------------+
| LAYOUT & STABILIZATION PIPELINE                                                                            |
|                                                                                                            |
|  1. Input Subgraph (<=60 nodes, <=120 edges)                                                               |
|     └── Sort nodes lexicographically by (node_type, node_id) -> zero flicker on reload                     |
|                                                                                                            |
|  2. Concentric Ring Seeding                                                                                |
|     ├── Ring 0 (r=0px)   : Center anchor node (double-clicked / proband default)                           |
|     ├── Ring 1 (r=135px) : Direct biological parents/children + carried variants                           |
|     └── Ring 2 (r=260px) : Grandparents, phenotypes (HPO), evidence records (T1/T2/T3)                     |
|                                                                                                            |
|  3. Deterministic Force Refinement                                                                         |
|     └── Fixed 60 ticks, charge=-320, linkDist=120, collisionPadding=28px -> FREEZE immediately             |
+------------------------------------------------------------------------------------------------------------+
```

### 12.1 SVG `<defs>` Pattern for `STRICT_UNKNOWN` Nodes (Non-Color Accessibility)

```xml
<svg width="0" height="0" aria-hidden="true" style="position:absolute">
  <defs>
    <!-- Mandatory diagonal hatch for STRICT_UNKNOWN (never solid white like Verified Absent!) -->
    <pattern id="epistemic-unknown-hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
      <rect width="6" height="6" fill="#EEF3F9" />
      <line x1="0" y1="0" x2="0" y2="6" stroke="#7A8798" stroke-width="1.5" stroke-opacity="0.65" />
    </pattern>

    <!-- Arrowhead marker for directed PARENT_OF and SUPPORTED_BY edges -->
    <marker id="edge-arrow-verified" viewBox="0 0 10 10" refX="26" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#1252B8" />
    </marker>

    <marker id="edge-arrow-path" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#0D9488" />
    </marker>
  </defs>
</svg>
```

### 12.2 Component State Machine (Insights & Graph Sub-Views)

```text
  [IDLE_LOADING] --(200 insights)--> [READY_CARDS] --(toggle graph)--> [GRAPH_LOADING]
        |                                  |                                  |
  (4xx/5xx RFC9457)                 (click card)                        (200 subgraph)
        v                                  v                                  v
  [ERROR_PANEL]                     [DRAWER_OPEN]                      [GRAPH_READY]
   (X-Request-ID)                    (non-modal rail)                  |    |    \
                                                                (select 2) (dbl-clk) (table btn)
                                                                    v        v         v
                                                             [PATH_ACTIVE] [RECENTER] [DATA_TABLE]
```

### 12.3 Sample API Payload (`GET /v1/families/FAM-042/insights`)

```json
{
  "family_id": "FAM-042",
  "version": 7,
  "items": [
    {
      "type": "P02",
      "title": "Skipped generation candidate(s): II-2",
      "strength": 1.0,
      "status": "active",
      "entities": ["II-2"],
      "evidence_ids": ["I-1", "II-2", "III-1"],
      "caveats": ["Incomplete penetrance or unverified testing status can mimic a skipped generation."],
      "details": { "bridge_count": 1 },
      "detector_version": "1.0"
    },
    {
      "type": "P03",
      "title": "Male-to-male transmission",
      "strength": 0.0,
      "status": "insufficient_data",
      "entities": [],
      "evidence_ids": [],
      "caveats": ["Zero informative father-to-son affected pairs in current ledger."],
      "details": { "informative_pairs": 0 },
      "detector_version": "1.0"
    }
  ]
}
```

### 12.4 Mobile / Tablet Reflow Rules (`<1024px`)
- Bento detector grid shifts cleanly: `3 cols (≥1440px)` → `2 cols (768–1439px)` → `1 col (<768px)`.
- **`Split View`** automatically disables below `1280px` and falls back cleanly to segmented **`Cards | Graph`** toggle.
- On `<768px`, Property Graph defaults to **simplified Data Table first** with a **`Visual Graph (pan/zoom)`** pill to prevent cramped touch exploration.

### 12.5 QA & Design Acceptance Checklist
- [ ] All 16 detector codes (`P01`–`P16`) render gracefully in `active`, `insufficient_data`, and `stale` states.
- [ ] Truncation badge appears whenever subgraph exceeds `MAX_SUBGRAPH_NODES` or `MAX_SUBGRAPH_EDGES`.
- [ ] `Explain Connection` dims non-path nodes cleanly to `30%` opacity and preserves full keyboard contrast on path edges.
- [ ] Non-genomic edges remain unchecked by default and visually dashed `#94A3B8` when enabled.
- [ ] `P16` wording uses strictly neutral clinical phrasing with zero accusatory parentage claims.
- [ ] Data Table toggle mirrors exact node count, edge count, and epistemic states shown in SVG.

---

*Next specification: [13_risk_predictions_hypothesis_board_and_tests.md](./13_risk_predictions_hypothesis_board_and_tests.md)*
