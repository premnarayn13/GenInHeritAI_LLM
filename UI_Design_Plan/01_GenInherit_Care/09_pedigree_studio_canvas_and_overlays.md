# 09 — Pedigree Studio Canvas & Overlays (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode; simplified read-only tree in Family mode)
> **Route**: `/care/families/:id/pedigree`
> **Scope**: Signature interactive NSGC-standard SVG/Canvas workspace featuring **4 live data overlays** (`Evidence`, `Probability`, `Insights`, `Hypothesis`), **Ghost node toggle**, locus/phenotype filters, embedded **Version Scrubber**, **Lasso group selection**, **2-person Relationship Path & Kinship Inspector**, **Focus Subpedigree** (max 24 nodes), zoom/pan/minimap, right person Context Drawer, full keyboard graph navigation, printable standard-nomenclature SVG/PNG export, and zero ambiguity between Unknown and Absent.
> **Ideology**: *"The pedigree is the clinical centerpiece—every shape follows international NSGC nomenclature, every overlay exposes honest uncertainty, and every node opens its proof in one click."*
> **Backend anchor**: `GET /v1/families/{id}/pedigree?version=&focus=`, `GET /v1/families/{id}/graph?center=&radius=2`, `GET /v1/families/{id}/graph/explain?src=&dst=`, `F019`, `F020`, `F025–F034`, `F050–F053`, `F091`.

---

## 1. Signature Screen Wireframe

```text
+---------------------------------------------------------------------------------------------------+
| OVERLAY: (●) Evidence  ( ) Probability  ( ) Insights  ( ) Hypothesis  | [Locus: LMNA ▾] [Pheno ▾] |
| [Version Scrubber:  v1 ──○──○──○──○──○──● v7 (Latest)]  [⬚ Ghosts: Show]  [Focus: All 14 ▾]      |
+--------------------------------------------------------------------+------------------------------+
|                                                                    | CONTEXT DRAWER · III-1       |
|   TOOLS  (floating glass pill, top-left of canvas)                 |------------------------------|
|   [↖ Select] [Lasso] [↗ Path] [⌖ Fit] [−] [100%] [+] [Export ▾]    | Male · Proband (*) · 14 yrs  |
|                                                                    | ● Verified present (Tier 1)  |
|                                                                    |   het  LMNA c.1621C>T        |
|           [I-1 ○]─────────(I-2 ◌)                                  |                              |
|               |             ///  (45° hatch = UNKNOWN!)            | ASSAY SCOPE (F021)           |
|        +------+------+------+                                      |   Panel, SNV/indel           |
|        |             |                                             |   [!] Excludes exon del/CNV  |
|     [II-1 ○]────(II-2 ◑)       [II-3 ◐]  (zigzag amber = conflict) |   Lab A · 2026-10-14 · v7    |
|        |         48% (34–63%)                                      |                              |
|        |         [█████░░░░]                                       | PHENOTYPE TIMELINE (F069)    |
|     [III-1 ●]*   (III-2 ⬚)  (dashed faded = ghost anecdote)        |   11y  Arrhythmia (HP:00116) |
|      proband                                                       |   14y  Dilated CMP           |
|                                                                    |                              |
|   +------------------------------------+    +------------------+   | POSTERIOR (if untested)      |
|   | LEGEND (collapsible)               |    | MINIMAP          |   |   N/A — direct genotype      |
|   | □ Male ○ Female ◊ Unk  * Proband   |    |  [o]---( )       |   |                              |
|   | ● Present  ○ Absent  ◌ Unknown     |    |    [■]--( )      |   | [Ask Copilot about III-1]    |
|   | ◐ Conflict ◑ Inferred ⬚ Ghost      |    +------------------+   | [Show provenance] [Focus]    |
|   +------------------------------------+                           +------------------------------+
+---------------------------------------------------------------------------------------------------+
```

### 1.1 Standard NSGC Symbol Geometry (Never Improvised!)

```text
   Male        Female      Unknown Sex     Deceased       Proband       Adopted      Identical Twins
  +----+        .--.           /\           +---/+         +----+       [ +----+ ]        / \
  |    |       /    \         /  \          |  / |         |    |       [ |    | ]       /---\
  |    |       \    /         \  /          | /  |       ↗ |    |       [ +----+ ]      □     □
  +----+        '--'           \/           +/---+         +----+
```

- **Stroke weights**: Resting `1.75px` (`#0F1B2D` for structure lines, `#1252B8` for verified genotypes), selected `2.75px` + soft `4px` halo `rgba(47,123,234,0.22)`.
- **Marriage / partnership lines**: Consanguineous loops (`F031`) render **double horizontal lines** (`===`) automatically—never single lines!
- **Generation labels**: Crisp muted mono Roman numerals pinned along left viewport margin (`I`, `II`, `III`, `IV`), tracking vertical pan smoothly.
- **Individual IDs**: Centered directly beneath symbol (`III-1`, `JetBrains Mono 11px 600`), age/vital tag in `10.5px` `#4A5A70`.

---

## 2. The Four Live Data Overlays (Switchable Instantly)

| Overlay | Keyboard | Node Encoding | Edge / Badge Encoding | Best Clinical Question |
| :--- | :-: | :--- | :--- | :--- |
| **1. Evidence** *(default)* | `1` | Epistemic fills verbatim: `●` solid `#1252B8`, `○` hollow white + `#1252B8`, `◌` dotted + **45° `#7C92B0` hatch**, `◐` split + **zigzag amber**, `⬚` dashed faded ghost. | Shows assay tier badge (`T1`/`T2`) micro-pill on hover; conflicts get subtle amber ring. | *"Who is actually tested vs never tested?"* |
| **2. Probability** | `2` | Tested nodes keep crisp `●`/`○`. Untested nodes switch to **vertical gradient `#2F7BEA -> #EBF3FF`** scaled by posterior `0–1`, with inline mini **probability bar** + CI caption (`48% [34–63%]`). | Highlights obligate carriers (`F052`) with thick `#1252B8` dashed halo + `"Obligate"` micro-label. | *"Who is most likely to carry this variant?"* |
| **3. Insights** | `3` | Dims unrelated nodes to `38%` opacity; highlights nodes participating in active `P01–P16` detector(s). | Draws crisp curved highlight arcs for **skipped generations**, **male-to-male checks**, **consanguinity loops**, and **discordance pairs**. | *"Where are the detected inheritance patterns?"* |
| **4. Hypothesis** | `4` | Switches to competing-mode dropdown (`XL Recessive`, `AD de novo`, `AR`, etc.). Marks **supporting** nodes (`●` `#1252B8`), **compatible/neutral** (`#7C92B0`), and **falsifying** nodes (`!` `#DC2626` zigzag border). | Explains exact rule break on hover (*"Breaks male-to-male exclusion"*). | *"Why did the lattice strain or rule out this mode?"* |

> **Critical Unknown Rule across ALL 4 overlays**: An untested individual with **no posterior** (or when toggling `Evidence` / `Insights`) is **always** filled with `url(#epistemic-hatch-unknown)`—never plain white!

---

## 3. Specialized Canvas Tools & Interactions

### 3.1 Ghost Nodes Toggle (`[⬚ Ghosts: Show | Hide]`)
- `F019` (`list_ghost_nodes`) identifies relatives supported only by unverified pedigree anecdotes.
- **Show** (default): Renders dashed outline (`stroke-dasharray: 4 3`), `55%` opacity, small `anecdote` badge in tooltip.
- **Hide**: Smoothly fades out ghost nodes and re-centers layout *without* modifying the immutable ledger. Note displays: `"2 ghost nodes hidden — display only."`

### 3.2 Two-Person Relationship Path & Kinship Inspector (`[↗ Path]`)
1. Clinician clicks **`Path`** tool (or `Shift+Click` two nodes, e.g., `I-2` and `III-1`).
2. Canvas dims unrelated nodes, draws crisp glowing `#2F7BEA` shortest path connecting both individuals through common ancestors (calling `GET /v1/families/{id}/graph/explain?src=&dst=`).
3. Floating glass card displays:
   - Relationship label: **`Maternal grandmother → grandson` (2nd degree)**
   - Kinship coefficient `φ = 0.1250` (`F027 compute_kinship_matrix`)
   - Inbreeding note if multiple loops exist (`F028`, `F031`).

### 3.3 Lasso Select for Group Reasoning (`[Lasso]`)
- Drag freehand blue translucent selection rectangle/loop (`rgba(47,123,234,0.12)` fill, `#2F7BEA` dashed stroke) around a nuclear branch (e.g., `II-1`, `II-2`, `III-1`, `III-2`).
- Floating toolbar pops right below selection:
  - `Selected: 4 relatives` | **`[Ask Case Copilot about these 4]`** (inserts `@II-1 @II-2 @III-1 @III-2` chips straight into composer!) | **`[Focus subpedigree]`** | **`[Clear]`**.

### 3.4 Focus Subpedigree (Large Families — Max 24 Nodes)
- Calls `GET /v1/families/{id}/pedigree?focus={member_id}` (`F034 extract_local_subpedigree`, hard cap `24` nodes).
- For families `> 24` members, automatically displays slim banner: *"Showing local 24-node subpedigree centered on III-1. [Expand branch] or [Switch center node]."* Keeps canvas crisp and legible!

### 3.5 Pan, Zoom, Minimap & Export
- **Zoom**: `25%` to `300%` (`wheel` with `Ctrl`/`pinch`, or `+`/`−`/`Fit`). Dot-grid auto-fades below `65%` zoom.
- **Minimap**: Bottom-right `140×96px` glass card showing viewport rectangle; drag rectangle to pan effortlessly across wide generations.
- **Export (`[Export ▾]`)**:
  - **SVG (Vector, NSGC print-standard)** — embeds legend, `v7` version stamp, `SYNTHETIC DATA` watermark, and **SVG hatch patterns** intact!
  - **PNG (300 DPI)** — white crisp background, ready for clinic slide deck or EHR attachment.
  - **Add snapshot to report** — appends current overlay directly into Reports Composer (`/care/families/:id/reports`).

---

## 4. Exact CSS / Tailwind Specs

```css
.studio-shell {
  display: grid;
  grid-template-rows: auto 1fr;
  grid-template-columns: minmax(0, 1fr) 360px;
  height: calc(100dvh - var(--topbar-h));
  overflow: hidden;
}
.studio-toolbar {
  grid-column: 1 / -1;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 8px 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--line);
  z-index: 20;
}
.overlay-segmented {
  display: inline-flex;
  background: var(--brand-50);
  border: 1px solid var(--line);
  border-radius: var(--radius-ctrl);
  padding: 2px;
  gap: 2px;
}
.overlay-seg-btn {
  height: 28px;
  padding: 0 11px;
  border-radius: 6px;
  font-size: 12.5px;
  font-weight: 500;
  color: var(--ink-600);
  cursor: pointer;
  transition: background-color var(--dur-fast) var(--ease-clinical),
              color var(--dur-fast) var(--ease-clinical);
}
.overlay-seg-btn[aria-pressed="true"] {
  background: var(--surface);
  color: var(--brand-900);
  font-weight: 600;
  box-shadow: 0 1px 2px rgba(10, 42, 94, 0.08);
}
.studio-canvas-viewport {
  position: relative;
  overflow: hidden;
  background-color: var(--brand-50);
  background-image: radial-gradient(rgba(18, 82, 184, 0.11) 1px, transparent 1px);
  background-size: 20px 20px;
  cursor: grab;
  user-select: none;
}
.studio-canvas-viewport:active { cursor: grabbing; }
.studio-floating-pill {
  position: absolute;
  top: 12px;
  inset-inline-start: 12px;
  display: inline-flex;
  align-items: center;
  gap: 2px;
  padding: 4px;
  border-radius: var(--radius-ctrl);
  background: var(--glass-bg);
  backdrop-filter: var(--glass-blur-chrome);
  border: 1px solid var(--glass-border);
  box-shadow: var(--shadow-popover);
}
.ped-node-selected {
  filter: drop-shadow(0 0 0 rgba(0, 0, 0, 0));
  outline: none;
}
.ped-node-selected .ped-shape-halo {
  stroke: var(--brand-500);
  stroke-width: 3px;
  stroke-opacity: 0.45;
}
.ped-node-ghost {
  opacity: 0.58;
  stroke-dasharray: 4 3;
}
.ped-edge-consang {
  stroke: var(--ink-900);
  stroke-width: 1.5px;
}
.ped-edge-path-highlight {
  stroke: var(--brand-500);
  stroke-width: 3.2px;
  stroke-linecap: round;
}
.studio-legend-card {
  position: absolute;
  bottom: 12px;
  inset-inline-start: 12px;
  padding: 10px 12px;
  max-width: 320px;
  font-size: 11.5px;
  background: var(--glass-bg-strong);
  backdrop-filter: var(--glass-blur-chrome);
  border: 1px solid var(--line);
  border-radius: var(--radius-ctrl);
}
.studio-minimap {
  position: absolute;
  bottom: 12px;
  inset-inline-end: 12px;
  width: 148px;
  height: 98px;
  background: var(--glass-bg-strong);
  border: 1px solid var(--line);
  border-radius: var(--radius-ctrl);
  overflow: hidden;
}
```

---

## 5. TypeScript Prop & Data Contracts

```ts
export type PedigreeOverlay = 'evidence' | 'probability' | 'insights' | 'hypothesis';
export type PedigreeTool = 'select' | 'lasso' | 'path' | 'pan';

export interface PedigreeNodeSpec {
  id: string;                          // e.g. 'ind_iii_1'
  label: string;                       // e.g. 'III-1'
  generation: number;                  // 1-based Roman numeral
  sex: 'male' | 'female' | 'unknown';
  x: number;
  y: number;
  is_proband: boolean;
  is_deceased: boolean;
  is_adopted?: boolean;
  is_twin_mz_group?: string;
  is_ghost: boolean;                   // F019 unverified anecdote
  epistemic_state: EpistemicState;
  affected_status: 'affected' | 'unaffected' | 'unknown' | 'carrier';
  age_years?: number;
  genotype_summary?: string;           // e.g. 'het c.1621C>T'
  assay_scope?: string;
  posterior?: { point: number; lower: number; upper: number; is_obligate?: boolean };
  insight_badges?: string[];           // e.g. ['P02', 'P13']
  hypothesis_role?: Record<string, 'supporting' | 'compatible' | 'falsifying' | 'neutral'>;
}

export interface PedigreeEdgeSpec {
  id: string;
  kind: 'parent_child' | 'partnership' | 'consanguineous' | 'twin_mz' | 'twin_dz';
  from: string;
  to: string;
  highlight_tags?: string[];           // Detector codes e.g. ['P02']
}

export interface PedigreeSpecPayload {
  family_id: string;
  version: number;
  focus_center_id: string | null;
  total_family_size: number;
  is_truncated_subpedigree: boolean;   // True if > 24 nodes trimmed by F034
  nodes: PedigreeNodeSpec[];
  edges: PedigreeEdgeSpec[];
  available_loci: string[];
  available_phenotypes: Array<{ hpo_id: string; label: string }>;
}

export interface RelationshipPathResult {
  src_id: string;
  dst_id: string;
  relationship_label: string;          // e.g. 'Maternal grandmother -> grandson'
  degree: number;
  kinship_phi: number;                 // F027
  inbreeding_note?: string;            // F028 / F031
  path_node_ids: string[];
  path_edge_ids: string[];
}

export interface PedigreeStudioProps {
  spec: PedigreeSpecPayload;
  overlay: PedigreeOverlay;
  activeHypothesisId?: string;
  activeInsightCode?: string;
  showGhosts: boolean;
  selectedNodeIds: string[];
  tool: PedigreeTool;
  pathResult?: RelationshipPathResult | null;
  onOverlayChange: (o: PedigreeOverlay) => void;
  onSelectNodes: (ids: string[]) => void;
  onToggleGhosts: (show: boolean) => void;
  onScrubVersion: (version: number) => void;
  onAskAboutSelection: (labels: string[]) => void;
  onExport: (format: 'svg' | 'png') => void;
}
```

---

## 6. Interaction Flows & Family Mode Variant

### 6.1 Switching Overlays Live
- Pressing `1` / `2` / `3` / `4` transitions fills and micro-badges cleanly in `160ms` without moving node coordinates (`layout` stays rock-steady so spatial memory is never broken!).

### 6.2 Family Mode Read-Only Simplified Tree
When rendered for invited `PATIENT_MEDIATED` members:
- Hides toolbar overlays, `Probability`, `Insights`, `Hypothesis`, `Lasso`, `Path`, `Version Scrubber`, and `F-number` inspector.
- Replaces IDs (`III-1`) with clinician-released first names/relations (*"You"*, *"Mom"*, *"Uncle"*) and `Unknown` with **"Not tested yet"**.
- Tap any person for a warm bottom sheet explaining only clinician-released text.

---

## 7. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Visual Behaviour |
| :--- | :--- |
| **Empty Family (`0` nodes)** | Centered dashed frame on dot-grid: *"No pedigree structure yet. Upload a PED, JSON, or FHIR FamilyMemberHistory file to draw the tree."* `[Start ingestion]`. |
| **Loading (`GET /pedigree`)** | Crisp wireframe skeleton of 3 connected rounded generations shimmering gently on dot-grid (`CLS = 0`). |
| **Integrity Violation (`R1–R9`)** | Draws offending nodes/edges with `#DC2626` warning dashed ring + top slim red-soft banner (*"Pedigree integrity warning: child II-1 older than parent I-1 (R4). Layout best-effort — fix via ingestion."*) |
| **API Error (`502 E_TIER1`)** | Safe RFC 9457 panel with `request_id`, `Retry`, and fallback **`View tabular Ledger`** button. |
| **Offline** | Cached `PedigreeSpec` stays fully interactive (pan, zoom, overlay toggle, local SVG export!). Live path/scrubber fetches show `"Offline"`. |
| **Reduced Motion** | Instant zoom snaps, zero edge dash animation, instant overlay swap, static highlight on `P02` focus. |

---

## 8. Keyboard Shortcuts (Graph-Aware Navigation!)

| Shortcut | Action |
| :--- | :--- |
| `1` / `2` / `3` / `4` | Switch overlay: Evidence / Probability / Insights / Hypothesis |
| `ArrowUp` / `ArrowDown` | Move focus to **parent** / **child** generation relative |
| `ArrowLeft` / `ArrowRight` | Move focus to **sibling** / **partner** in same generation |
| `Enter` / `Space` | Open/focus selected person's Context Drawer |
| `Shift+Click` (or `K` on 2nd node) | Compute Relationship Path & Kinship `φ` |
| `G` | Toggle Ghost nodes (`Show` / `Hide`) |
| `+` / `−` / `0` | Zoom in / Zoom out / Fit whole pedigree |
| `L` | Toggle Lasso selection tool |
| `E` | Open Export SVG / PNG menu |
| `Escape` | Clear lasso / path highlight / close drawer |

---

## 9. WCAG 2.2 AA Rules

- **Non-visual pedigree twin**: Hidden accessible summary (`role="region" aria-label="Pedigree structure"`) plus a one-click **`Table view`** tab inside the Legend/Export menu listing every person, parents, generation, sex, epistemic state, and variant cleanly for screen readers and keyboard users.
- **Roving tabindex**: Each pedigree `<g role="button" aria-label="III-1, male proband, verified present, LMNA c.1621C>T">` participates in arrow-key graph navigation with visible `#2F7BEA` focus halo (`>= 3:1` non-text contrast).
- **Color + Shape + Pattern**: Unknown always carries diagonal hatch + dotted ring; Conflict always carries split amber + zigzag ring; Consanguinity always carries double line `===`.
- **Zoom independence**: Browser `200%` zoom never traps the Context Drawer over the canvas—below `1024px`, drawer collapses gracefully into a toggleable slide-over sheet.

---

## 10. Backend API & Function Mappings

| Studio Feature | Exact Endpoint | Mapped F-Numbers |
| :--- | :--- | :--- |
| Layout & `PedigreeSpec` | `GET /v1/families/{id}/pedigree?version=&focus=` | `F025`, `F026`, `F030` (`generation_layout`), `F091` |
| Focus subpedigree (≤ 24) | `GET /v1/families/{id}/pedigree?focus={member}` | `F034` (`extract_local_subpedigree`) |
| Ghost nodes toggle | `PedigreeSpec.nodes[].is_ghost` | `F019` (`list_ghost_nodes`) |
| Consanguinity double lines & twins | `PedigreeSpec.edges[]` | `F031` (`detect_consanguinity_loops`), `F033` |
| Relationship path & kinship `φ` | `GET /v1/families/{id}/graph/explain?src=&dst=` | `F027`, `F028`, `F029` (`relationship_path_finder`) |
| Probability overlay | Ledger / latest run posteriors | `F051` (`genotype_peeling`), `F052`, `F053` |
| Insights overlay arcs | `GET /v1/families/{id}/insights` | `P01–P16` detectors |
| Hypothesis overlay coloring | Latest lattice output | `F050` (`moi_falsification_lattice`) |
| Selected person drawer | `GET /v1/families/{id}/ledger` | `F014`, `F016`, `F020`, `F021`, `F069` |

---

## 11. Anti-Patterns to Avoid

1. **NO shifting node coordinates when toggling overlays**: Breaks clinicians' spatial memory of the family tree.
2. **NO drawing Unknown nodes as solid empty circles**: Violates the locked epistemic law and mimics `Verified absent`.
3. **NO auto-hiding Ghost nodes silently**: Default them `Show` (faded dashed) and show an explicit notice when hidden.
4. **NO unconstrained 120-node spaghetti canvases**: Always offer `F034` Focus Subpedigree (max 24 nodes) for large extended kindreds.
5. **NO single-line consanguineous unions**: NSGC mandates **double horizontal lines** (`===`) whenever partners share an ancestor.
6. **NO mouse-only canvas**: Arrow-key relative traversal (`↑` parent, `↓` child, `←/→` sibling/partner) and tabular alternative are mandatory.
7. **NO dropping hatch patterns on SVG/PNG export**: Printouts and slides must preserve monochrome-readable Unknown hatching!
8. **NO deleting or editing nodes directly on the canvas**: Ledger is immutable—edits go exclusively through Ingestion -> Validation -> Diff -> Commit (`vN+1`).
9. **NO floating tooltips obstructing adjacent relatives**: Position node tooltips strictly opposite the nearest viewport edge with `180ms` hover intent.
10. **NO leaking `III-1` technical codes, posteriors, or `F050` falsifiers into Family mode**: Family mode renders plain names/relations and clinician-released prose only.

---

## 12. Sample `GET /v1/families/{id}/pedigree` JSON & Table Twin

### 12.1 Minimal `PedigreeSpec` Payload Snippet

```json
{
  "family_id": "fam_042",
  "version": 7,
  "focus_center_id": null,
  "total_family_size": 14,
  "is_truncated_subpedigree": false,
  "available_loci": ["LMNA", "TTN"],
  "available_phenotypes": [{ "hpo_id": "HP:0001638", "label": "Cardiomyopathy" }],
  "nodes": [
    {
      "id": "ind_iii_1",
      "label": "III-1",
      "generation": 3,
      "sex": "male",
      "x": 240,
      "y": 320,
      "is_proband": true,
      "is_deceased": false,
      "is_ghost": false,
      "epistemic_state": "verified_present",
      "affected_status": "affected",
      "age_years": 14,
      "genotype_summary": "het LMNA c.1621C>T",
      "assay_scope": "Panel, SNV/indel (excludes exon del/CNV)"
    },
    {
      "id": "ind_i_2",
      "label": "I-2",
      "generation": 1,
      "sex": "female",
      "x": 360,
      "y": 80,
      "is_proband": false,
      "is_deceased": false,
      "is_ghost": false,
      "epistemic_state": "unknown",
      "affected_status": "unknown",
      "posterior": { "point": 0.48, "lower": 0.34, "upper": 0.63 }
    }
  ],
  "edges": [
    { "id": "e_1", "kind": "partnership", "from": "ind_i_1", "to": "ind_i_2" },
    { "id": "e_2", "kind": "parent_child", "from": "ind_i_2", "to": "ind_ii_2", "highlight_tags": ["P02"] }
  ]
}
```

### 12.2 Accessible Table Twin (Shown via `Table view` Toggle)

| Member | Gen | Sex | Epistemic State | Affected | Variant / Assay | Posterior (if untested) | Ghost? |
| :--- | :-: | :--- | :--- | :--- | :--- | :--- | :-: |
| `I-1` | I | Male | `○ Verified absent` | Unaffected | Sanger site-only | — | No |
| `I-2` | I | Female | `◌ Unknown (hatched)` | Unknown | Not tested | `48% (34–63%)` | No |
| `II-2` | II | Female | `◐ Conflicting` | Unaffected | Lab A vs Lab B | `96% obligate (XL)` | No |
| `III-1*` | III | Male | `● Verified present` | Affected | `LMNA c.1621C>T` | — | No |
| `III-2` | III | Female | `⬚ Ghost (anecdote)` | Unknown | Unverified report | — | Yes |

---

## 13. Print Export Spec & Production QA Checklist

### 13.1 Standard-Nomenclature SVG/PNG Export Rules
- Pure `#FFFFFF` background, zero dot-grid, `1pt` crisp `#0F1B2D` structural connectors.
- Embeds mandatory **Legend Strip** inside footer margin: NSGC sex symbols + all 6 epistemic glyphs (with explicit `<pattern>` definitions embedded inline so Illustrator, Chrome, and PDF viewers render diagonal Unknown hatching verbatim!).
- Header stamps: `Family: F-042 · Ledger v7 · Overlay: Evidence · Locus: LMNA · SYNTHETIC DATA` (zero PHI name unless dedicated EHR export mode is configured).
- Optional subtle diagonal watermark `"SYNTHETIC DATA — RESEARCH USE ONLY"` at `4%` opacity when `synthetic_only === true`.

### 13.2 Production QA / Acceptance Checklist
- [ ] Verify toggling `Evidence` -> `Probability` -> `Insights` -> `Hypothesis` (`1`–`4`) never shifts node `(x, y)` coordinates by even `1px`.
- [ ] Verify `Unknown` nodes render diagonal `#7C92B0` SVG hatch in **both** interactive viewport **and** exported PNG/SVG printouts.
- [ ] Verify consanguineous loops (`F031`) render unmistakable double horizontal lines (`===`).
- [ ] Verify Lasso selection of 4 nodes inserts `@II-1 @II-2 @III-1 @III-2` mention chips directly into `ChipComposer`.
- [ ] Verify `Path` tool computes kinship `φ` via `GET /v1/families/{id}/graph/explain` and highlights exact common-ancestor connecting path.
- [ ] Verify families `> 24` members automatically offer `F034` Focus Subpedigree banner with expand/re-center options.
- [ ] Verify arrow-key navigation traverses parent (`↑`), child (`↓`), and sibling/partner (`←/→`) cleanly with visible focus ring.
- [ ] Verify Ghost toggle (`G`) fades dashed nodes out smoothly and shows `"2 ghost nodes hidden — display only"` pill without altering ledger data.
- [ ] Verify Family mode omits `Probability`, `Insights`, `Hypothesis`, `Path`, `Lasso`, and `Version Scrubber`, renaming `Unknown` to `"Not tested yet"`.

