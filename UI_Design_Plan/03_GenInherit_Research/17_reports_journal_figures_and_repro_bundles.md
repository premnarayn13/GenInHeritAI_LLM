# 17 — Reports, Journal-Ready Figures & Repro Bundles

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Routes:** `/research/reports` (library) · `/research/reports/:reportId` (composer) · `/research/bundles/:bundleId` (package inspector)  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` UI / `15px` manuscript preview (`IBM Plex Sans` / `Inter`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Publication-Grade Integrity

Scientific papers often collapse between **analysis** and **publication**: figures get tweaked in Illustrator, numbers get manually rounded into Word tables, p-values drift out of sync with the underlying script, and supplementary reproducibility zips omit random seeds or container digests.

The **Reports & Repro Bundles** studio eliminates manual copy-paste drift by binding every manuscript element directly to verified, immutable artifacts:
1. **Live-Linked Metric Tokens (`{{ANL-0104:odds_ratio}}`):** Inline manuscript numbers are resolved from sealed analysis outputs (`PREREG_LOCKED` / `COMPLETED`) and render with a subtle clickable citation dot showing `● sealed` vs `◐ post-hoc fork`.
2. **Journal-Ready Figure Composer:** Vector-first (`SVG` / `PDF` / `EPS` + `600 DPI PNG` raster fallback) styled to strict publication presets (`Nature Genetics`, `AJHG`, `NEJM Evidence`, `Preprint Clean`) — with mandatory k-anonymity footer, sample denominator `m`, and automatic caption provenance.
3. **One-Click Reproducibility Bundle (`.tar.zst` / `.zip`):** Packages `MANIFEST.json`, `RECIPE.lock`, `CONTAINER.digest`, sanitized aggregate tables (`.csv` / `.parquet`), vector figures, `ENVIRONMENT.yml`, `CITATION.cff`, `PRIVACY_ATTESTATION.pdf`, optional `REPRO_CERTIFICATE.json` (from File 13), and cryptographic `SHA256SUMS`.
4. **Hard Pre-Export Release Gate:** Blocks exporting a `"Journal-Ready"` bundle if any embedded figure comes from an unsealed notebook, contains a `k < 5` disclosure risk, or lacks an explicit `POST-HOC` disclosure tag on amended analyses.

---

## 2. Desktop Wireframe — Report Composer (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research / Reports / PKD1 Penetrance Paper v1.2     [Preset: Nature Genetics v]     |
| Gate: [● 6/6 Sealed] [● 0 PII] [● Repro BIT_IDENTICAL] [◐ 1 Post-Hoc]  [Preview] [Build Bundle]    |
+-----------------------+-----------------------------------------------------+----------------------+
| OUTLINE & ASSETS      |  MANUSCRIPT & LIVE FIGURE CANVAS                    | FIGURE / BUNDLE SPEC |
| --------------------- |  -------------------------------------------------  | -------------------- |
| Sections              |  +-----------------------------------------------+  | Selected: Fig 2      |
|  1. Abstract          |  | 2. Results                                    |  | Source: SWP-884      |
|  2. Cohort & Privacy  |  |                                               |  | Recipe: 8f31c9a20b   |
|  3. Pattern Results   |  | Across 1,420 families (k>=5 masked; 0 indiv.  |  | Seal: ● PREREG_LOCK  |
|  4. Sensitivity (◌)   |  | records exposed), PKD1 demonstrated strong    |  |                      |
|  5. Model r04_150m    |  | enrichment for renal cysts (OR = [6.42●],     |  | Journal Preset       |
|  6. Limitations       |  | 95% CI [4.18, 9.86], q_BH = [1.40e-08●],      |  | [Nature Genetics  v] |
|                       |  | m = 1,248 tests).                             |  | Width: 183mm (2-col) |
| Pinned Figures (4)    |  |                                               |  | Font:  Arial/Sans 7p |
|  [Fig 1] Cohort Flow  |  | +-------------------------------------------+ |  | Palette: Okabe-Ito   |
|  [Fig 2] Volcano ●    |  | | Fig 2. Volcano Plot (BH q < 0.05, m=1248) | |  | DPI:   600 (PNG/PDF) |
|  [Fig 3] Sens. ◌  ◐   |  | |   -log10(p)   * PKD1:cyst                 | |  | Vector: SVG + PDF    |
|  [Fig 4] Scaling ●    |  | |   - - - - - - - - - - q=0.05 - - - - - -  | |  | -------------------- |
|                       |  | |   . .. : . ..  [14 cells suppressed k<5]  | |  | Auto-Caption Rules   |
| Pinned Tables (2)     |  | +-------------------------------------------+ |  | [x] Include m=1,248  |
|  [Tbl 1] MOI Mix      |  | Caption: Generated from sealed sweep SWP-884  |  | [x] Include k>=5     |
|  [Tbl 2] r04 Gates    |  | (sha256:8f31c9a20b). 14 cells suppressed to   |  | [x] Unknown ◌ note   |
|                       |  | preserve k>=5 anonymity. Post-hoc sensitivity |  | [x] SHA-256 footer   |
| [+ Pin from Gallery]  |  | shown separately in Fig 3 (amber tag).        |  |                      |
|                       |  +-----------------------------------------------+  | Export Formats       |
| Bundle Readiness      |  +-----------------------------------------------+  | [x] PDF (vector)     |
| ● Recipe hashes match |  | Inline Token Guard: Hovering [6.42●] reveals  |  | [x] SVG (clean DOM)  |
| ● k>=5 scan passed    |  | exact source: ANL-0104 -> log2OR=2.6836       |  | [x] PNG 600 DPI      |
| ● Repro cert attached |  +-----------------------------------------------+  | [ ] EPS (legacy)     |
| ◐ 1 Post-Hoc labeled  |                                                     | [Update Fig Preview] |
+-----------------------+-----------------------------------------------------+----------------------+
| Word count: 2,840 | 14 live tokens resolved | 0 stale links | Auto-saved 12:14:02Z | [Check Gate]  |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. Repro Bundle Builder & Manifest Tree (`/research/bundles/:bundleId`)

```text
+----------------------------------------------------------------------------------------------------+
| BUILD REPRODUCIBILITY BUNDLE · RPT-2026-014 (pkd1_penetrance_v1.2_bundle.tar.zst)                  |
+-----------------------------------------------------+----------------------------------------------+
| ARCHIVE CONTENTS (Preview · Est. 18.4 MB)           | PRE-EXPORT RELEASE GATE (Mandatory Checks)   |
| --------------------------------------------------- | -------------------------------------------- |
| pkd1_penetrance_v1.2/                               | [●] All metrics bound to verified SHA-256    |
| ├── MANIFEST.json              (2.1 KB) ●           | [●] Zero raw individual/family IDs in AST    |
| ├── SHA256SUMS                 (1.4 KB) ●           | [●] Every table passes k>=5 + 2ndary mask    |
| ├── CITATION.cff               (0.9 KB) ●           | [●] Container image digest pinned            |
| ├── LICENSE_CC_BY_4.0.txt      (18.6 KB) ●          | [●] Repro Certificate: ● BIT_IDENTICAL       |
| ├── PRIVACY_ATTESTATION.pdf    (84.2 KB) ●          | [◐] Post-Hoc Fork (ANL-0102-A) disclosed     |
| ├── methods/                                        |     clearly in Fig 3 caption & Methods §4    |
| │   ├── ANL-0104_prereg.json   (6.8 KB) ●           | [●] Total test denominator m=1,248 retained  |
| │   ├── SWP-884_recipe.json    (4.2 KB) ●           | -------------------------------------------- |
| │   └── ENVIRONMENT.yml        (1.8 KB) ●           | Optional Redaction / Packaging               |
| ├── figures/                                        | [x] Strip user-local timestamps & paths      |
| │   ├── fig1_cohort_flow.pdf   (112 KB) ●           | [x] Embed machine-readable alt text in PDF   |
| │   ├── fig2_volcano.svg       (420 KB) ●           | [x] Generate FAIR metadata (JSON-LD)         |
| │   ├── fig2_volcano_600.png   (1.9 MB) ●           | [ ] Include draft exploratory notebooks      |
| │   ├── fig3_sensitivity.pdf   (148 KB) ◐           |     (unchecked: recommended off for journal) |
| │   └── fig4_scaling_152m.pdf  (96 KB)  ●           | -------------------------------------------- |
| ├── tables_k_masked/                                | Output Seal Preview:                         |
| │   ├── table1_moi_summary.csv (1.2 KB) ●           | bundle_sha256: d40b91c7e3...2a10             |
| │   └── table2_r04_gates.csv   (1.1 KB) ●           | Verification cmd:                            |
| └── repro/                                          |   $ sha256sum -c SHA256SUMS                  |
|     └── REPRO_CERT_ANL0104.json (3.4 KB) ●          |                                              |
| --------------------------------------------------- | [Cancel]   [Sealing & Download Bundle (.zst)]|
+-----------------------------------------------------+----------------------------------------------+
```

---

## 4. Journal Preset Specification Table

| Preset ID | Single-Col Width | Double-Col Width | Min Font Size | Allowed Font | Colorblind Palette | Output Spec |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `nature_genetics` | `89 mm` | `183 mm` | `5 pt` (labels `7 pt`) | Helvetica / Inter | Blue-Teal-Vermilion | PDF/SVG vector + 300–600 DPI |
| `ajhg` | `85 mm` | `176 mm` | `6 pt` | Arial / IBM Plex Sans | Okabe-Ito | TIFF/PDF 600 DPI |
| `nejm_evidence` | `84 mm` | `175 mm` | `7 pt` | IBM Plex Sans | Locked Research Blues | Vector PDF + CSV source data |
| `preprint_clean` | `90 mm` | `180 mm` | `8 pt` | Inter + JetBrains Mono | Locked Design System | SVG + 300 DPI PNG |

---

## 5. Exact CSS & Tailwind v4 Specs

```css
/* src/styles/research-reports.css */
.report-token {
  display: inline-flex;
  align-items: baseline;
  gap: 3px;
  padding: 0 5px;
  border-radius: 4px;
  font-family: "JetBrains Mono", monospace;
  font-size: 0.92em;
  font-variant-numeric: tabular-nums;
  background: var(--portal-soft);
  color: var(--portal-accent);
  border-bottom: 1.5px solid var(--brand-500);
  cursor: pointer;
}
.report-token[data-origin="post_hoc"] {
  background: #FFFBEB;
  color: #92400E;
  border-bottom-color: #D97706;
}
.report-token[data-origin="stale"] {
  background: #FEF2F2;
  color: #991B1B;
  border-bottom-style: dashed;
  border-bottom-color: #DC2626;
}

.figure-frame-print-preview {
  background: #FFFFFF;
  border: 1px solid var(--line);
  box-shadow: 0 4px 18px rgba(15, 27, 45, 0.06);
  margin: 0 auto;
  padding: 16px;
  max-width: 183mm; /* live-updates to match journal preset */
}

.bundle-tree-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 84px 20px;
  align-items: center;
  height: 28px;
  padding: 0 8px;
  font-family: "JetBrains Mono", monospace;
  font-size: 12px;
  border-radius: 4px;
}
.bundle-tree-row:hover {
  background: var(--brand-50);
}

@media print {
  .report-sidebar, .report-inspector, .report-toolbar { display: none !important; }
  .figure-frame-print-preview { box-shadow: none; border: none; padding: 0; }
}
```

---

## 6. Component Hierarchy & TypeScript Contracts

```ts
export type JournalPresetId = 'nature_genetics' | 'ajhg' | 'nejm_evidence' | 'preprint_clean';
export type ExportFormat = 'pdf' | 'svg' | 'png_600' | 'eps' | 'tiff_600';
export type GateStatus = 'pass' | 'warn_disclosed' | 'block';

export interface LiveMetricToken {
  token_key: string; // e.g. "ANL-0104:odds_ratio"
  rendered_value: string; // e.g. "6.42"
  origin_analysis_id: string;
  origin_state: 'prereg_locked' | 'completed' | 'amended_fork' | 'exploratory';
  recipe_sha256: string;
  stale_upstream: boolean;
}

export interface PinnedFigure {
  figure_id: string;
  label: string; // "Fig 2"
  title: string;
  source_kind: 'pattern_sweep' | 'analysis' | 'code_notebook' | 'model_lab';
  source_id: string;
  recipe_sha256: string;
  is_post_hoc: boolean;
  k_threshold: number;
  suppressed_cells_count: number;
  test_denominator_m: number | null;
  caption_markdown: string;
  auto_caption_flags: {
    include_denominator: boolean;
    include_k_policy: boolean;
    include_unknown_note: boolean;
    include_sha_footer: boolean;
  };
  svg_hash: string;
  alt_text: string;
  preset_id: JournalPresetId;
  column_span: 'single' | 'double';
}

export interface BundleGateCheck {
  check_id: string;
  label: string;
  status: GateStatus;
  detail: string;
  fix_action_route?: string;
}

export interface ReproBundleManifest {
  bundle_id: string;
  report_id: string;
  version: string;
  bundle_sha256: string | null;
  archive_format: 'tar.zst' | 'zip';
  estimated_bytes: number;
  privacy_scan_passed: boolean;
  gates: BundleGateCheck[];
  files: Array<{
    path: string;
    bytes: number;
    sha256: string;
    origin_tag: 'sealed' | 'post_hoc' | 'metadata' | 'privacy_doc';
  }>;
  created_at_iso: string;
  citation_doi_placeholder: string | null;
}
```

---

## 7. Core User Interaction Flows

### Flow A — Inserting a Live Metric Token
1. Inside the manuscript editor, researcher types `{{` to open autocomplete of pinned Analyses & Model Cards (`ANL-0104:odds_ratio`, `SWP-884:fdr_survivors`, `r04_150m:val_iid_loss`).
2. Selecting inserts an atomic non-editable token pill `[6.42●]`.
3. Hovering reveals exact unrounded float (`6.421849`), CI, recipe SHA, and `[Jump to Source]`.
4. If the referenced analysis is later forked (`ANL-0102-A`), the token **never silently updates** — it marks `[6.42◐]` amber until the author explicitly accepts or keeps the original lock.

### Flow B — Styling & Verifying a Journal-Ready Figure
1. User clicks `[Fig 2]` in outline rail and selects preset `Nature Genetics` / `Double column (183mm)`.
2. Live print-scale preview reflows typography to true millimeter scaling, swaps palette to colorblind-safe Okabe-Ito blues/vermilions, and renders diagonal hatch legend cleanly at 7pt.
3. Warnings fire if any text label drops below `5 pt` or two annotations collide (`"Label overlap detected: BRCA2 & CHEK2 — [Auto-Nudge]"`).

### Flow C — Running Release Gate & Building Repro Bundle
1. User clicks **[Build Bundle]**.
2. Thinking pill runs: `Verifying hashes` → `Checking k-anonymity` → `Auditing assumptions` → `Sealing recipe`.
3. Gate checks: (a) AST/SVG text scan for forbidden IDs (`[IND:*]`, `PAT-*`, emails, local paths), (b) All `k >= 5` tables sanitized, (c) `m` denominator present in figure captions, (d) Post-hoc forks visibly disclosed, (e) Clean-room Repro Certificate verified (optional warn or strict policy).
4. Once all blocking gates pass, user downloads `.tar.zst` + prints `PRIVACY_ATTESTATION.pdf` + copies `sha256sum -c SHA256SUMS` verification command.

### Flow D — Handling Stale Link / Broken Hash Before Submission
1. If any upstream asset fails SHA-256 verification, `[Build Bundle]` switches to `[Export Blocked — 1 Error]` with red banner linking straight to the offending Figure or Table.
2. Researcher may still export a watermarked **`DRAFT — NOT FOR SUBMISSION`** PDF preview for internal lab review.

---

## 8. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty Library (0 reports)** | Template cards: `Genetics Association Manuscript`, `Model Card Technical Report`, `Cohort Benchmark Brief`, `Blank Report`. |
| **Figure Label Overlap** | Amber lint indicator beside figure frame with 1-click `[Auto-Nudge Labels]` and physical size ruler toggle (`mm` / `in`). |
| **Gate Blocked (`privacy_fail`)** | Red lock shield listing exact offending token/line (without echoing sensitive value) + `[Open Asset to Fix]`. |
| **Building Archive** | Progress bar streaming file packing + SHA-256 hashing (`11 / 16 artifacts hashed…`). |
| **Offline Mode** | Full manuscript reading & prose drafting cached locally; live token resolution & bundle sealing pause cleanly with `"Reconnect to verify hashes"`. |
| **Reduced Motion** | Disable smooth preview resize animations and packing progress shimmer. |
| **Print Stylesheet** | `@media print` strips all portal chrome, renders clean vector figures at exact physical dimensions, keeps provenance footer crisp. |

---

## 9. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `{{` | Open Live Metric Token picker inside editor |
| `Ctrl/Cmd + Shift + P` | Toggle print-millimeter preview mode |
| `Ctrl/Cmd + Shift + G` | Run Pre-Export Release Gate |
| `Ctrl/Cmd + Shift + B` | Open Build Repro Bundle modal |
| `Alt + 1..6` | Jump to section in manuscript outline |
| `a` (figure focused) | Edit required figure `alt_text` |

- **Mandatory Alt Text:** Journal export gate *warns/blocks* if any pinned figure lacks concise descriptive `alt_text` describing axes, trend, and `k`-mask count.
- **Colorblind Verification Mode:** One-click simulation toggle (`[Protanopia]` / `[Deuteranopia]` / `[Grayscale]`) directly inside the Figure Inspector.
- **Contrast:** Inline amber post-hoc tokens `#92400E` on `#FFFBEB` = **7.1:1**; sealed tokens `#2D3A8C` on `#EEF0FC` = **8.9:1**.

---

## 10. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Existing Phase-3 exports | `POST /v1/runs/{run_id}/exports` | Existing (Phase-3) | Verified `json`/`csv`/`fhir` (`16.9KB`/`1.6KB`/`5.6KB`) |
| Audit verification | `GET /v1/admin/audit/verify` | Existing (Phase-3) | Backs seal integrity check in Release Gate |
| List / CRUD reports | `GET/POST/PATCH /v1/research/reports` | Proposed | Stores Markdown + token bindings + pinned figure refs |
| Pin figure from workbench | `POST /v1/research/reports/{id}/figures` | Proposed | Stores immutable SVG + recipe hash + caption flags |
| Render journal preset | `POST /v1/research/reports/{id}/figures/{fid}/render` | Proposed | Server-side Cairo/Playwright vector PDF/PNG 600 DPI |
| Run release gate | `POST /v1/research/reports/{id}/gate` | Proposed | AST/SVG PII scan, k-check, SHA-256 verification |
| Build repro bundle | `POST /v1/research/reports/{id}/bundles` | Proposed | Streams SSE: `scan.ok`, `render.done`, `hash.done`, `bundle.ready` |
| Download bundle | `GET /v1/research/bundles/{bundle_id}/download` | Proposed | Signed short-lived URL + `Content-Digest: sha-256=...` |

---

## 11. Anti-Patterns & Guardrails

1. **NEVER** allow manual typing of a rounded p-value/OR inside a live-token slot without detaching it visibly as `"unverified static text"`.
2. **NEVER** silently strip the `POST-HOC` disclosure tag when generating a journal figure from an `AMENDED_FORK` analysis.
3. **NEVER** export raw embedded JSON arrays of suppressed cells inside SVG `<metadata>` or hidden chart DOM nodes.
4. **NEVER** permit exporting a `"Journal-Ready"` bundle with an unpinned floating cohort alias or unverified hash.
5. **NEVER** leak local developer usernames, absolute Windows/Linux paths, or internal hostnames inside `ENVIRONMENT.yml` or `MANIFEST.json`.

---

## 12. QA Acceptance Checklist

- [ ] `{{ANL-0104:odds_ratio}}` resolves strictly to verified server float with hover lineage tooltip.
- [ ] All 4 journal presets render accurately at physical millimeter widths with `>= 5 pt` font lint check.
- [ ] Built `.tar.zst` bundle unpacks cleanly and passes `sha256sum -c SHA256SUMS` offline.
- [ ] Simulated raw `[IND:I-1]` string inside caption or figure triggers hard **Release Gate BLOCK**.
- [ ] `Post-Hoc` badge and disclosure caption persist across SVG, PDF, and 600 DPI PNG exports.
- [ ] Colorblind simulation toggles work on all figure canvases without reloading.

---

## 13. Report Library Index Wireframe (`/research/reports`)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Reports & Bundles      [Search title, DOI, SHA...]   [+ New Report]    |
| Filters: [All 18] [Draft 7] [Gate Ready 5] [Blocked 2] [Bundled 4]                                 |
+----------------------------------------------------------------------------------------------------+
| REPORT ID      TITLE                               PRESET            GATE STATUS     UPDATED       |
| -------------  ----------------------------------  ----------------  --------------  ------------- |
| RPT-2026-014   PKD1 Penetrance Paper v1.2          Nature Genetics   ● 6/6 Ready ◐1  12m ago       |
| RPT-2026-013   GenInherit-152M Technical Card      Preprint Clean    ● 6/6 Ready     2h ago        |
| RPT-2026-012   XLR Rare-MOI Power Brief            AJHG              × 1 Blocked     1d ago        |
| RPT-2026-011   BRCA2 Stratified Sensitivity Note   NEJM Evidence     ● Bundled       4d ago        |
+----------------------------------------------------------------------------------------------------+
| Quick Action: [Open Composer]  [Download Latest .tar.zst]  [Copy Citation (CFF/BibTeX)]            |
+----------------------------------------------------------------------------------------------------+
```

---

## 14. Auto-Generated `PRIVACY_ATTESTATION.pdf` Layout Contract

Every sealed Repro Bundle automatically embeds a 1-page machine-verified attestation document:
- **Header:** GenInherit Research Portal logo, Bundle ID, `bundle_sha256`, UTC seal timestamp.
- **Section A — Cohort Scope:** Aggregate family count `N`, immutable snapshot SHA-256, `0` individual records exported.
- **Section B — Anonymization Policy:** Minimum `k` floor enforced (`k >= 5`), secondary margin suppression verified (`ON`), count of suppressed cells *without* revealing values.
- **Section C — Automated Scan Results:** AST/SVG/CSV scanner summary (`0` `[IND:*]` tokens, `0` emails/MRNs, `0` local developer paths).
- **Section D — Epistemic & Multiplicity Disclosure:** List of all sealed analyses (`●`), post-hoc forks (`◐` explicitly flagged), and total test denominators `m`.
- **Footer:** Verification shell command `sha256sum -c SHA256SUMS` + Audit Chain head sequence number.

---

## 15. `MANIFEST.json` Canonical Schema

```json
{
  "manifest_version": "1.0.0",
  "report_id": "RPT-2026-014",
  "bundle_id": "BND-2026-0088",
  "created_at_iso": "2026-12-29T12:15:00Z",
  "journal_preset": "nature_genetics",
  "k_floor_enforced": 5,
  "secondary_suppression": true,
  "privacy_scan_passed": true,
  "has_disclosed_post_hoc": true,
  "analyses_included": [
    { "id": "ANL-0104", "state": "prereg_locked", "m": 1248, "repro_tier": "bit_identical" },
    { "id": "ANL-0102-A", "state": "amended_fork", "m": 1248, "disclosed_post_hoc": true }
  ],
  "model_cards_referenced": [
    { "rung_id": "r04_150m", "unique_params": 151996416, "val_iid_full_loss": 0.3485 }
  ],
  "artifact_count": 16,
  "bundle_sha256": "d40b91c7e3a1f02b99c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f901234567892a10"
}
```

---

## 16. Citation & Export Formats (`CITATION.cff` / BibTeX / Alt-Text Rules)

- **One-click BibTeX & `CITATION.cff`:** Auto-populates authors, version, release date, license (`CC-BY-4.0`), and repository/bundle hash so supplemental reviewers cite the exact sealed release.
- **Required Figure `alt_text` Template:** Auto-drafted and human-editable:
  `"Volcano plot of 1,248 phenotype-gene association tests in cohort gih-coh-2026.12 (N=1,420 families, k>=5). Thirty-eight signals survive Benjamini-Hochberg q<0.05, led by PKD1:renal_cyst (log2OR=+2.68, q=1.4e-8). Fourteen cells suppressed for anonymity."`
- **PDF Tagging:** Server-side vector PDF generator embeds `/Alt` dictionary strings and crisp outline fonts (no missing glyphs on Windows/macOS/Linux journal portals).

---

## 17. Figure Renderer Edge Cases & Typography Lint Rules

| Lint Rule | Threshold | Severity | UI Remediation |
| :--- | :--- | :-: | :--- |
| Minimum label font size | `< 5 pt` at target column width | Warning / Block | Auto-bumps to preset floor or widens to 2-col |
| Text bounding-box collision | IoU overlap `> 0.05` | Warning | `[Auto-Nudge Labels]` (simulated annealing solver) |
| Missing `k`-anonymity note | Suppressed count `> 0` without caption note | **Block** | Auto-appends caption disclosure sentence |
| Missing test denominator `m` | Hypothesis plot without `m` | **Block** | Pulls `m` directly from bound `recipe_sha256` |
| Unverified raw SVG script | `<script>` / external `href` | **Block** | Stripped by DOMPurify & server sanitizer |

---

## 18. Micro-Interactions & Print-Fidelity Testing

1. **Ruler Overlay:** Toggle `[Show mm Grid]` to display true `89 mm` / `183 mm` border rulers inside preview canvas (scaled by `CSS mm` CSS calibration note).
2. **Colorblind Preview Matrix:** Live CSS SVG color-matrix filter switches entire figure frame through `Normal`, `Protanopia`, `Deuteranopia`, and `Grayscale` instantly (`0ms` under reduced motion).
3. **Bundle Verification Dry-Run:** End-to-end test extracts generated `.tar.zst` into temp directory, verifies `sha256sum -c SHA256SUMS`, greps all text/SVG/CSV files for `[IND:`, emails, and `C:\Users\` paths (`0` matches required), and confirms `POST-HOC` label survives all renders.

---

## 19. Mobile / Tablet Behavior (`< 1024px`)

- Manuscript outline collapses into a sticky top section dropdown.
- Figures render cleanly at fluid `100%` width with `[Pinch/Zoom Preview]` modal for checking caption legibility.
- `[Build Bundle]` stays operable on mobile so PIs can seal & download review archives on the go once all desktop gates are green.

---

## 20. Detailed Component Props & Export Verification Contract

```ts
export interface ReportComposerProps {
  reportId: string;
  presetId: JournalPresetId;
  sections: Array<{ section_id: string; heading: string; word_count: number }>;
  pinnedFigures: PinnedFigure[];
  gateChecks: BundleGateCheck[];
  onPresetChange: (preset: JournalPresetId) => void;
  onRunGate: () => Promise<BundleGateCheck[]>;
  onOpenBundleBuilder: () => void;
}

export interface LiveTokenTooltipProps {
  token: LiveMetricToken;
  fullFloatValue: string;
  ciLabel: string | null;
  onJumpToSource: () => void;
  onDetachToStatic: () => void;
}

export interface FigureExportJobResponse {
  job_id: string;
  figure_id: string;
  format: ExportFormat;
  status: 'queued' | 'rendering' | 'ready' | 'failed';
  output_sha256: string | null;
  download_url: string | null;
  lint_warnings: string[];
}
```

### Post-Download Reviewer Verification Snippet (Shown in Success Toast & README)
```bash
# Verify every file in the GenInherit reproducibility bundle
tar --zstd -xf pkd1_penetrance_v1.2_bundle.tar.zst
cd pkd1_penetrance_v1.2
sha256sum -c SHA256SUMS
# Expected: 16/16 OK
```

### Additional Guardrail Details
- **Zero-Path Leak Scrubber:** Strips `C:\Users\*`, `/home/*`, `/Users/*`, internal RFC-1918 IPs, and env secrets before writing `ENVIRONMENT.yml` or `MANIFEST.json`.
- **Snapshot Immutability:** Once a bundle reaches `sealed` state, regenerating with revised prose increments report version (`v1.2 -> v1.3`) and allocates a brand-new `bundle_id` + `bundle_sha256` — prior submitted bundles remain downloadable forever for peer-review continuity.
- **Draft Watermark Spec:** Unsealed preview PDFs render subtle `7%`-opacity diagonal header `"DRAFT — NOT FOR SUBMISSION · UNSEALED HASH"` plus real DOM cover badge.
- **Co-Author Review Link:** Read-only expiring link allows external collaborators (no sandbox access!) to inspect figures, live-token provenance, and release-gate checklist safely.
