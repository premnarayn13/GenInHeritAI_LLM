# 13 — Analysis Diff, Compare & Reproducibility Checks

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** `/research/compare?left=<id>&right=<id>&mode=<recipe|results|cohort|repro>`  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Core Capabilities

Science requires comparing two states rigorously: **did an effect persist when we upgraded the cohort, changed the unknown (`◌`) policy, swapped the statistical model, or re-ran the identical sealed recipe six months later?**

This surface unifies four specialized views under one synchronized shell:
1. **Recipe Diff:** Canonical JSON/parameter diff showing exact changes across cohort snapshot, inclusion rules, test family, multiple-testing correction, covariates, seed, and software container digest.
2. **Results Delta:** Paired signal comparison — effect-size shift plot (Bland–Altman / Scatter `log2OR_left` vs `log2OR_right`), rank correlation (`Spearman ρ`), and **Flip Matrix** (signals that gained/lost FDR significance or flipped direction).
3. **Cohort Drift:** Aggregate distribution comparison (MOI mix, generation depth, `◌` unknown fraction, `◐` conflict rate) — strictly aggregate, zero individual diffing.
4. **Repro Check (Determinism Audit):** Re-executes a sealed recipe in a clean sandbox and classifies exact reproducibility across 4 tiers: `BIT_IDENTICAL`, `NUMERIC_WITHIN_EPS`, `ENV_DRIFT_ONLY`, or `NON_REPRODUCIBLE`.

---

## 2. Reproducibility Verdict Tiers

| Tier Badge | Color | Criteria | Interpretation |
| :--- | :--- | :--- | :--- |
| `● BIT_IDENTICAL` | `--status-ok` `#0D9488` | Output SHA-256 matches original byte-for-byte | Gold-standard reproducibility |
| `● NUMERIC_WITHIN_EPS` | `#0F766E` / `--brand-50` | Max `|Δp| < 1e-12`, `|Δlog2OR| < 1e-9`, identical `fdr_pass` set | BLAS/CPU float variance only |
| `◐ ENV_DRIFT` | `--status-warn` `#D97706` | Container image / package version changed; `fdr_pass` may match | Pin container digest in bundle |
| `× NON_REPRODUCIBLE` | `--status-danger` `#DC2626` | Any `fdr_pass` flips, missing artifact, or `|Δlog2OR| > 1e-6` | Blocks journal-ready badge |

---

## 3. Desktop Wireframe (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Compare & Repro         [A: ANL-0102 v]  [<->]  [B: ANL-0102-A v]      |
| Tabs: [Recipe Diff (4)]  [Results Delta]  [Cohort Drift]  [Repro Check: ● VERIFIED]   [Export Diff]|
+----------------------------------------------------------------------------------------------------+
| SUMMARY STRIP                                                                                      |
| [Recipe Changes: 4]   [Spearman ρ: 0.94]   [FDR Agreement: 34/38 (89%)]   [Flipped: 4]   [● Mask]  |
+-----------------------------------------------------+----------------------------------------------+
| PAIRED EFFECT-SIZE SCATTER (log2OR A vs B)          | SIGNIFICANCE FLIP MATRIX (BH q < 0.05)       |
|  +-----------------------------------------------+  |                 B: Pass    B: Fail   B: Mask |
|  | B                                          *  |  |  A: Pass        [ 34 ]     [ 4 !]    [  0  ] |
|  | 4 |                                    *      |  |  A: Fail        [ 2 !]     [1,194]   [  2  ] |
|  | 2 |                         *  o  *           |  |  A: Mask        [  0 ]     [  1  ]   [ 11  ] |
|  | 0 | - - - - - - - - - - . : * - - - - - - - - |  |  ------------------------------------------- |
|  |-2 |           *    .                          |  |  Flipped signals highlighted in amber:       |
|  |   +------+------+------+------+------+------> |  |  • HFE:liver_iron  (A: q=.041 -> B: q=.092)  |
|  |         -2      0      2      4       A       |  |  • COL4A5:hematur  (A: q=.048 -> B: q=.061)  |
|  |   Diagonal = y=x (identical) | ! = flipped    |  |  • NOD2:crohn_idx  (A: q=.068 -> B: q=.039)  |
|  +-----------------------------------------------+  |  • CFTR:pancreatic (A: q=.052 -> B: q=.044)  |
+-----------------------------------------------------+----------------------------------------------+
| CANONICAL RECIPE DIFF (Unchanged collapsed — 18 hidden · [Show all])                               |
| KEY PATH                        A: ANL-0102 (LOCKED)          B: ANL-0102-A (POST-HOC)     IMPACT  |
| ------------------------------  ----------------------------  ---------------------------  ------- |
| recipe.unknown_policy           "exclude"                     "treat_as_absent"            HIGH    |
| recipe.cohort_snapshot_id       "gih-coh-2026.11"             "gih-coh-2026.11"            NONE    |
| recipe.random_seed              20261115                      20261115                     NONE    |
| env.container_digest            sha256:41f0...8e21            sha256:41f0...8e21           NONE    |
| stats.lambda_gc                 1.04                          1.12 (+0.08)                 MEDIUM  |
| stats.n_masked_cells            14                            11 (-3 secondary)            PRIVACY |
+----------------------------------------------------------------------------------------------------+
| [Trigger Clean-Room Repro Check]    [Attach Diff to Report Appendix]    [Copy Repro Receipt JSON]  |
+----------------------------------------------------------------------------------------------------+
```

---

## 4. Clean-Room Repro Check Sub-View (`?mode=repro`)

```text
+----------------------------------------------------------------------------------------------------+
| CLEAN-ROOM REPRODUCIBILITY CHECK · ANL-0102 (manifest sha256:55e90bc3a1)                           |
+----------------------------------------------------------------------------------------------------+
| STEP                      ORIGINAL (2026-11-15)       RE-RUN (2026-12-29)           STATUS         |
| ------------------------- -------------------------   ---------------------------   -------------- |
| 1. Cohort Snapshot Hash   sha256:99d1...02ab          sha256:99d1...02ab            ● MATCH        |
| 2. Container Image Digest sha256:41f0...8e21          sha256:41f0...8e21            ● MATCH        |
| 3. Python / NumPy / SciPy 3.11.9 / 2.1.3 / 1.14.1    3.11.9 / 2.1.3 / 1.14.1       ● MATCH        |
| 4. Random Seed & RNG      PCG64 / 20261115            PCG64 / 20261115              ● MATCH        |
| 5. Output Table Digest    sha256:a77c...33e9          sha256:a77c...33e9            ● BIT_IDENTICAL|
| 6. Max |Δ log2OR|         —                           0.00e+00                      ● PASS         |
| 7. k-Mask Consistency     14 masked (k>=5)            14 masked (k>=5)              ● PASS         |
| -------------------------------------------------------------------------------------------------- |
| Verdict: ● BIT_IDENTICAL — Safe for Journal Submission Bundle (File 17)                            |
| Active thinking: idle  |  Total wall time: 4.18s  |  [Download Signed Repro Certificate (.json)]   |
+----------------------------------------------------------------------------------------------------+
```

---

## 5. Exact CSS & Tailwind v4 Specs

```css
.diff-row-removed {
  background: #FEF2F2;
  border-left: 3px solid #DC2626;
}
.diff-row-added {
  background: #ECFDF5;
  border-left: 3px solid #0D9488;
}
.diff-row-privacy-warn {
  background: #FFFBEB;
  border-left: 3px solid #D97706;
}

.flip-matrix-cell {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 56px;
  border: 1px solid var(--line);
  font-family: "JetBrains Mono", monospace;
  font-variant-numeric: tabular-nums;
}
.flip-matrix-cell[data-variant="agree"] { background: #F2F7FE; color: #0A2A5E; }
.flip-matrix-cell[data-variant="flip"]  { background: #FFFBEB; color: #92400E; border-color: #D97706; }
.flip-matrix-cell[data-variant="masked"]{
  background-image: repeating-linear-gradient(-45deg, #F1F5F9 0 5px, #DCE5F1 5px 10px);
  color: #64748B;
}

.repro-verdict-banner[data-tier="bit_identical"] {
  background: #ECFDF5;
  border: 1px solid #0D9488;
  color: #0F766E;
}
.repro-verdict-banner[data-tier="non_reproducible"] {
  background: #FEF2F2;
  border: 1px solid #DC2626;
  color: #991B1B;
}
```

### Difference Disclosure Privacy Rule
- Comparing two cohorts whose overlap differs by `< k` families (`|A Δ B| < k`, e.g., comparing `N=1,420` vs `N=1,421`) triggers a **DIFFERENCING ATTACK BLOCK**!
- Exact UI response: replaces Results Delta & Cohort Drift values with diagonal hatch + red-amber shield notice: *"Comparison blocked: Cohort difference (ΔN = 1) is below k-anonymity minimum (k = 5). Comparing snapshots differing by fewer than 5 families could expose an individual."*

---

## 6. Component Hierarchy & TypeScript Contracts

```ts
export type ReproTier =
  | 'bit_identical'
  | 'numeric_within_eps'
  | 'env_drift'
  | 'non_reproducible';

export type DiffImpact = 'none' | 'low' | 'medium' | 'high' | 'privacy';

export interface RecipeDiffEntry {
  key_path: string;
  left_value: string | number | boolean | null;
  right_value: string | number | boolean | null;
  changed: boolean;
  impact: DiffImpact;
  explanation?: string;
}

export interface SignalDeltaRow {
  signal_id: string;
  label: string;
  moi: 'AD' | 'AR' | 'XLR' | 'XLD' | 'MT' | 'DENOVO';
  log2_or_left: number | null;
  log2_or_right: number | null;
  delta_log2_or: number | null;
  q_left: number | null;
  q_right: number | null;
  status_transition:
    | 'pass_pass'
    | 'pass_fail'
    | 'fail_pass'
    | 'fail_fail'
    | 'masked_any';
  direction_flipped: boolean;
}

export interface DifferencingCheck {
  allowed: boolean;
  symmetric_diff_families: number | null; // null if blocked & exact delta hidden
  min_k_required: number;
  block_message: string | null;
}

export interface ReproCheckStep {
  step_id: string;
  label: string;
  original_value: string;
  rerun_value: string;
  status: 'match' | 'within_eps' | 'drift' | 'mismatch' | 'running' | 'pending';
  tolerance_note?: string;
}

export interface AnalysisCompareResponse {
  left_id: string;
  right_id: string;
  left_state: string;
  right_state: string;
  differencing_check: DifferencingCheck;
  recipe_diff: RecipeDiffEntry[];
  spearman_rho: number | null;
  fdr_agreement_pct: number | null;
  flip_matrix: {
    pass_pass: number;
    pass_fail: number;
    fail_pass: number;
    fail_fail: number;
    masked_pairs: number;
  } | null;
  deltas: SignalDeltaRow[];
  cohort_drift: Array<{
    metric: string;
    left_pct: number | null;
    right_pct: number | null;
    psi_score: number | null; // Population Stability Index
    suppressed: boolean;
  }>;
}
```

---

## 7. Core User Interaction Flows

### Flow A — Comparing Two Analyses (Swap, Filter, Drill)
1. User selects Analysis A and Analysis B from searchable picker (grouped by `Cohort`, `Post-Hoc Fork`, `Locked`).
2. `[<->]` swaps A/B cleanly via URL update (`history.replaceState`), flipping axes and delta signs immediately.
3. Clicking `[4 !]` in the Flip Matrix filters the scatter plot and table strictly to `pass -> fail` signals.
4. Clicking any flipped row opens an inline side-by-side 2×2 delta drawer explaining *why* it flipped (e.g., `"Unknown (◌) recoding moved n_absent from 210 to 238"`).

### Flow B — Differencing Attack Guardrail Trigger
1. User picks two snapshots where `|A Δ B| < k`.
2. Backend returns `differencing_check.allowed = false` with zero numeric delta fields in payload.
3. UI switches smoothly to the **Privacy Lock Card** recommending a non-overlapping comparison or a snapshot with `ΔN >= k`.
4. Attempt is recorded in the Suppression Log (File 19) for governance review (non-punitive event code `DIFF_BELOW_K_BLOCKED`).

### Flow C — Triggering Clean-Room Repro Check
1. User switches to `Repro Check` tab and clicks **Trigger Clean-Room Repro Check**.
2. SSE stream steps through 7 verification rows with quantitative pondering status: `Verifying hashes` → `Scoping cohort` → `Checking k-anonymity` → `Auditing assumptions`.
3. Resulting certificate displays exact container digest, library versions, seed, max numerical delta, and downloadable signed JSON receipt.
4. Clicking **Pin Repro Badge** writes verification timestamp back to Analysis `ANL-0102` and makes it eligible for the Journal Bundle gate (File 17).

---

## 8. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty (only 1 picked)** | Split picker prompt showing suggested comparators (`Latest Parent Lock`, `Post-Hoc Sensitivity Fork`, `Prior Cohort Snapshot`). |
| **Identical Pair** | Teal banner: *"Exact recipe match — 0 parameter differences. Switch to Repro Check to verify output determinism."* |
| **Differencing Blocked (`ΔN<k`)** | Shielded hatch surface blocking delta metrics and scatter plot; recipe metadata diff remains safely visible. |
| **Loading / Repro Running** | Sequential checkmarks animate (or static step text under reduced motion) as each of 7 steps completes; ETA counter tabular-nums. |
| **Error (missing artifact)** | Marks specific step `× MISMATCH` (`"Original checkpoint hash evicted from archive"`) without crashing unaffected recipe diff rows. |
| **Offline / Stale** | Cached diffs stay interactive; `Trigger Clean-Room Repro Check` disabled with tooltip explaining server sandbox required. |
| **Reduced Motion** | Instant tab transitions; scatter plot points render without tweening from origin. |

---

## 9. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `x` | Swap Left (`A`) and Right (`B`) analyses |
| `1` – `4` | Switch mode (`Recipe`, `Results`, `Cohort Drift`, `Repro`) |
| `c` | Toggle collapse/expand unchanged recipe rows |
| `f` | Filter delta table to FDR-flipped signals only |
| `r` | Trigger Repro Check (on Repro tab) |
| `e` | Export Diff summary (Markdown / CSV / JSON) |

- Every diff row pairs background tint with text label (`HIGH`, `MEDIUM`, `PRIVACY`, `NONE`) and leading `+` / `-` / `≠` symbols for colorblind safety.
- Scatter plot exposes a keyboard-navigable paired table view toggle (`[Plot] / [Table]`).
- Contrast on `flip-matrix-cell[data-variant="flip"]`: `#92400E` on `#FFFBEB` = **7.1:1**.

---

## 10. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Audit chain lookup | `GET /v1/admin/audit/verify` | Existing (Phase-3) | Validates both analyses' lock seals |
| Compare two analyses | `GET /v1/research/compare` | Proposed | Query: `left`, `right`; runs server-side differencing check |
| Start repro audit | `POST /v1/research/analyses/{id}/repro-check` | Proposed | Spawns clean-room container run |
| Stream repro events | `GET /v1/research/repro-checks/{check_id}/events` | Proposed | SSE: `step.started`, `step.passed`, `step.mismatch`, `verdict.ready` |
| Download receipt | `GET /v1/research/repro-checks/{check_id}/certificate` | Proposed | Returns signed Ed25519 JSON receipt |

---

## 11. Anti-Patterns & Guardrails

1. **NEVER** allow side-by-side comparison of cohort snapshots differing by fewer than `k` families without hard server-side blocking.
2. **NEVER** hide `ENV_DRIFT` behind a green checkmark — even if output hashes happened to match, container drift must stay visible amber.
3. **NEVER** compute `Δ = B - A` silently when one side has a different `unknown_policy`; force the `HIGH IMPACT` recipe diff row above the fold.
4. **NEVER** discard old repro check failures; retain full check history (pass & fail) for audit transparency.

---

## 12. QA Acceptance Checklist

- [ ] Differencing guard (`|A Δ B| < k`) returns zero numeric deltas in JSON and triggers audit log event.
- [ ] Swapping A/B reverses `log2OR` delta signs and updates Flip Matrix transpose identically.
- [ ] All 4 repro tiers render distinct non-color shape + text labels.
- [ ] Unchanged recipe rows collapse cleanly while preserving `HIGH` and `PRIVACY` rows pinned at top.
- [ ] Signed Repro Certificate JSON passes offline SHA-256 verification.

---

## 13. Cohort Drift Sub-View Wireframe (`?mode=cohort`)

```text
+----------------------------------------------------------------------------------------------------+
| COHORT DRIFT AUDIT · A: gih-coh-2026.11 (N=1,380)  vs  B: gih-coh-2026.12 (N=1,420)  |  ΔN = 40 ●  |
+----------------------------------------------------------------------------------------------------+
| AGGREGATE DISTRIBUTION                  A (%)     B (%)     Δ (pp)    PSI SCORE   DRIFT STATUS     |
| --------------------------------------  --------  --------  --------  ----------  ---------------- |
| MOI: AD                                 34.1%     33.8%     -0.3      0.004       ● Stable         |
| MOI: AR                                 29.4%     29.1%     -0.3      0.006       ● Stable         |
| MOI: DENOVO                             15.8%     16.2%     +0.4      0.009       ● Stable         |
| MOI: XLR / XLD / MT (pooled)             7.2%      9.4%     +2.2      0.068       ◐ Minor Shift    |
| Unknown Phenotype (◌) Share             14.9%     12.1%     -2.8      0.082       ◐ Improved       |
| Conflicting Evidence (◐) Share           1.8%      1.4%     -0.4      0.011       ● Stable         |
| Pedigree Depth = 4+ generations         12.3%     12.9%     +0.6      0.007       ● Stable         |
| Rare Slice: MT x Depth>=4               [//]      [//]      [//]      [//]        suppressed (k<5) |
+----------------------------------------------------------------------------------------------------+
| PSI Legend: < 0.10 Stable ●  |  0.10–0.25 Moderate Shift ◐  |  >= 0.25 Major Shift × (warn report) |
+----------------------------------------------------------------------------------------------------+
```

---

## 14. Differencing-Attack Block Card Wireframe (`|A Δ B| < k`)

```text
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|   +--------------------------------------------------------------------------------------------+   |
|   |  [//]  COMPARISON BLOCKED BY DIFFERENCING GUARDRAIL (k >= 5)                               |   |
|   |                                                                                            |   |
|   |  The selected cohorts differ by fewer than 5 families (|A Δ B| < k). Displaying results    |   |
|   |  deltas or marginal shifts between nearly identical snapshots could reveal information    |   |
|   |  about an individual family.                                                               |   |
|   |                                                                                            |   |
|   |  • Recipe metadata diff remains visible below (safe, no cohort counts).                    |   |
|   |  • Exact delta |A Δ B| is intentionally omitted from server response.                      |   |
|   |  • Logged as routine guardrail event (DIFF_BELOW_K_BLOCKED) — non-punitive.                |   |
|   |                                                                                            |   |
|   |  [Pick Non-Overlapping Snapshot]    [Compare Recipes Only]    [Read Privacy Policy]        |   |
|   +--------------------------------------------------------------------------------------------+   |
|                                                                                                    |
+----------------------------------------------------------------------------------------------------+
```

---

## 15. Reproducibility Certificate JSON Schema (`REPRO_CERT_*.json`)

Attached cleanly to Journal Bundles (File 17) and verifiable offline:

```json
{
  "certificate_version": "1.0.0",
  "analysis_id": "ANL-0102",
  "manifest_sha256": "55e90bc3a19e204b66f1d8c7a3e4f50199aabbccddeeff001122334455667788",
  "original_run_iso": "2026-11-15T14:22:10Z",
  "repro_run_iso": "2026-12-29T12:11:44Z",
  "tier": "bit_identical",
  "max_abs_delta_log2_or": 0.0,
  "max_abs_delta_p": 0.0,
  "fdr_set_identical": true,
  "k_mask_identical": true,
  "k_threshold": 5,
  "container_digest_original": "sha256:41f0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e88e21",
  "container_digest_rerun": "sha256:41f0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e88e21",
  "runtime_versions": {
    "python": "3.11.9",
    "numpy": "2.1.3",
    "scipy": "1.14.1"
  },
  "random_seed": 20261115,
  "rng_algorithm": "PCG64",
  "output_sha256_original": "a77c4012d9e8f1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f433e9",
  "output_sha256_rerun": "a77c4012d9e8f1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f433e9",
  "wall_time_seconds": 4.18,
  "signature": {
    "alg": "Ed25519",
    "key_id": "gih-audit-2026-q4",
    "sig_b64": "BASE64_SIGNATURE_REDACTED_IN_SPEC"
  }
}
```

---

## 16. SSE Event Stream for Repro Checks (`GET /v1/research/repro-checks/{check_id}/events`)

| Event Type | Thinking Word | Payload Highlights |
| :--- | :--- | :--- |
| `repro.started` | `Verifying hashes` | `analysis_id`, `container_digest` |
| `step.started` | `Scoping cohort` / `Checking k-anonymity` | `step_id`, `label` |
| `step.passed` | `Auditing assumptions` | `step_id`, `rerun_value`, `status: 'match' \| 'within_eps'` |
| `step.drift` | `Auditing assumptions` | `step_id`, `tolerance_note`, `status: 'drift'` |
| `step.mismatch` | `Auditing assumptions` | `step_id`, `original_value`, `rerun_value` |
| `verdict.ready` | `Sealing recipe` | `tier`, `certificate_url`, `wall_time_seconds` |

---

## 17. Statistical Interpretation Helper Copy

| Metric | Inline Tooltip Text |
| :--- | :--- |
| **Spearman `ρ`** | `"Rank-order correlation of log2(OR) across signals unmasked in both runs. Values >= 0.90 indicate high rank stability."` |
| **PSI (Population Stability Index)** | `"Measures aggregate shift between cohort snapshots: <0.10 stable, 0.10–0.25 moderate, >=0.25 major drift."` |
| **FDR Agreement %** | `"Percentage of signals passing BH q < 0.05 in either run that pass in both runs (Jaccard overlap on survivor sets)."` |
| **Max `|Δp|`** | `"Largest absolute p-value difference among unmasked signals. < 1e-12 qualifies as NUMERIC_WITHIN_EPS."` |

---

## 18. Detailed Edge Cases & Failure Modes

1. **Disjoint Hypothesis Sets (`m_A != m_B`):** Banner warns `"Test denominators differ (A: m=1,248 vs B: m=1,512). Comparison restricted to 1,190 shared signals; 378 unmatched rows excluded from Spearman ρ."`
2. **One Run Sealed, One Exploratory Draft:** Left column renders `● LOCKED` indigo border; right column renders `◌ EXPLORATORY` dashed border; Export Diff enforces warning footer `"Includes unsealed draft values."`
3. **Asymmetric Masking:** Signal unmasked in A (`n=6`) and masked in B (`n=4` after cohort tweak) enters the `B: Mask` column of the Flip Matrix — **never** exposes A's count alongside a difference that would pinpoint the dropped families! If `n_A = 6` and `B` is missing 1 family, server **masks both sides** in Compare response to prevent subtraction attacks.
4. **Archived Container Image:** If `sha256:41f0...` was pruned from registry, UI marks Step 2 `◐ ENV_DRIFT` and allows running under current pinned image with explicit non-identical caveat.

---

## 19. Compare & Repro Automated QA Specs

- [ ] **Symmetric Subtraction Test:** When A and B overlap heavily and differ by `1` family, assert API returns `allowed: false` and strips `deltas`, `flip_matrix`, and `cohort_drift` counts.
- [ ] **Asymmetric Mask Test:** When a signal is unmasked in A (`6`) and suppressed in B (`<5`), verify Compare UI masks both cells to prevent back-calculation.
- [ ] **Swap Symmetry Test:** Clicking `[<->]` twice yields byte-identical visual state and URL params.
- [ ] **Offline Cert Test:** Download `REPRO_CERT_*.json`, alter 1 character in `output_sha256_rerun`, verify signature check rejects cleanly.
- [ ] **Keyboard Flow:** Switch all 4 modes via `1`–`4`, collapse unchanged via `c`, filter flipped via `f`, trigger export via `e`.

---

## 20. Detailed Component Props & Hooks Reference (`@geninherit/research-compare`)

```ts
export interface CompareHeaderProps {
  leftId: string;
  rightId: string;
  mode: 'recipe' | 'results' | 'cohort' | 'repro';
  onSwap: () => void;
  onSelectLeft: (id: string) => void;
  onSelectRight: (id: string) => void;
  onModeChange: (mode: CompareHeaderProps['mode']) => void;
  reproTier: ReproTier | null;
}

export interface FlipMatrixProps {
  matrix: NonNullable<AnalysisCompareResponse['flip_matrix']>;
  activeCell: 'pass_pass' | 'pass_fail' | 'fail_pass' | 'fail_fail' | null;
  onFilterCell: (cell: FlipMatrixProps['activeCell']) => void;
}

export interface UseReproStreamOptions {
  checkId: string | null;
  onStepUpdate: (step: ReproCheckStep) => void;
  onComplete: (tier: ReproTier, certUrl: string) => void;
}

export interface CompareTelemetryEvent {
  event: 'compare.opened' | 'compare.swapped' | 'compare.diff_blocked' | 'repro.completed';
  mode: CompareHeaderProps['mode'];
  same_cohort: boolean;
  repro_tier?: ReproTier;
  wall_time_ms?: number;
}
```

### Interaction & Focus Timing Rules
- Clicking any Flip Matrix cell focuses the Delta Table (`aria-live="polite"` announces `"Filtered to 4 signals transitioning from FDR pass to FDR fail"`).
- Export Diff offers `Markdown` (ready for PR/manuscript review), `CSV` (server-sanitized k-masked rows only), and `JSON` (includes canonical `recipe_diff` + `differencing_check`).
- All timestamps render in UTC ISO-8601 compact form (`2026-12-29 12:11Z`) with local timezone available on hover.
- Print CSS formats the Repro Check certificate neatly on a single US Letter / A4 page with zero clipped hashes.

### Cross-Portal Hand-Off Links
- **From Compare -> Pattern Observatory (File 11):** Clicking any `signal_id` opens `/research/patterns?selected=<signal_id>&cohort=<left_cohort>`.
- **From Compare -> Analyses (File 12):** Clicking a state chip (`LOCKED` / `POST-HOC FORK`) opens that analysis's exact protocol timeline.
- **From Compare -> Reports (File 17):** `[Attach Diff to Report Appendix]` embeds a sealed k-masked Flip Matrix table with `recipe_sha256` pair footer.
- **From Compare -> Governance (File 19):** Any `DIFF_BELOW_K_BLOCKED` guardrail card links directly to the corresponding metadata event in `/research/governance?tab=suppressions`.
