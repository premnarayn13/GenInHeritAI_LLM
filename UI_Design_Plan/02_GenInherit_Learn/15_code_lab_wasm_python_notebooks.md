# 15 — Code Lab: WebAssembly Python Notebooks (`/learn/code`)

```text
====================================================================================================
 DOCUMENT  : 15_code_lab_wasm_python_notebooks.md
 PORTAL    : GenInherit Learn ("The Pedigree Dojo")
 ROUTE     : /learn/code  |  /learn/code/:notebookId
 RUNTIME   : In-browser WebAssembly Python (Pyodide inside dedicated Web Worker) — ZERO server exec
 DATA MODE : SYNTHETIC DATA ONLY — no network, no host files, strict memory/CPU/wall-time caps
 DENSITY   : Comfortable (16px prose, 14px JetBrains Mono code editor, tabular-nums outputs)
 IDEOLOGY  : "You reason first; the engine checks you; the AI coaches, it does not hand over answers."
====================================================================================================
```

## 1. Purpose, Security Architecture & Sandbox Model

The **Code Lab** (`/learn/code`) gives learners a zero-install, browser-native **WebAssembly Python notebook** (`Pyodide` running inside an isolated **Web Worker**) where they compute real genetics mathematics — kinship matrices, Hardy-Weinberg carrier frequencies, Bayesian age-adjusted posteriors, Mendelian Monte Carlo crosses, and penetrance curves — on **synthetic datasets only**.

### 1.1 Strict Sandbox & Resource Caps (Visible in UI!)

| Guardrail | Hard Limit | Enforcement Layer | What the Learner Sees |
| :--- | :---: | :--- | :--- |
| **Execution engine** | WebAssembly (`Pyodide`) in dedicated Worker | Browser Worker + strict CSP (`connect-src 'none'` inside worker) | Shield badge: `WASM Local Sandbox` |
| **Network access** | **Blocked** (`fetch`/`XMLHttpRequest`/sockets disabled) | Stripped globals + CSP header | Lock pill: `No Network` |
| **Host filesystem** | **Blocked** (in-memory MEMFS only, wiped on reset) | Virtual FS scoped to `/synthetic` | Pill: `Synthetic Only` |
| **Wall-time cap** | **10.0 s** per cell (soft warn at 7.0 s) | Main thread watchdog terminates & respawns Worker on timeout | Live bar `2.4 s / 10.0 s` |
| **Memory cap** | **256 MB** heap budget (soft warn at 200 MB) | Worker heap telemetry (`performance.memory` / WASM linear mem) | Pill `84 MB / 256 MB` |
| **Allow-listed packages** | `numpy`, `scipy` (stats subset), `matplotlib`, `geninherit_edu` (pure-Python synthetic helpers) | Pre-verified wheel manifest; `micropip.install` disabled | Package chip list in toolbar |
| **Output cap** | 200 lines / 64 KB stdout + max 3 figures/cell | Stream truncator | Clear badge `Output truncated at 200 lines` |

### 1.2 Starter Templates Gallery

| Template ID | Title | Core Skill | Engine Parity Check |
| :--- | :--- | :--- | :--- |
| `tpl-kinship` | **Kinship & Inbreeding Matrix** | Recursive path-counting for $\phi_{ij}$ and $F_i$ | Checks against `F053` |
| `tpl-hwe` | **Hardy-Weinberg Carrier Frequencies** | Solve $p^2 + 2pq + q^2 = 1$ with uncertainty bounds | Checks against `F060` |
| `tpl-bayes-age` | **Bayesian Carrier Posterior w/ Age** | Prior × likelihood given unaffected age & penetrance | Checks against `F051` + `F060` |
| `tpl-mendel-sim` | **Simulate 10,000 Mendelian Crosses** | Monte Carlo segregation ratios & small-sample noise | Visual distribution plot |
| `tpl-penetrance` | **Plot Age-Dependent Penetrance Curves** | Logistic/Weibull survival curves with CI band | `ChartFrame` accessible render |

---

## 2. Locked Visual Design Tokens (Learn Sky-Cyan Accent Shift)

```css
/* Core Brand & Neutrals */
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

/* Semantic Status */
--status-ok:     #0D9488;
--status-warn:   #D97706;
--status-danger: #DC2626;

/* Learn Accent Shift */
--portal-accent:        #0B6B9E;
--portal-accent-bright: #0EA5E9;
--portal-soft:          #E8F6FD;

/* Code Lab Specific Surface Tokens */
--code-bg:          #F7FAFE;
--code-gutter-bg:   #EEF4FC;
--code-gutter-text: #64748B;
--code-active-ring: #0EA5E9;
--code-stdout-bg:   #FFFFFF;
--code-stderr-bg:   #FEF2F2;
--code-syntax-kw:   #1252B8;
--code-syntax-str:  #0D9488;
--code-syntax-num:  #0B6B9E;
--code-syntax-cmt:  #64748B;
--meter-track:      #E2E8F0;
```

### 2.1 Epistemic Parity Indicator (Student Output vs Engine)

| Comparison Result | Badge & Glyph | Meaning |
| :--- | :---: | :--- |
| Exact match (`|Δ| <= 1e-4`) | `● Verified match` (solid teal/blue) | Matches deterministic backend engine value |
| Close within tolerance | `◐ Rounding / assumption gap` (amber zigzag) | Within `0.02`; explains likely formula/rounding difference |
| Mismatch (`|Δ| > 0.02`) | `× Diverges from engine` (danger) | Prompts check of base rate, ploidy, or age conditioning |
| Not yet checked | `◌ Unverified` (dotted hatched ring) | Cell has not been compared against engine (`F051`/`F053`/`F060`) |

---

## 3. Page Architecture & ASCII Wireframes

### 3.1 Code Lab Notebook Workspace (`/learn/code/:notebookId`)

```text
+--------------------------------------------------------------------------------------------------+
| TOP BAR: [Learn] [Code Lab: "Bayesian Carrier Posterior" v] [Kernel: Ready ●] [SYNTHETIC DATA]   |
| SANDBOX BAR: [Shield: WASM Local] [No Network] [Mem: 84/256 MB ====------] [Cap: 10s/cell]       |
|              [Run All] [Stop] [Reset Kernel] [Templates] [Export .ipynb]   [Verify w/ Engine]    |
+-----------+------------------------------------------------------+-------------------------------+
| FILES &   |  CELL 1  [Markdown]                         [Edit]   | RIGHT DRAWER (collapsible)    |
| TEMPLATES |  ## Age-adjusted carrier posterior (SYN-FAM-104)     | [Tutor] [Engine Check] [Vars] |
|           |  Compute P(carrier | unaffected at age 45).          +-------------------------------+
| Starters  |                                                      | ENGINE PARITY CHECK           |
|  Kinship  |  CELL 2  [Python]  [▶ Run]  [0.4 s / 10 s]   [In 1]  | Target: II-2 carrier prob     |
|  HWE      |  +------------------------------------------------+  | Your result : 0.2857          |
| >BayesAge |  | 1 import numpy as np                           |  | Engine F051 : 0.2857 [0.24-33]|
|  Mendel   |  | 2 from geninherit_edu import load_synth_case   |  | Status      : ● Exact match!  |
|  Penetr.  |  | 3                                              |  |                               |
|           |  | 4 case = load_synth_case("SYN-FAM-104")        |  | [Try: What if penetrance=0.5] |
| Synthetic |  | 5 prior = 0.50          # obligate parent      |  +-------------------------------+
| Datasets  |  | 6 pen_45 = 0.60         # from age curve       |  | SANDBOX PACKAGES              |
|  fam104   |  | 7 lik_unaff = 1 - pen_45                       |  |  numpy 1.26   scipy 1.13      |
|  fam209   |  | 8 post = (prior * lik_unaff) / (               |  |  matplotlib   geninherit_edu  |
|  hwe_demo |  | 9          prior * lik_unaff + (1 - prior) * 1)|  |                               |
|           |  |10 print(f"Posterior: {post:.4f}")              |  | Pondering:                    |
| My Saved  |  +------------------------------------------------+  |  "Running cell... 0.4 s"      |
|  lab_01   |  STDOUT [Out 1]:                                     |                               |
|  scratch  |   Posterior: 0.2857                                  | Quick Tutor Prompts:          |
|           |   [Check vs Engine F051 -> Exact match!]             |  [Explain this error]         |
| [+ New]   |                                                      |  [Give starter cell]          |
|           |  CELL 3  [Python]  [▶ Run]  [ERROR]          [In 2]  |  [Compare with engine]        |
|           |  +------------------------------------------------+  |                               |
|           |  | 1 import requests                              |  |                               |
|           |  | 2 requests.get("https://example.com")          |  |                               |
|           |  +------------------------------------------------+  |                               |
|           |  [X] BLOCKED: ModuleNotFoundError / Network Denied   |                               |
|           |  Plain Explanation: The Code Lab runs offline in     |                               |
|           |  WebAssembly Python with NO network access. Use      |                               |
|           |  `load_synth_case(...)` instead. [Fix w/ Starter]    |                               |
+-----------+------------------------------------------------------+-------------------------------+
```

### 3.2 Memory / Time-Cap Alert & Timeout Recovery UI

```text
+----------------------------------------------------------------------+
| [!] CELL TIMED OUT (10.0 s / 10.0 s limit)                           |
| Execution halted to keep your browser responsive.                    |
| Likely cause: Infinite loop or oversized Monte Carlo sample count.   |
| Suggestions: Reduce `n_trials` from 10_000_000 to 50_000, or use     |
|              vectorized NumPy arrays instead of Python `for` loops.  |
|                                                                      |
| Worker status: Cleanly restarted (0 MB leaked). Variables cleared.   |
| [Edit Cell 4]             [Re-run Earlier Cells]   [Ask Tutor Help]  |
+----------------------------------------------------------------------+
```

### 3.3 Inline Matplotlib Figure inside Accessible `ChartFrame`

```text
+----------------------------------------------------------------------+
| ChartFrame: Age-Dependent Penetrance Curve (SYN-FAM-104)             |
| [Plot: PNG/SVG render]                                               |
| Caption: Auto-generated alt text summary for screen readers.         |
| [Data Table Toggle]  [Download PNG]  [Save Figure to Notebook]       |
+----------------------------------------------------------------------+
```

---

## 4. Exact CSS & Tailwind Specifications

```css
/* Top Resource Cap Telemetry Strip */
.codelab-sandbox-bar {
  @apply flex flex-wrap items-center gap-2.5 px-4 py-2
         bg-[var(--brand-50)] border-b border-[var(--line)]
         text-xs font-mono tabular-nums text-[var(--ink-600)];
}

.codelab-meter-pill {
  @apply inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full
         bg-white border border-[var(--line)] text-[var(--ink-900)];
}
.codelab-meter-pill[data-level="warn"]   { @apply border-[var(--status-warn)] bg-[#FFFBEB] text-[#78350F]; }
.codelab-meter-pill[data-level="danger"] { @apply border-[var(--status-danger)] bg-[#FEF2F2] text-[#7F1D1D]; }

/* Notebook Cell Wrapper */
.nb-cell {
  @apply rounded-[10px] border border-[var(--line)] bg-[var(--surface)]
         overflow-hidden transition-colors duration-150;
}
.nb-cell[data-focused="true"] {
  @apply border-[var(--code-active-ring)] ring-2 ring-[rgba(14,165,233,0.18)];
}

.nb-cell-editor {
  @apply bg-[var(--code-bg)] font-mono text-[14px] leading-[1.55]
         text-[var(--ink-900)] border-y border-[var(--line)];
}

.nb-cell-stdout {
  @apply bg-[var(--code-stdout-bg)] font-mono text-[13px] leading-relaxed
         text-[var(--ink-900)] px-4 py-3 whitespace-pre-wrap overflow-x-auto;
}

/* Friendly Error Explanation Card */
.nb-error-explain {
  @apply bg-[var(--code-stderr-bg)] border-l-4 border-l-[var(--status-danger)]
         px-4 py-3 text-[14px] text-[#7F1D1D] flex flex-col gap-2;
}
```

### 4.1 Pondering Words (Code Lab Tone)

- `"Running cell"` — Web Worker executing Python inside WASM
- `"Verifying against engine"` — comparing learner output variable to `F051`/`F053`/`F060`
- `"Framing feedback"` — translating Python traceback into plain-English hint
- `"Honing your hint"` — generating minimal starter cell without dumping the entire solution

---

## 5. TypeScript Prop & Data Contracts

```ts
export type KernelState = 'cold_loading' | 'ready' | 'running' | 'restarting' | 'error' | 'offline';
export type CellKind = 'code' | 'markdown';

export interface CellOutput {
  id: string;
  stream: 'stdout' | 'stderr' | 'image_png' | 'table_json';
  content: string;
  truncated?: boolean;
  altText?: string;            // auto-generated accessibility description
}

export interface FriendlyErrorExplanation {
  exceptionType: string;       // e.g. "ModuleNotFoundError", "ZeroDivisionError", "TimeoutError"
  lineNumber?: number;
  rawTraceback: string;        // collapsible for advanced learners
  plainSummary: string;        // 1-2 sentences, beginner friendly
  suggestedFix?: string;
  isSandboxPolicyBlock: boolean;
}

export interface EngineParityResult {
  targetLabel: string;         // e.g. "II-2 carrier posterior"
  engineFnId: 'F051' | 'F053' | 'F060' | 'F093';
  studentValue: number;
  engineValue: number;
  engineBounds?: [number, number];
  absDiff: number;
  status: 'exact_match' | 'close_gap' | 'mismatch' | 'unverified';
  coachingNote: string;
}

export interface NotebookCell {
  cellId: string;
  order: number;
  kind: CellKind;
  source: string;
  executionCount: number | null;
  elapsedMs: number | null;
  outputs: CellOutput[];
  errorExplain?: FriendlyErrorExplanation;
  parityCheck?: EngineParityResult;
}

export interface SandboxTelemetry {
  kernelState: KernelState;
  wasmLoadPct: number;         // 0..100 during cold start
  memoryUsedMb: number;
  memoryCapMb: 256;
  cellElapsedMs: number;
  cellTimeCapMs: 10000;
  networkBlocked: true;
  fsScope: 'synthetic_memfs';
}

export interface CodeLabNotebook {
  notebookId: string;
  title: string;
  templateId?: string;
  syntheticFamilyId?: string;
  cells: NotebookCell[];
  updatedAtIso: string;
  dataBadge: 'SYNTHETIC_DATA';
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 Cold Start & Worker Execution Flow

1. On first visit to `/learn/code`, UI immediately renders the starter notebook markdown & editable code cells (zero blocking blank screen!) while Pyodide loads asynchronously in the Web Worker (`Kernel: Loading WASM 64%`).
2. Clicking `[▶ Run]` while loading queues the cell and executes automatically when `Kernel: Ready ●`.
3. Every execution starts a `10.0 s` watchdog timer. Reaching `7.0 s` turns the elapsed pill amber (`7.2 s / 10.0 s — approaching cap`); reaching `10.0 s` terminates the Worker cleanly, resets memory to `0 MB`, respawns a fresh Worker, and displays the recovery card without losing any cell source code!
4. **Error-explanation translator:** Common genetics/Python errors (`KeyError`, `ZeroDivisionError`, `ValueError: probabilities must sum to 1`, `ModuleNotFoundError` for `requests`/`urllib`/`os`, `MemoryError`) map locally to plain-language boxes with raw traceback collapsed behind `<details>`.
5. **Engine parity check:** Clicking `[Verify w/ Engine]` reads the nominated output scalar/dict from Worker memory and calls `POST /v1/learn/code/verify-parity` against deterministic engine outputs (`F051`/`F053`/`F060`) — **never** sending arbitrary student Python code to the server!

### 6.2 Required UI States

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Cold WASM loading** | Cells fully readable & editable immediately; progress bar in Sandbox Bar (`"Preparing Python sandbox... 64%"`). |
| **Running** | Subtle pulsing dot on cell gutter + live monotonic timer (`1.4 s / 10.0 s`) + prominent `[■ Stop]` button. |
| **Timeout / OOM** | Friendly recovery panel keeping code intact; notes Worker restarted cleanly with 0 MB leaked. |
| **Offline (after cached)** | Once Pyodide assets are cached via Service Worker, **Code Lab runs 100% offline!** Only `[Verify w/ Engine]` and cloud notebook sync show `"Offline — waiting for reconnect"`. |
| **Error (Worker crash / browser lacks WASM)** | Fallback banner explaining WASM requirement with option to view worked static notebook in `/learn/concepts`. |
| **Reduced motion** | Static progress bar steps and no pulsing gutter indicator. |

---

## 7. Keyboard Shortcuts

| Key | Scope | Action |
| :--- | :--- | :--- |
| `Shift+Enter` | Cell editor | Run current cell and advance to next cell |
| `Ctrl+Enter` | Cell editor | Run current cell and stay in place |
| `Escape` | Cell editor | Exit editor into cell command mode |
| `J` / `K` or `↑` / `↓` | Command mode | Move focus between cells |
| `A` / `B` | Command mode | Insert new code cell Above / Below |
| `M` / `Y` | Command mode | Convert cell to Markdown / Python |
| `Ctrl+Shift+C` | Notebook | Stop running cell immediately (terminates/restarts Worker if stuck) |
| `Ctrl+S` | Notebook | Save notebook snapshot to cloud & IndexedDB |
| `Ctrl+Shift+E` | Notebook | Run `Verify w/ Engine` parity check on active output |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **Tab trap prevention (WCAG 2.1.2):** Code editor defaults to `Tab` inserting 2/4 spaces *until* user presses `Escape` (clearly hinted in editor aria-description: `"Press Escape then Tab to leave editor"`).
2. **High-contrast syntax highlighting:** Every token color achieves `>= 4.5:1` contrast against `#F7FAFE` (`#1252B8` = 6.7:1, `#0D7A70` = 4.9:1, `#0B6B9E` = 5.6:1, `#526073` = 6.0:1).
3. **Output & error live announcements:** Cell completion announces `"Cell 2 finished in 0.4 seconds. Posterior: 0.2857."` via `aria-live="polite"`; errors announce exception type once.
4. **Accessible plot outputs:** Matplotlib figures are wrapped in `ChartFrame` with an auto-extracted tabular summary when available and editable alt text before saving to Notebook.
5. **Resource caps readable non-visually:** Memory & time pills include `role="meter"` with `aria-valuenow`, `aria-valuemax`, and descriptive labels.

---

## 9. Backend API & Learning-Service Mappings

### 9.1 Execution Isolation Note (UX Plan §12.1)

Student Code Lab executes **100% client-side in WebAssembly** (`Pyodide`). No arbitrary student Python is ever sent to backend servers — eliminating RCE risk and server GPU/CPU cost. Server-side container sandboxes (`F106–F108`) are reserved exclusively for **GenInherit Research** cohort aggregates.

### 9.2 Existing & New Endpoints

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /v1/families/{family_id}/pedigree` | Fetches synthetic JSON dataset mounted into Worker `/synthetic` | Synthetic IDs only |
| `GET /v1/learn/code/templates` | Lists starter notebook templates + synthetic dataset manifests | Cached for offline use |
| `GET /v1/learn/code/notebooks/{id}` | Loads saved learner notebook (cells + markdown) | No server execution |
| `PUT /v1/learn/code/notebooks/{id}` | Saves learner notebook JSON | Size-capped at 1 MB |
| `POST /v1/learn/code/verify-parity` | Compares numeric/JSON output against deterministic `F051`/`F053`/`F060` | Accepts values only, NEVER code |

---

## 10. Friendly Error Catalog (Common Learner Mistakes)

| Exception / Pattern | Plain-Language Summary Shown | Auto-Suggested Action |
| :--- | :--- | :--- |
| `ModuleNotFoundError: requests` / `urllib` / `httpx` | "Network access is disabled inside the browser sandbox." | Replace with `load_synth_case(...)` starter snippet |
| `PermissionError` / `FileNotFoundError` outside `/synthetic` | "Only the in-memory `/synthetic` folder is mounted." | Insert path helper `SYNTH_DIR / "fam104.json"` |
| `ZeroDivisionError` in Bayes denominator | "Denominator reached 0 — verify priors + false-positive rates." | Link to `Concepts: Bayesian Posterior` |
| `ValueError: probabilities do not sum to 1` | "Genotype/allele frequencies drift when rounded too early." | Offer `np.isclose(sum(p), 1.0)` check cell |
| `MemoryError` / heap `> 256 MB` | "Array exceeded the 256 MB browser cap." | Suggest `dtype=np.float32` or smaller `n_trials` |
| `TimeoutError` (`>= 10.0 s`) | "Cell ran past 10 s; Worker cleanly terminated and respawned." | Suggest vectorized NumPy instead of nested loop |
| `RecursionError` in kinship loop | "Cycle or un-memoized path walk hit stack depth." | Insert `@lru_cache` memoization starter |

---

## 11. Pyodide Worker Message Protocol (Main Thread <-> Worker)

```ts
export type MainToWorkerMsg =
  | { type: 'INIT'; synthFiles: Record<string, string>; wheelManifestHash: string }
  | { type: 'RUN_CELL'; cellId: string; source: string; timeCapMs: 10000 }
  | { type: 'GET_SCALAR'; cellId: string; variableName: string }
  | { type: 'RESET_MEMFS' };

export type WorkerToMainMsg =
  | { type: 'LOAD_PROGRESS'; pct: number; stage: string }
  | { type: 'READY'; pyodideVersion: string; memoryMb: number }
  | { type: 'STDOUT'; cellId: string; chunk: string; truncated: boolean }
  | { type: 'FIGURE'; cellId: string; pngBase64: string; suggestedAlt: string }
  | { type: 'DONE'; cellId: string; elapsedMs: number; memoryMb: number }
  | { type: 'ERROR'; cellId: string; exceptionType: string; traceback: string; policyBlocked: boolean }
  | { type: 'SCALAR_RESULT'; cellId: string; value: number | null; error?: string };
```

### 11.1 Content Security Policy (CSP) Requirements

```http
Content-Security-Policy:
  worker-src 'self' blob:;
  script-src 'self' 'wasm-unsafe-eval';
  connect-src 'self';
```
Inside the Pyodide Worker bootstrap script, `self.fetch`, `self.XMLHttpRequest`, `self.WebSocket`, and `self.EventSource` are overwritten to throw `SandboxNetworkBlockedError` immediately after wheels finish initializing — ensuring **zero outbound requests** even if a student crafts malicious Python.

---

## 12. Responsive Layout & Breakpoints

| Breakpoint | Width | Layout Adaptation |
| :--- | :--- | :--- |
| **Desktop** | `>= 1280px` | 3-column shell (`Files/Templates 220px | Notebook 1fr | Tutor/Parity 320px`) |
| **Tablet** | `768px–1279px` | Templates collapse into top dropdown; Parity drawer slides over right edge |
| **Mobile** | `< 768px` | Optimized for **reading + tweaking sliders/constants + running cells**; soft banner notes `"Larger notebooks are more comfortable on tablet/desktop"` |

---

## 13. Component Acceptance Checklist (QA / E2E)

- [ ] First load renders notebook markdown & editable code cells immediately while WASM loads in background.
- [ ] Running `import requests; requests.get("https://example.com")` is cleanly blocked with friendly policy card.
- [ ] Running `while True: pass` terminates Worker at `10.0 s` (`± 250 ms`), respawns clean Worker, and preserves cell source!
- [ ] Memory telemetry pill switches amber at `200 MB` and red at `240 MB`.
- [ ] Output truncation kicks in strictly at 200 lines / 64 KB stdout without freezing DOM scroll.
- [ ] `POST /v1/learn/code/verify-parity` payload contains **numeric result only** — zero Python source code sent over network.
- [ ] Pressing `Escape` then `Tab` cleanly exits the code editor (no WCAG 2.1.2 keyboard trap).
- [ ] After initial asset cache, toggling browser offline mode still executes NumPy/Matplotlib starter templates cleanly.
- [ ] `.ipynb` export embeds markdown notice `"SYNTHETIC DATA ONLY — generated in GenInherit Learn WASM sandbox"`.

---

## 14. Anti-Patterns to Reject

- **Do NOT** send student Python code strings to a backend `eval()` or container endpoint in Learn — keep execution strictly inside the browser WebAssembly Worker.
- **Do NOT** hide memory/time limits until after a tab freezes — always display the persistent `Mem: 84/256 MB` and `Cap: 10s/cell` telemetry strip.
- **Do NOT** dump raw 40-line Python tracebacks as the primary message; always lead with the plain-language explanation card.
- **Do NOT** allow `micropip` network downloads or arbitrary third-party packages inside the synthetic sandbox.
- **Do NOT** present LLM-guessed formulas as ground truth — always verify student numeric outputs against the deterministic engine (`F051`/`F053`/`F060`).
- **Do NOT** silently drop unsaved cell edits when terminating a timed-out Worker.
- **Do NOT** mount real clinical datasets or allow arbitrary local `.csv`/`.vcf` uploads containing PHI into the student notebook filesystem.

---

## 15. `geninherit_edu` Helper Module API (Mounted in Worker)

To keep starter cells short, readable, and strictly synthetic, every Pyodide Worker mounts a lightweight pure-Python helper package (`geninherit_edu`, read-only wheel) pre-loaded with curated datasets:

| Function | Signature | Return / Behavior |
| :--- | :--- | :--- |
| `load_synth_case` | `(case_id: str) -> dict` | Loads JSON from `/synthetic/{case_id}.json`; raises `ValueError` for unknown IDs |
| `list_synth_cases` | `() -> list[str]` | Lists bundled synthetic case IDs (`SYN-FAM-104`, `SYN-FAM-118`, `SYN-FAM-209`, etc.) |
| `kinship_edges` | `(case: dict) -> list[tuple]` | Returns `(parent_id, child_id)` DAG pairs for recursion & path-counting labs |
| `penetrance_curve` | `(gene_profile: str, ages) -> np.ndarray` | Evaluates reference age-dependent penetrance curve matching `F060` |
| `assert_prob` | `(p: float, label="prob") -> None` | Friendly student assertion verifying `0.0 <= p <= 1.0` without rounding drift |
| `plot_pedigree_sketch` | `(case: dict, highlight=None) -> Figure` | Optional Matplotlib diagnostic sketch for comparing student results |

### 15.1 Sample `.ipynb` Export Metadata Footer

```json
{
  "metadata": {
    "geninherit_learn": {
      "data_mode": "SYNTHETIC_DATA_ONLY",
      "runtime": "pyodide-wasm-worker",
      "network_access": false,
      "time_cap_seconds": 10,
      "memory_cap_mb": 256,
      "source_template": "tpl-bayes-age",
      "engine_parity_verified": ["F051", "F060"],
      "disclaimer": "Educational synthetic data only. Not for clinical diagnosis."
    }
  }
}
```

### 15.2 Threat Model Snapshot (In-Browser WASM Sandbox)

| Threat | Mitigation | Residual Risk |
| :--- | :--- | :--- |
| **Infinite loop / tab freeze** | Dedicated Web Worker + main-thread `10.0 s` `worker.terminate()` watchdog | None (instant recovery) |
| **Memory exhaustion / crash** | Soft warn `200 MB`, hard kill `256 MB`, capped stdout (`64 KB`) & max `3` figures/cell | Browser tab unaffected |
| **Data exfiltration (`fetch`, WS)** | Worker globals nulled post-init + strict CSP (`connect-src 'self'`) | Zero outbound calls |
| **Supply-chain wheel tampering** | SRI SHA-384 integrity hashes checked before loading Pyodide & NumPy wheels | Pinned static manifest |
| **Server RCE via student code** | **Zero backend execution** — server only sees numeric scalars on `verify-parity` | Eliminated by design |
| **Accidental PHI paste into cell** | Local client heuristic regex warns on email/MRN/phone patterns before save | Soft non-blocking banner |

### 15.3 Telemetry Events (Non-PII)

- `learn.codelab.kernel_ready` `{ loadMs, cachedHit }`
- `learn.codelab.cell_executed` `{ templateId, elapsedMs, status, errorType? }`
- `learn.codelab.cell_timeout` `{ elapsedMs, memoryMb }`
- `learn.codelab.parity_checked` `{ engineFnId, status }`
- `learn.codelab.notebook_exported` `{ format: "ipynb" | "notebook_entry" }`

---

*Cross-references:* [12_what_if_lab_and_sensitivity_ribbon.md](./12_what_if_lab_and_sensitivity_ribbon.md) · [17_socratic_tutor_chat_and_hint_ladder.md](./17_socratic_tutor_chat_and_hint_ladder.md) · [19_notebook_saved_explanations_and_export.md](./19_notebook_saved_explanations_and_export.md) · [20_responsive_accessibility_states_and_backend_map.md](./20_responsive_accessibility_states_and_backend_map.md)
