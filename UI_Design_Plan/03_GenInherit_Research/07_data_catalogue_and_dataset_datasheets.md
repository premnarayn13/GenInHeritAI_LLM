# 07 — Data Catalogue and Dataset Datasheets

```text
====================================================================================================
 DOCUMENT  : 07_data_catalogue_and_dataset_datasheets.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTES    : /research/catalogue  |  /research/catalogue/:datasetId
 DENSITY   : Compact default (14px base, 28-32px datasheet attribute tables, crisp hairlines)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Purpose & Datasheet Philosophy

Before building a cohort or fitting a model, researchers must inspect **what a dataset actually is, how it was assembled, who is missing from it, under what licence it may be used, and what questions it CANNOT legitimately answer**. Inspired by *Datasheets for Datasets* (Gebru et al.), `/research/catalogue` renders every synthetic and consented de-identified cohort as a richly structured, versioned datasheet—with **zero individual records ever browsable**.

---

## 2. Wireframes

### 2.1 Catalogue Directory View (`/research/catalogue`)

```text
+--------------------------------------------------------------------------------------------------+
| DATA CATALOGUE                                 [Filter: All v] [Search datasets...]  [Compare 2] |
| Authorized datasets scoped to your role (RESEARCHER). Small counts <5 are masked everywhere.     |
+--------------------------------------------------------------------------------------------------+
| FILTER CHIPS: [All (4)]  [Synthetic (3)]  [Consented De-ID (1)]  [CC-BY-4.0]  [Pending Access]   |
+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
| +-------------------------------------------+  +-----------------------------------------------+ |
| | syn_cohort_v4.2             [SYNTHETIC]   |  | syn_trio_bench_v2.0             [SYNTHETIC]   | |
| | Multi-generation Mendelian benchmark      |  | Public-style trio & de novo edge cases        | |
| | ----------------------------------------- |  | --------------------------------------------- | |
| | Records : 4,200 pooled | 610 families     |  | Records : 1,240 pooled | 380 families         | |
| | Span    : 2022–2026    | k>=5 enforced    |  | Span    : 2024–2026    | k>=5 enforced        | |
| | Licence : [CC-BY-4.0]  | Hash: 44fe10c2   |  | Licence : [CC-BY-4.0]  | Hash: 8a12bc99       | |
| | Bias    : [!] Uniform synthetic priors    |  | Bias    : [!] Trio-only (no 3+ gen loops)     | |
| | [●] Fitness: Cohort, penetrance, R-bench  |  | [●] Fitness: De novo, Mendelian checks        | |
| |                                           |  |                                               | |
| | [Open Datasheet]  [Build Cohort ->]       |  | [Open Datasheet]  [Build Cohort ->]           | |
| +-------------------------------------------+  +-----------------------------------------------+ |
|                                                                                                  |
| +-------------------------------------------+  +-----------------------------------------------+ |
| | deid_consort_cardio_v1.3   [CONSENTED]    |  | lit_curated_v2.1                [PUBLIC LIT]  | |
| | De-identified cardiomyopathy registry     |  | Literature-curated pedigree summaries         | |
| | ----------------------------------------- |  | --------------------------------------------- | |
| | Records : 2,860 pooled | 412 families     |  | Records : 1,920 pooled | 298 publications     | |
| | Span    : 2018–2025    | k>=5 + DUO gate  |  | Span    : 2005–2026    | CC-BY-NC-4.0         | |
| | Licence : [DUO:0000007] Disease-specific  |  | Licence : [CC-BY-NC-4.0] Non-commercial       | |
| | Access  : [Lock] Request approval needed  |  | Access  : [●] Authorized                      | |
| | [!] Ascertainment bias: tertiary clinics  |  | [!] Pop. bias: 68% EUR, <5% AFR/EAS           | |
| |                                           |  |                                               | |
| | [View Metadata]  [Request Access ->]      |  | [Open Datasheet]  [Inspect Knowledge ->]      | |
| +-------------------------------------------+  +-----------------------------------------------+ |
+--------------------------------------------------------------------------------------------------+
```

### 2.2 Dataset Datasheet Detail View (`/research/catalogue/:datasetId`)

```text
+--------------------------------------------------------------------------------------------------+
| <- Data Catalogue  /  syn_cohort_v4.2               [SYNTHETIC]  [CC-BY-4.0]  [Build Cohort ->]  |
| Multi-generation Mendelian & complex inheritance synthetic benchmark   |  sha256:44fe10c2… [Copy]|
+--------------------------------------------------------------------------------------------------+
| TABS: [Overview & Metrics]  [Composition & Bias]  [Fitness-for-Use]  [Licence]  [Versions (4)]   |
+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
| 1. SUMMARY METRICS (pooled, k>=5 enforced)                                                       |
| +-----------------+ +-----------------+ +------------------+ +--------------------------------+  |
| | POOLED RECORDS  | | FAMILIES        | | GENERATIONS      | | EPISTEMIC MIX                  |  |
| | 4,200           | | 610             | | 1 to 5 (med 3)   | | ● 62% | ○ 21% | ◌ 14% | ◐ 3%   |  |
| | 0 cells <5      | | Avg 6.9 / fam   | | 100% synthetic   | | Hatched unknown clearly marked |  |
| +-----------------+ +-----------------+ +------------------+ +--------------------------------+  |
|                                                                                                  |
| 2. ANCESTRY & SEX COMPOSITION (ChartFrame — Toggle Data Table / Export SVG/CSV)                  |
| +------------------------------------------------------------+ +-------------------------------+ |
| | Ancestry Proxy (self-reported / simulated)                 | | Sex Assigned at Birth         | |
| | EUR  [█████████████████████] 42.1%  (n=1,768)              | | Female [██████████████] 51.4% | |
| | SAS  [████████████]          23.8%  (n=1,000)              | | Male   [█████████████]  48.2% | |
| | EAS  [████████]              15.4%  (n=647)                | | Inter. [///] <5  (Suppr.)     | |
| | AFR  [██████]                12.9%  (n=542)                | | Unk    [:::] <5* (Comp.)      | |
| | AMR  [███]                    5.6%  (n=235)                | +-------------------------------+ |
| | OCE  [///] <5  (Suppr.)       —     [SuppressionBadge]     |                                   |
| +------------------------------------------------------------+                                   |
|                                                                                                  |
| 3. FITNESS-FOR-USE CHECKLIST (What this dataset CAN and CANNOT answer)                           |
| +----------------------------------------------------+ +---------------------------------------+ |
| | [●] APPROPRIATE / SUPPORTED QUESTIONS              | | [✕] UNSUPPORTED / DO NOT USE FOR      | |
| | ✓ Pedigree inheritance-mode classification bench   | | ✕ Clinical diagnosis or treatment     | |
| | ✓ Penetrance & censoring curve stress tests        | | ✕ Real-world population prevalence    | |
| | ✓ k-anonymity & differencing defense validation    | | ✕ Ancestry-specific GWAS effect sizes | |
| | ✓ Missing-data (◌ Unknown) reasoning calibration   | | ✕ Estimating lab false-positive rates | |
| +----------------------------------------------------+ +---------------------------------------+ |
|                                                                                                  |
| 4. KNOWN LIMITATIONS, PROVENANCE & ATTRIBUTION                                                   |
|  - Synthetic simulator: Phase-1 Data Engine v1.2 (seed=2026, zero human PHI).                    |
|  - Snapshot pins: ClinVar 2026.08 | gnomAD v4.1 | HPO v24.                                       |
|  - Known gap: Somatic mosaicism & structural rearrangements under-represented (<2% simulated).   |
|  - Citation: [Copy BibTeX]  [Copy Plain Text]  [Download Datasheet JSON]                         |
+--------------------------------------------------------------------------------------------------+
```

### 2.3 Version History Tab (`Versions (4)`)

```text
+--------------------------------------------------------------------------------------------------+
| VERSION   RELEASED     STATUS      RECORDS   DELTA VS PRIOR           HASH      ACTIONS          |
| ------------------------------------------------------------------------------------------------ |
| v4.2      2026-11-12   ● Current   4,200     +120 fam, ClinVar 26.08  44fe10c2  [Pin] [Diff]     |
| v4.1      2026-08-04   ○ Archived  4,080     +60 fam, HPO v24         91bc04d1  [Pin] [Diff]     |
| v4.0      2026-05-19   ○ Archived  3,660     Schema v2 (assay scope)  33de88a0  [Pin] [Diff]     |
| v3.2      2026-01-22   ◌ Legacy    3,210     Initial synthetic seed   0a9f55e2  [Pin] [View]     |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Visual & Styling Rules

| Element | CSS / Tailwind Spec |
| :--- | :--- |
| Catalogue grid | `grid grid-cols-1 xl:grid-cols-2 gap-4` |
| Dataset card | `bg-surface border border-line hover:border-[#A5B4FC] rounded-[10px] p-4 flex flex-col gap-3` |
| `SYNTHETIC` badge | `bg-portal-soft text-portal-accent border border-[#A5B4FC] text-[11px] font-semibold px-2 py-0.5 rounded-full` |
| `CONSENTED` badge | `bg-[#F0FDFA] text-[#0F5E57] border border-[#99F6E4] text-[11px] font-semibold px-2 py-0.5 rounded-full` |
| Licence / DUO pill | `bg-brand-50 text-ink-600 border border-line font-mono text-[11px] px-2 py-0.5 rounded` |
| Fitness Supported card | `bg-[#F0FDFA] border border-[#99F6E4] rounded-[8px] p-3.5 text-[#0F5E57]` |
| Fitness Unsupported card | `bg-[#FEF2F2] border border-[#FECACA] rounded-[8px] p-3.5 text-[#991B1B]` |
| Version `Current` row | Left border `3px solid #2D3A8C`, subtle `#EEF0FC` tint |

---

## 4. TypeScript Data & Prop Contracts

```ts
export type DatasetKind = "SYNTHETIC" | "CONSENTED_DEIDENTIFIED" | "PUBLIC_LITERATURE";
export type AccessStatus = "AUTHORIZED" | "REQUEST_REQUIRED" | "PENDING_APPROVAL" | "DENIED";

export interface CompositionBin {
  label: string;
  countDisplay: string;         // "1,768" or "<5"
  pct: number | null;           // null when suppressed
  suppressed: boolean;
  complementary: boolean;
}

export interface FitnessChecklistItem {
  id: string;
  statement: string;
  rationale: string;
  category: "methodology" | "clinical" | "population" | "privacy";
}

export interface DatasetVersionSummary {
  version: string;
  releasedAtUtc: string;
  status: "CURRENT" | "ARCHIVED" | "LEGACY";
  recordCountDisplay: string;
  deltaSummary: string;
  sha256Hash: string;
  snapshots: Array<{ source: string; snapshotId: string }>;
}

export interface DatasetDatasheet {
  id: string;
  name: string;
  tagline: string;
  description: string;
  kind: DatasetKind;
  accessStatus: AccessStatus;
  activeVersion: string;
  timeSpan: string;             // e.g. "2022–2026"
  pooledRecordCount: string;    // "4,200" or "<5"
  familyCountDisplay: string;   // "610" or "<5"
  generationsRange: string;     // "1 to 5 (med 3)"
  minCellK: number;             // Always >= 5
  licenceCode: string;          // "CC-BY-4.0" | "DUO:0000007"
  licenceSummary: string;
  attributionBibtex: string;
  commercialUseAllowed: boolean;
  sha256Hash: string;
  biasHeadline: string;
  knownLimitations: string[];
  ancestryComposition: CompositionBin[];
  sexComposition: CompositionBin[];
  epistemicMix: Array<{
    state: "VERIFIED_PRESENT" | "VERIFIED_ABSENT" | "UNKNOWN" | "CONFLICTING";
    countDisplay: string;
    pct: number | null;
    suppressed: boolean;
  }>;
  supportedQuestions: FitnessChecklistItem[];
  unsupportedQuestions: FitnessChecklistItem[];
  versions: DatasetVersionSummary[];
  usedInAnalysesCount: number;
}
```

---

## 5. Interaction Flows

### 5.1 Comparing Two Datasets Side-by-Side (`[Compare 2]`)
1. Researcher checks compare toggle on up to 2 dataset cards (e.g. `syn_cohort_v4.2` vs `lit_curated_v2.1`).
2. Slim sticky action bar slides up at bottom: `"2 selected: syn_cohort_v4.2 · lit_curated_v2.1 — [Compare Datasheets]"`.
3. Opens side-by-side modal comparing size, ancestry mix, missingness (`◌ Unknown`), licence compatibility (flags Amber warning if combining `CC-BY-4.0` with `CC-BY-NC-4.0` or `DUO`), and snapshot skew.

### 5.2 Requesting Access to a Consented De-Identified Dataset
1. Clicking `[Request Access ->]` on a `REQUEST_REQUIRED` card opens a compact modal (links cleanly to `/research/access`):
   - Fields: Institutional affiliation, Intended research question (checked against `DUO` code!), Expected output type (aggregate/publication), Confirmation of Privacy Pledge v2026.1.
   - Submits `POST /research/access-requests` (NEW).
   - Card badge updates immediately to `[⏳ Pending Approval]`.

### 5.3 Pinning an Older Version
- Inside `Versions (4)` tab, clicking `[Pin]` on `v4.1` updates the shell's Version Bar (`?dv=v4.1`) and routes seamlessly back into Cohort Builder or Explore Studio pinned to `v4.1`.

### 5.4 Exporting Attribution & BibTeX
- `[Copy BibTeX]` copies a clean citation including dataset ID, exact version, release date, licence code, and SHA-256 hash prefix.
- `[Download Datasheet JSON]` downloads a machine-readable datasheet (structured metadata + suppressed `k>=5` marginals only; zero row-level data).

---

## 6. States: Empty, Loading, Error, Offline, Reduced Motion

| State | Behavior |
| :--- | :--- |
| **Empty (Search yields 0)** | `"No datasets match 'brca9'. Note: individual records and patient names are never indexed."` + `[Clear filters]`. |
| **Empty (No Authorized Consented Sets)** | Consented metadata cards still show if discoverable; action switches to `[Request Access ->]` without leaking cohort distributions beyond allowed summary. |
| **Loading** | 4 card skeletons with exact title/metadata/CTA proportions; datasheet view renders 4 KPI skeletons + ChartFrame skeleton. |
| **Error** | Inline banner with `ErrorCode` (`E_CATALOGUE_TIMEOUT`), `request_id`, and `[Retry]`. |
| **Offline** | Previously opened datasheets render read-only from cache (`[Offline cache]`); `[Request Access]` and `[Compare versions]` diff calls disable. |
| **Reduced Motion** | Tab indicator, drawers, and compare bar transition immediately (`0ms`). |

---

## 7. Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `/` | Focus dataset search box on `/research/catalogue` |
| `1` – `5` | Switch datasheet tabs (`Overview`, `Composition`, `Fitness`, `Licence`, `Versions`) |
| `C` | Copy dataset SHA-256 hash |
| `Esc` | Close Compare modal or Access Request modal |

---

## 8. WCAG 2.2 AA Accessibility Rules
- Every ancestry/sex horizontal bar chart mounts inside a `ChartFrame` with synchronized accessible `<table>` toggle and `<5` `SuppressionBadge` cells.
- Fitness checklist uses explicit `[●]` / `[✕]` icons and semantic `<h2>` headings (`"Appropriate / Supported Questions"` vs `"Unsupported / Do Not Use For"`), never relying on green/red card tint alone.
- Datasheet metadata tables use `<th scope="row">` for property labels and crisp `1px solid #DCE5F1` row separators.
- `Copy BibTeX` and `Copy hash` announce confirmation through `role="status"` (`"BibTeX citation copied"`).

---

## 9. Backend API & New Research-Service Mappings

| Feature | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| List authorized & discoverable datasets | `GET /research/catalogue?kind=&licence=&q=` | **NEW** research-service |
| Dataset datasheet detail (`k>=5` marginals) | `GET /research/datasets/:id/datasheet?version=` | **NEW** research-service |
| Version history & snapshot diff | `GET /research/datasets/:id/versions`, `GET .../diff` | **NEW** research-service |
| Cross-dataset licence compatibility check | `POST /research/datasets/compare` | **NEW** research-service |
| Submit data access request | `POST /research/access-requests` | **NEW** research-service |
| Pooling for ancestry/sex/epistemic counts | `pool_and_suppress(min_cell=5)` (`app/viz/pooling.py`) | Existing |
| Snapshot metadata integration | `ctx.knowledge().snapshot_id` (`app/clients/file_knowledge.py`) | Existing |

---

## 10. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Violates Observatory Ideology | Required Alternative |
| :--- | :--- | :--- |
| Providing a `"Preview raw rows"` tab inside a datasheet | Breaks strict aggregate-only guarantee | Show pooled compositions, epistemic mix, and suppression counts only |
| Silently omitting `knownLimitations` or `unsupportedQuestions` | Invites misuse (e.g., treating synthetic benchmarks as clinical prevalence) | Give Fitness-for-Use prominent, balanced visual weight |
| Displaying exact counts of `<5` minorities (e.g. `OCE: 2`) | Violates k-anonymity even in dataset summary docs | Mask through `pool_and_suppress` with `SuppressionBadge` |
| Burying `CC-BY-NC-4.0` or `DUO` restrictions in fine print | Causes accidental licence violations during export/publication | Display licence pills right on the catalogue card AND in the Version Bar |
| Allowing un-checked dataset comparison across incompatible licences | Masks pooling compliance conflicts | Surface explicit Amber licence-compatibility warning inside Compare modal |

---

## 11. Secondary Wireframes & Governance Modals

### 11.1 Side-by-Side Compare Modal (`Compare Datasheets`)

```text
+--------------------------------------------------------------------------------------------------+
| COMPARE DATASETS: syn_cohort_v4.2  vs  lit_curated_v2.1                                    [ X ] |
+--------------------------------------------------------------------------------------------------+
| [!] LICENCE COMPATIBILITY NOTICE: Combining CC-BY-4.0 with CC-BY-NC-4.0 restricts merged         |
|     derived exports to NON-COMMERCIAL (CC-BY-NC-4.0). Always verify attribution before export.   |
+--------------------------------------------------------------------------------------------------+
| ATTRIBUTE              | syn_cohort_v4.2 [SYNTHETIC]      | lit_curated_v2.1 [PUBLIC LIT]        |
| ------------------------------------------------------------------------------------------------ |
| Pooled Records         | 4,200 (610 families)             | 1,920 (298 publications)             |
| Time Span              | 2022–2026                        | 2005–2026                            |
| Licence / DUO          | CC-BY-4.0 (Commercial OK)        | CC-BY-NC-4.0 (Non-commercial!)       |
| Unknown Epistemic %    | 14.0% (588, hatched ◌)           | 31.4% (603, high missingness!)       |
| Dominant Ancestry      | EUR 42.1% (balanced synthetic)   | EUR 68.2% [!] Population bias        |
| ClinVar Snapshot       | 2026.08                          | 2026.04 [!] Snapshot skew            |
| k-Anonymity Policy     | min_cell = 5 (enforced)          | min_cell = 5 (enforced)              |
+--------------------------------------------------------------------------------------------------+
| [ Export Comparison CSV ]                                          [ Close ]                     |
+--------------------------------------------------------------------------------------------------+
```

### 11.2 Data Access Request Modal (`REQUEST_REQUIRED`)

```text
+------------------------------------------------------------------+
| Request Access: deid_consort_cardio_v1.3                   [ X ] |
| [CONSENTED]  Licence: DUO:0000007 (Disease-specific research)    |
+------------------------------------------------------------------+
| Institutional Affiliation (verified via SSO domain)              |
| [ University Centre for Genomic Medicine                       ] |
|                                                                  |
| Intended Research Question (must align with DUO:0000007!)        |
| [ Evaluate age-dependent penetrance and ascertainment bias in    |
|   familial cardiomyopathy cohorts (aggregates only).           ] |
|                                                                  |
| Expected Output Format                                           |
| [x] Aggregate figures & tables (k>=5)   [x] Methods summary      |
|                                                                  |
| [x] I affirm active acceptance of Privacy Pledge v2026.1 and     |
|     understand all outputs remain k>=5 suppressed.               |
+------------------------------------------------------------------+
| [ Cancel ]                      [ Submit Access Request -> ]     |
+------------------------------------------------------------------+
```

### 11.3 Detailed Datasheet Section Architecture (Tabs 2–5)

| Tab | Key Sections & Data Visualizations | Mandatory Guardrail |
| :--- | :--- | :--- |
| **Overview & Metrics** | Pooled KPIs, Epistemic mix strip, short assembly abstract, `Used in N analyses` | Zero raw rows; `SYNTHETIC` / `CONSENTED` pill |
| **Composition & Bias** | Ancestry proxy ChartFrame, Sex ChartFrame, Age-band histogram, Assay mix table | Primary `<5` + complementary `<5*` masking |
| **Fitness-for-Use** | Two-column Supported vs Unsupported checklist, ascertainment caveat card, missingness notes | Unsupported column NEVER hidden or collapsed |
| **Licence & Attribution** | DUO ontology codes decoded in plain English, commercial flag, BibTeX/APA copy box | Explicit downstream restriction summary |
| **Versions (N)** | Immutable release ledger with SHA-256, delta vs prior, snapshot pins, `[Pin]` / `[Diff]` | Older versions stay readable & pinnable |

### 11.4 Licence & DUO Code Plain-Language Reference Table

| Code | Short Badge | Plain-Language Researcher Summary | Commercial OK? |
| :--- | :--- | :--- | :---: |
| `CC-BY-4.0` | `CC-BY-4.0` | Share & adapt freely with exact attribution and hash citation | Yes |
| `CC-BY-NC-4.0` | `CC-BY-NC` | Academic / non-commercial research & publication only | **No** |
| `DUO:0000007` | `DS-RES` | Disease-specific research strictly within consented domain | Per DUA |
| `DUO:0000042` | `GRU` | General research use; non-re-identifying aggregates | Per DUA |
| `DUO:0000021` | `IRB` | Requires institutional ethics approval document attached | Per DUA |

### 11.5 Responsive Breakpoints (`/research/catalogue`)

| Viewport | Catalogue Directory Grid | Datasheet Detail Layout |
| :--- | :--- | :--- |
| `>= 1280px` | 2-column dataset cards | 4-col KPI strip + 2-col ChartFrames + 2-col Fitness |
| `768px – 1279px` | 2-column compact cards (narrow gap) | 2×2 KPI strip + stacked ChartFrames |
| `< 768px` | 1-column cards | Horizontally scrollable tab bar + stacked cards |

### 11.6 Sample Datasheet Summary JSON

```json
{
  "id": "syn_cohort_v4.2",
  "kind": "SYNTHETIC",
  "licenceCode": "CC-BY-4.0",
  "minCellK": 5,
  "sha256Hash": "44fe10c2a8f192d01948be30aa8f190c21b9d74410e9a1f88c21931b6e409d12",
  "pooledRecordCount": "4,200",
  "familyCountDisplay": "610",
  "generationsRange": "1 to 5 (med 3)",
  "sexComposition": [
    { "label": "Female", "countDisplay": "2,159", "pct": 51.4, "suppressed": false, "complementary": false },
    { "label": "Male", "countDisplay": "2,024", "pct": 48.2, "suppressed": false, "complementary": false },
    { "label": "Intersex", "countDisplay": "<5", "pct": null, "suppressed": true, "complementary": false },
    { "label": "Unknown", "countDisplay": "<5", "pct": null, "suppressed": true, "complementary": true }
  ],
  "snapshots": [
    { "source": "ClinVar", "snapshotId": "2026.08" },
    { "source": "gnomAD", "snapshotId": "v4.1" },
    { "source": "HPO", "snapshotId": "v24" }
  ]
}
```

### 11.7 API Error Matrix (`/research/catalogue`)

| Error Code | HTTP | User-Facing Copy | Recovery Action |
| :--- | :---: | :--- | :--- |
| `E_DUO_MISMATCH` | 422 | `"Research question does not address required DUO scope."` | Highlight DUO description & edit box |
| `E_ACCESS_PENDING` | 409 | `"An active request is already awaiting committee review."` | Link directly to `/research/access` |
| `E_CATALOGUE_TIMEOUT` | 504 | `"Dataset metadata service timed out."` | `[Retry]` button + retain filters |
| `E_HASH_MISMATCH` | 500 | `"Datasheet integrity check failed. Export paused."` | Display `request_id` + alert admin link |

### 11.8 Telemetry & i18n Key Namespace
- **Privacy-safe UI telemetry (zero query text logged):** `catalogue.datasheet_opened`, `catalogue.compare_run`, `catalogue.bibtex_copied`, `catalogue.access_requested`.
- **i18n keys:** `research.catalogue.title`, `research.catalogue.badge.synthetic`, `research.catalogue.badge.consented`, `research.catalogue.fitness.supported`, `research.catalogue.fitness.unsupported`, `research.catalogue.compare.licenceWarning`.

### 11.9 Performance & Print Guidelines
- Catalogue directory returns lightweight summaries (`< 15 KB` payload); composition histograms load lazily when opening the datasheet.
- Datasheet **Print View** (`Ctrl+P`) automatically expands all 5 tabs in logical sequence (Summary -> Composition -> Fitness -> Licence -> Versions) so IRBs and reviewers can archive a complete PDF datasheet with embedded SHA-256 hash.

### 11.10 Reference React Component Structure (`DatasheetView.tsx`)

```tsx
export function DatasetDatasheetView({ datasetId }: { datasetId: string }) {
  const [tab, setTab] = useState<"overview" | "composition" | "fitness" | "licence" | "versions">("overview");
  const { data: sheet, isLoading, error, refetch } = useDatasetDatasheet(datasetId);

  if (isLoading) return <DatasheetSkeleton />;
  if (error || !sheet) return <ErrorCard code={error?.code ?? "E_CATALOGUE_TIMEOUT"} requestId={error?.requestId ?? ""} onRetry={refetch} />;

  return (
    <main id="main-content" className="mx-auto max-w-[1440px] px-5 py-4 flex flex-col gap-4">
      <DatasheetHeader
        name={sheet.name}
        kind={sheet.kind}
        licenceCode={sheet.licenceCode}
        sha256Hash={sheet.sha256Hash}
        accessStatus={sheet.accessStatus}
      />
      <DatasheetTabBar active={tab} onChange={setTab} versionCount={sheet.versions.length} />
      {tab === "overview" && <DatasheetOverviewTab sheet={sheet} />}
      {tab === "composition" && (
        <div className="grid grid-cols-1 xl:grid-cols-2 gap-4">
          <CompositionChartFrame title="Ancestry Proxy Composition" bins={sheet.ancestryComposition} datasetPin={sheet.activeVersion} />
          <CompositionChartFrame title="Sex Assigned at Birth" bins={sheet.sexComposition} datasetPin={sheet.activeVersion} />
        </div>
      )}
      {tab === "fitness" && (
        <FitnessChecklistPanel
          supported={sheet.supportedQuestions}
          unsupported={sheet.unsupportedQuestions}
          limitations={sheet.knownLimitations}
        />
      )}
      {tab === "licence" && <LicenceAttributionPanel sheet={sheet} />}
      {tab === "versions" && <VersionHistoryTable versions={sheet.versions} datasetId={sheet.id} />}
    </main>
  );
}
```

### 11.11 Storybook & Automated E2E Test Matrix

| Scenario | Assertion |
| :--- | :--- |
| `SyntheticDatasheet` | Renders `SYNTHETIC` pill, `CC-BY-4.0`, and zero row-level preview tabs |
| `ConsentedRequestFlow` | Submitting Access Request validates DUO rationale and switches badge to `Pending Approval` |
| `SuppressedMinorityBins` | `Intersex` and `Unknown` render `<5` primary and `<5*` complementary `SuppressionBadge`s |
| `CompareIncompatibleLicences` | Amber restriction warning renders when mixing `CC-BY-4.0` + `CC-BY-NC-4.0` |
| `PrintMediaExpandAll` | `@media print` renders all 5 datasheet sections sequentially on pure `#FFFFFF` |
| `BibtexClipboardCopy` | Copied citation contains dataset ID, version, licence, and 8-char SHA-256 hash |

---

## 12. QA Acceptance Checklist
- [ ] Every dataset card clearly distinguishes `SYNTHETIC`, `CONSENTED`, and `PUBLIC LIT` with non-color badges.
- [ ] Suppressed composition bins (`<5` primary and `<5*` complementary) match server `PooledTable` output exactly.
- [ ] Compare 2 modal warns clearly when combining incompatible licences (e.g., `CC-BY-4.0` + `CC-BY-NC-4.0` or `DUO`).
- [ ] `Copy BibTeX` embeds exact dataset version, release date, licence code, and SHA-256 hash prefix.
- [ ] Zero row-level preview, MRN, or individual ID ever appears anywhere in `/research/catalogue`.
- [ ] Datasheet tabs (`1–5`) and `ChartFrame` table toggles pass full keyboard navigation checks.
- [ ] Request Access flow updates card status optimistically to `Pending Approval` and persists across refresh.
- [ ] Print View (`Ctrl+P`) produces a clean white-background datasheet containing Fitness-for-Use and licence attribution.
- [ ] DUO restriction codes always show plain-language explanations beside technical codes.
- [ ] Search input filters smoothly with `200ms` debounce and restores focus on `[Clear filters]`.
