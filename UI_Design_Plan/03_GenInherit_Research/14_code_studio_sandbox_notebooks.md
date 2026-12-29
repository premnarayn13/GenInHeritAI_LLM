# 14 — Code Studio & Sandboxed Notebooks

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** `/research/code` · `/research/code/:notebookId`  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` UI / `13px` editor (`JetBrains Mono`, ligatures off for scientific precision)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Privacy-by-Construction Sandbox

**Code Studio** gives biostatisticians and computational geneticists an interactive Python / SQL / R-read-only notebook workspace directly inside GenInherit Research — **without ever mounting raw patient rows or individual pedigree records**.

Architectural invariants enforced at runtime (not merely UI warnings):
1. **Aggregate-Only Views:** The sandbox kernel queries only k-anonymized SQL views (`coh_agg_*`), precomputed cohort matrices, and sealed Pattern Observatory outputs. Queries attempting row-level joins (`individual_id`, `family_id`, `LIMIT 1` probing) fail at the Postgres/DuckDB policy layer with `PRIVACY_ROW_ACCESS_DENIED`.
2. **Egress Lockdown:** No outbound internet (`network=none`), no raw CSV download of intermediate row tensors, stdout/HTML cell outputs run through a **post-execution k-anonymity sanitizer** before rendering in the browser.
3. **Deterministic Reproducibility:** Every notebook pins a container digest, package lockfile, RNG seed, and snapshot ID. One click promotes a clean notebook to an executable **Recipe** inside Analyses (File 12) or pins a vector figure into Reports (File 17).
4. **First-Class Epistemic API:** Built-in `geninherit_research` SDK exposes `cohort.contingency()`, `cohort.epistemic_share()`, `fdr.adjust()`, and `model.eval_slice()` — preserving `●`, `○`, `◌`, `◐` distinctions in DataFrames and plots.

---

## 2. Desktop Wireframe (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Code Studio  /  pkd1_penetrance_check.gynb     [● Sandbox: Python 3.11]|
| Snapshot: gih-coh-2026.12  |  k>=5 LOCK  |  Net: OFF  |  Seed: 42  |  [Run All] [Restart] [Promote]|
+----------------------+---------------------------------------------------+-------------------------+
| FILES & DATA CATALOG |  [+ Code] [+ SQL] [+ Markdown]   [Clear] [Format] | ENV & PRIVACY GUARD     |
|                      |  -----------------------------------------------  | ----------------------- |
| Notebooks            |  In [1]  python                      0.14s   ● ok | Kernel Status           |
|  > pkd1_penetrance*  |  +---------------------------------------------+  | ● Idle · 184 MB / 2 GB  |
|    xlr_power_sim     |  | import geninherit_research as gr            |  | Image: gih-py:2026.12   |
|    fdr_sensitivity   |  | df = gr.cohort("gih-coh-2026.12").summary(  |  | Digest: 41f0..8e21      |
|                      |  |     group_by=["gene", "moi"], min_k=5       |  | Network: BLOCKED (none) |
| Safe Aggregate Views |  | )                                           |  | ----------------------- |
|  # coh_agg_gene_hpo  |  | df.head(5)                                  |  | Output Sanitizer        |
|  # coh_agg_moi_dist  |  +---------------------------------------------+  | ● 0 raw IDs detected    |
|  # coh_epistemic_pct |  Out [1]  (k>=5 enforced · 2 cells masked)        | ● 2 cells k-masked      |
|  # model_eval_r04    |  +---------------------------------------------+  | ● 0 row-export attempts |
|  (raw tables hidden) |  | gene  moi  n_fam  pct_●  pct_○  pct_◌  OR   |  | ----------------------- |
|                      |  | PKD1  AD   244    0.61   0.26   0.13  6.42  |  | Installed (Locked)      |
| Sealed Recipes       |  | HTT   AD   189    0.58   0.29   0.13  8.69  |  | numpy      2.1.3        |
|  * SWP-884 (BH)      |  | HFE   AR    [//]  [//]   [//]   [//]  [//]  |  | scipy      1.14.1       |
|  * ANL-0102 (locked) |  +---------------------------------------------+  | statsmodels 0.14.4      |
|                      |                                                   | geninherit-sdk 1.8.0    |
| Snippets             |  In [2]  sql (read-only agg)         0.08s   ● ok | ----------------------- |
|  + Bootstrap OR CI   |  +---------------------------------------------+  | Output Actions          |
|  + Unknown ◌ Sens.   |  | SELECT moi, COUNT(*) AS n_groups            |  | [Pin Out[1] to Report]  |
|  + Q-Q Diagnostic    |  | FROM coh_agg_gene_hpo WHERE k_ok = TRUE     |  | [Convert to Recipe]     |
|                      |  | GROUP BY moi;                               |  | [View Suppression Log]  |
|                      |  +---------------------------------------------+  |                         |
+----------------------+---------------------------------------------------+-------------------------+
| Cell 1/4 executed | Execution Order: Linear ● (clean) | Last autosave: 12:08:44Z | [?] Shortcuts   |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Non-Linear Execution Warning & Linearization

Classic notebooks hide stale state bugs when Cell 4 runs before Cell 2. Code Studio enforces **DAG Execution Awareness**:
- Footer shows `Execution Order: Linear ● (clean)` when top-to-bottom matches run counters.
- Out-of-order execution flips badge to **amber `◐ Out-of-order (stale cells: 2, 3)`** and highlights dependent cell borders dashed `#D97706`.
- Promoting a notebook to an Analysis Recipe (`[Promote]`) requires **Clean Linear Re-Run Pass** (`Restart & Run All` verified).

---

## 4. CSS & Tailwind v4 Specs

```css
.code-cell-card {
  border: 1px solid var(--line);
  border-radius: 6px;
  background: var(--surface);
  transition: border-color 120ms ease;
}
.code-cell-card[data-active="true"] {
  border-color: var(--portal-accent-bright);
  box-shadow: 0 0 0 1px var(--portal-accent-bright);
}
.code-cell-card[data-stale="true"] {
  border-left: 3px solid #D97706;
  border-style: dashed solid solid solid;
}
.code-cell-card[data-privacy-blocked="true"] {
  border-left: 3px solid #DC2626;
  background: #FEF2F2;
}

.code-editor-surface {
  font-family: "JetBrains Mono", ui-monospace, monospace;
  font-size: 13px;
  line-height: 1.55;
  font-variant-ligatures: none;
  font-variant-numeric: tabular-nums;
}

.cell-gutter-count {
  width: 56px;
  font-family: "JetBrains Mono", monospace;
  font-size: 11px;
  color: var(--ink-400);
  text-align: right;
  user-select: none;
}

.sanitized-output-table th {
  background: var(--brand-50);
  color: var(--brand-900);
  font-weight: 600;
  border-bottom: 1px solid var(--line);
}
```

### Syntax Highlighting Palette (WCAG AA on `#FFFFFF`)
- Keywords (`import`, `SELECT`, `WHERE`): `#2D3A8C` (bold)
- Strings: `#0F766E` (`status-ok` darker ink)
- Numbers / constants: `#1252B8`
- Comments: `#64748B` (italic)
- Functions / SDK symbols: `#4F46E5`
- Privacy-flagged tokens (inline lint warning): wavy `#DC2626` underline

---

## 5. Component Hierarchy & TypeScript Contracts

```ts
export type CellLanguage = 'python' | 'sql' | 'markdown';

export type CellExecutionStatus =
  | 'idle'
  | 'queued'
  | 'running'
  | 'ok'
  | 'error'
  | 'privacy_blocked'
  | 'stale';

export interface SanitizerReport {
  raw_ids_redacted: number;
  cells_k_masked: number;
  row_export_blocked: boolean;
  warnings: string[];
}

export interface NotebookOutput {
  output_id: string;
  mime_type:
    | 'application/json+table'
    | 'image/svg+xml'
    | 'text/plain'
    | 'application/vnd.geninherit.figure+json';
  content_hash: string;
  payload: unknown; // already sanitized server-side
  sanitizer: SanitizerReport;
  truncated_rows: number;
}

export interface NotebookCell {
  cell_id: string;
  order_index: number;
  language: CellLanguage;
  source: string;
  execution_count: number | null;
  duration_ms: number | null;
  status: CellExecutionStatus;
  stale_reason: string | null;
  outputs: NotebookOutput[];
  pinned_to_report_id: string | null;
}

export interface SandboxSession {
  session_id: string;
  notebook_id: string;
  cohort_snapshot_id: string;
  k_threshold: number;
  kernel_state: 'starting' | 'idle' | 'busy' | 'restarting' | 'disconnected' | 'oom_killed';
  memory_used_mb: number;
  memory_limit_mb: number;
  cpu_seconds_used: number;
  image_tag: string;
  image_digest: string;
  network_isolated: true; // literal invariant
  random_seed: number;
  linear_execution_verified: boolean;
}
```

---

## 6. Privacy Block & SQL Guardrail Feedback

When a user runs a blocked query (e.g., `SELECT * FROM raw_families` or trying `HAVING COUNT(*) = 1` isolation probing):

```text
+----------------------------------------------------------------------+
|  [×] PRIVACY GUARDRAIL BLOCKED · Out [3]                             |
|  Code: SANDBOX_ROW_ACCESS_DENIED                                     |
|  Query referenced disallowed object or attempted small-cell filter   |
|  (COUNT < 5). No data was returned.                                  |
|                                                                      |
|  Allowed alternative:                                                |
|    Use `coh_agg_gene_hpo` with `k_ok = TRUE` or `gr.cohort().summary`|
|                                                                      |
|  [Insert Safe Template]     [Learn Why (k-Anonymity Policy)]         |
+----------------------------------------------------------------------+
```

Notice: tone is **educational and precise**, never accusatory, and records a metadata-only event in File 19 (`Suppression Log`).

---

## 7. Core User Interaction Flows

### Flow A — Writing & Running a Python/SQL Cell
1. User clicks `+ SQL` or presses `b` below active cell.
2. Monaco/CodeMirror 6 editor provides autocomplete for `coh_agg_*` views and `geninherit_research` SDK methods.
3. `Shift + Enter` submits cell to isolated sandbox worker (`POST /v1/research/code/sessions/{id}/execute`).
4. While executing, thinking chip reads: `Scoping cohort` → `Checking k-anonymity` → `Composing methods`.
5. Output streams sanitized JSON table / SVG figure / plain text; `k-masked` cells render hatch automatically in table renderer.

### Flow B — Promoting Clean Notebook to Reproducible Recipe
1. User clicks **[Promote]**.
2. Pre-check verifies: (a) Linear top-to-bottom run passed, (b) Zero `privacy_blocked` cells in notebook, (c) Cohort snapshot pinned, (d) Random seed explicitly set.
3. Exports immutable `.gynb` + lockfile + parameter schema into **New Analysis Draft** (File 12).

### Flow C — Pinning a Custom Plot Directly to Reports
1. Below any SVG / Vega-Lite cell output, user clicks **[Pin Out[2] to Report]**.
2. Modal prompts Figure Caption, Target Report (File 17), and confirms automatic provenance footer (`"Generated by notebook pkd1_penetrance_check · sha256:41f0.. · k>=5"`).

### Flow D — Kernel Recovery After Timeout / OOM
1. Runaway bootstrap exceeding 2 GB RAM triggers clean `oom_killed` status inside Env panel without losing notebook source code.
2. CTA `[Restart Kernel with Same Seed]` boots a fresh container in ~2.4s and marks prior cells `stale`.

---

## 8. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty (no notebooks)** | Starter gallery: `MOI Stratified Summary`, `Unknown (◌) Sensitivity Matrix`, `152M Model Slice Calibration`, `Blank Notebook`. |
| **Kernel Booting** | Amber/indigo progress bar inside top badge (`Starting isolated sandbox · mounting read-only agg views…`); editing enabled, execution queued. |
| **Cell Running** | Left gutter swaps `[ ]` → `[*]` with indigo rail indicator + elapsed timer (`1.42s`) + `[Interrupt]` button (`i, i`). |
| **Output Truncated** | Shows first 200 sanitized rows with `"200 of 1,248 rows shown · filter server-side (raw bulk export disabled)"`. |
| **Privacy Blocked** | Red-tinted error box with exact reason code + 1-click safe template snippet. |
| **Error / Traceback** | Collapsible clean traceback (local sandbox paths only; never leaks host paths or secrets). |
| **Offline Mode** | Editor remains fully usable for reading & drafting; autosaves to IndexedDB; Run buttons show `"Sandbox offline"`. |
| **Reduced Motion** | Replaces active-cell pulse/spinner with solid indigo dot + `"Running (1.4s)"` text. |

---

## 9. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `Shift + Enter` | Execute active cell & focus next |
| `Ctrl/Cmd + Enter` | Execute active cell in place |
| `a` / `b` (command mode) | Insert cell above / below |
| `m` / `y` (command mode) | Convert cell to Markdown / Python |
| `i, i` | Interrupt running kernel cell |
| `0, 0` | Restart sandbox kernel dialog |
| `Alt + ↑ / ↓` | Move cell up / down |
| `Ctrl/Cmd + S` | Save notebook snapshot |
| `Esc` | Exit editor focus -> Command Mode |

### Accessibility Details
- Screen-reader escape hatch: `Ctrl + M` (or visible button `[Toggle Tab Moves Focus]`) switches `Tab` from indenting code to navigating UI controls (critical WCAG 2.1.2 No Keyboard Trap compliance).
- Data tables inside `Out[n]` render semantic `<table>`, `<thead>`, `<th scope="col">`, and aria-label `"Masked below k equals 5"` on hatched cells.
- Syntax colors all meet ≥ 4.5:1 contrast on `#FFFFFF`.

---

## 10. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Read-only deterministic fns | `GET /v1/registry` | Existing (Phase-3) | Backs autocomplete docs for 105 BIE functions |
| List / CRUD notebooks | `GET/POST /v1/research/code/notebooks` | Proposed | Stores `.gynb` JSON, versioned revisions |
| Provision sandbox | `POST /v1/research/code/sessions` | Proposed | Ephemeral rootless container, `network=none`, k-views only |
| Execute cell | `POST /v1/research/code/sessions/{id}/execute` | Proposed | SSE stream: `stdout`, `stderr`, `output.sanitized`, `privacy.block` |
| Interrupt / restart | `POST /v1/research/code/sessions/{id}/{interrupt|restart}` | Proposed | Safe SIGINT / clean reboot |
| Promote to analysis | `POST /v1/research/code/notebooks/{id}/promote` | Proposed | Requires `linear_execution_verified === true` |

---

## 11. Anti-Patterns & Guardrails

1. **NEVER** provide a shell terminal (`bash`/`ssh`) tab inside the Research portal; keep execution strictly inside cell-scoped Python/SQL with post-execution sanitization.
2. **NEVER** allow exporting arbitrary pandas DataFrames as raw CSV/Parquet bypassing the `k`-anonymity sanitizer.
3. **NEVER** permit `network=bridge` or `pip install` from PyPI at runtime (breaks reproducibility & creates exfiltration risk).
4. **NEVER** allow promoting an out-of-order notebook directly to a sealed Prereg Analysis without clean linear re-run.
5. **NEVER** trap keyboard `Tab` focus permanently inside the code editor.

---

## 12. QA Acceptance Checklist

- [ ] Attempting `SELECT individual_id ...` or `HAVING COUNT(*) < 5` triggers `SANDBOX_ROW_ACCESS_DENIED` with zero row leakage.
- [ ] `df.to_csv()` inside Python cell is intercepted or restricted to approved aggregate output only.
- [ ] Out-of-order execution flags dependent cells amber and disables `[Promote]` until clean linear run completes.
- [ ] `Toggle Tab Moves Focus` prevents keyboard trap across all cells.
- [ ] Notebook source survives simulated kernel OOM kill and recovers cleanly with identical seed.

---

## 13. Built-In `geninherit_research` Python SDK Contract (Autocomplete Reference)

Exposed inside every Code Studio kernel with strict aggregate-only enforcement and epistemic preservation:

```python
import geninherit_research as gr

# 1. Load immutable k-anonymized cohort snapshot (never mounts raw rows)
coh = gr.cohort("gih-coh-2026.12", min_k=5)

# 2. Aggregate summary preserving ● / ○ / ◌ / ◐ shares
df = coh.summary(group_by=["gene", "moi"], include_epistemic=True)

# 3. Contingency table (2x2 + unknown ◌ + conflict ◐ rows, secondary masked)
tbl = coh.contingency(gene="PKD1", hpo="HP:0000107", unknown_policy="exclude")

# 4. Multiple-testing correction across explicit test denominator m
res = gr.fdr.adjust(p_values, method="bh", alpha=0.05, total_m=1248)

# 5. Model Lab read-only evaluation slices (grounded in r04_150m)
slices = gr.model("r04_150m").eval_slices(split="val_iid_full_fp32", min_k=5)

# 6. Export sanitized figure to Reports (File 17)
gr.reports.pin_figure(fig, label="Fig S2", caption="PKD1 sensitivity check", k_masked=True)
```

### Disallowed SDK / SQL Patterns (Blocked Pre-Execution or at Policy Layer)

| Disallowed Pattern | Error Code | Safe Replacement |
| :--- | :--- | :--- |
| `SELECT * FROM raw_families` / `individuals` | `SANDBOX_ROW_ACCESS_DENIED` | Query `coh_agg_gene_hpo`, `coh_agg_moi_dist`, `coh_epistemic_pct` |
| `HAVING COUNT(*) < 5` / `= 1` probing | `SANDBOX_SMALL_CELL_PROBE` | Filter `WHERE k_ok = TRUE` |
| `df.to_csv("/tmp/raw.csv")` / HTTP egress | `SANDBOX_EGRESS_DISABLED` | Use `gr.reports.pin_table(df)` (runs k-sanitizer) |
| `import urllib, requests; requests.get(...)` | `SANDBOX_NETWORK_NONE` | All external packages pre-baked in locked image `gih-py:2026.12` |
| `pip install ...` at runtime | `SANDBOX_IMMUTABLE_ENV` | Request package via workspace image RFC |

---

## 14. Sandbox Security Architecture & Container Envelope

```text
+----------------------------------------------------------------------+
| BROWSER (Research Portal UI)                                         |
|  - CodeMirror 6 / Monaco editor (Tab escape toggle Ctrl+M)           |
|  - Renders sanitized HTML/SVG via DOMPurify strict allowlist         |
+----------------------------------+-----------------------------------+
                                   | HTTPS + Bearer JWT (code:sandbox)
                                   v
+----------------------------------------------------------------------+
| RESEARCH BFF + OUTPUT SANITIZER (FastAPI)                            |
|  - AST static lint (catches banned imports / SQL probing early)      |
|  - Post-exec regex/NER scrubber (zero [IND:*], family IDs, emails)   |
|  - k-anonymity table validator (strips any numeric cell < k)         |
|  - Logs blocked probes to Suppression Log (File 19, metadata only)   |
+----------------------------------+-----------------------------------+
                                   | Unix socket / mTLS (no ingress internet)
                                   v
+----------------------------------------------------------------------+
| EPHEMERAL ROOTLESS SANDBOX WORKER (per user session)                 |
|  - Image: gih-py:2026.12 (digest sha256:41f0...8e21, read-only root) |
|  - Network: --network=none                                           |
|  - Limits: 2 GB RAM, 2 vCPU, 120s cell timeout, 256 PIDs             |
|  - Data mount: Read-only Arrow/DuckDB aggregate views ONLY           |
+----------------------------------------------------------------------+
```

---

## 15. Cell Output Sanitizer Metadata & XSS Protection

- All rendered SVGs inside `Out[n]` run through **strict DOMPurify SVG profile** stripping `<script>`, `<foreignObject>`, inline `on*` handlers, and external `<image href="http...">`.
- Every DataFrame table footer displays an auditable pill: `Sanitized: 0 raw IDs · 2 cells k-masked · sha256:c9a1..77e2`.
- Clicking the pill opens a compact popover showing `SanitizerReport` warnings without revealing any redacted literal values.

---

## 16. `.gynb` Notebook Format Schema (Version-Controlled JSON)

```json
{
  "format": "geninherit-notebook",
  "schema_version": "1.0.0",
  "notebook_id": "nb_pkd1_penetrance",
  "title": "PKD1 Penetrance & Unknown Policy Check",
  "cohort_snapshot_id": "gih-coh-2026.12",
  "k_threshold": 5,
  "random_seed": 42,
  "image_digest": "sha256:41f0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e88e21",
  "linear_execution_verified": true,
  "cells": [
    {
      "cell_id": "c_01",
      "language": "python",
      "execution_count": 1,
      "source_sha256": "11ab22cd33ef4400...",
      "outputs_sha256": ["c9a1f004d2b8..."]
    }
  ]
}
```

---

## 17. Mobile & Tablet Read-Only Fallback (`< 1024px`)

- On `< 1024px`, Code Studio automatically enters **`READ & INSPECT MODE`**:
  - Full syntax-highlighted code, sanitized tables, SVG plots, and provenance badges remain crisply scrollable.
  - Cell execution and promotion buttons display subtle lock note: `"Interactive notebook editing requires desktop (>= 1024px)."`
  - Users can still **Approve** a colleague's promoted recipe or **Review** a flagged suppression event cleanly from tablet/phone.

---

## 18. Microcopy Deck & Sandbox Guidance

| Event | Message |
| :--- | :--- |
| Kernel idle timeout (30m) | `"Sandbox paused after 30 minutes idle to free compute. Your code and outputs are saved — click Resume to restore."` |
| Out-of-order warning | `"Cells ran out of order (In[4] precedes In[2]). Run Restart & Run All before promoting to an Analysis Recipe."` |
| Package unavailable | `"Package not present in locked image gih-py:2026.12. Runtime downloads are disabled to guarantee reproducibility."` |
| Linear pass verified | `"● Clean linear execution verified (4/4 cells in order, 0 blocked probes). Eligible to promote."` |

---

## 19. E2E Security & Usability Test Specs

1. **Network Egress Block Test:** Execute socket/HTTP call inside sandbox cell; assert immediate failure and zero packets leaving container.
2. **SVG XSS Test:** Emit malicious `<svg><script>alert(1)</script></svg>` from Python cell; assert script stripped by DOMPurify prior to mount.
3. **Probing Defense Test:** Run `SELECT gene FROM coh_agg_gene_hpo HAVING COUNT(*) = 1`; verify `SANDBOX_SMALL_CELL_PROBE` block + entry created in File 19 Suppression Log.
4. **Tab Trap Verification:** Keyboard-only test enters cell editor, presses `Ctrl+M`, confirms next `Tab` moves focus cleanly to the Run button.
5. **Promotion Gate Test:** Execute cell 3 before cell 1; confirm `[Promote]` is disabled until `Restart & Run All` passes linearly.

---

## 20. Detailed Code Studio Component Props & State Contract

```ts
export interface CellToolbarProps {
  cellId: string;
  language: CellLanguage;
  status: CellExecutionStatus;
  executionCount: number | null;
  durationMs: number | null;
  isFirst: boolean;
  isLast: boolean;
  onRun: () => void;
  onMove: (dir: 'up' | 'down') => void;
  onChangeLanguage: (lang: CellLanguage) => void;
  onDelete: () => void;
}

export interface SafeViewSchemaItem {
  view_name: string;
  description: string;
  min_k_guaranteed: number;
  columns: Array<{
    name: string;
    dtype: 'str' | 'int' | 'float' | 'bool' | 'epistemic_pct';
    masked_possible: boolean;
  }>;
}

export interface NotebookPromotionGate {
  linear_execution_ok: boolean;
  zero_privacy_blocks: boolean;
  snapshot_pinned: boolean;
  seed_explicit: boolean;
  eligible: boolean;
  blocking_reasons: string[];
}
```

### Safe Aggregate SQL Catalog (`coh_agg_*` Views)
| View Name | Granularity | Epistemic Columns | Raw IDs? |
| :--- | :--- | :--- | :-: |
| `coh_agg_gene_hpo` | `(gene, hpo, moi)` | `pct_present`, `pct_absent`, `pct_unknown`, `pct_conflict` | **None** |
| `coh_agg_moi_dist` | `(moi, depth_bucket)` | `share_pct`, `k_ok` | **None** |
| `coh_epistemic_pct` | `(cohort_id, field_name)` | `● / ○ / ◌ / ◐` shares | **None** |
| `model_eval_r04_slices` | `(rung_id, split, slice)` | `ece`, `brier`, `exact_acc`, `k_ok` | **None** |

### Autosave & Revision History Rules
- Every `Ctrl/Cmd + S` (and `15s` idle debounce) stores an immutable revision hash in notebook history (`Rev #14 · 12:08Z · 4 cells`).
- Users can diff any two `.gynb` revisions inline (code-only, stripped outputs) and restore safely without overwriting latest draft.
- Outputs exceeding `2 MB` SVG or `200` preview rows auto-truncate with explicit banner; no unbounded DOM bloat inside browser tab.
- Keyboard users can jump straight from the Files catalog (`Alt + F`) to active cell (`Alt + E`) and Env panel (`Alt + V`).
