# 15 — Ingestion Wizard, Validation Engine & Review Queue

```text
==============================================================================================================
 DOCUMENT : 15_ingestion_wizard_validation_and_review_queue.md
 PORTAL   : GenInherit Care (Clinician & Admin Mode — /care/review & /care/families/:id/ingestions)
 IDEOLOGY : "The Case Room" — every change to truth passes through strict validation, structural diff & lock.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : POST /v1/families/{id}/ingestions, GET /v1/ingestions/{id}, .../events (SSE), .../commit, .../reject
            6 Parsers | Rules R1–R9 | Optimistic Locking (409 E_CONFLICT) | SHA-256 Idempotency | MVC Gate
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Clinical Mental Model & Design Stance

Because the **Family Ledger** is strictly immutable (Doc 11), the **Ingestion Wizard & Review Queue** is the **sole authorized gateway** for adding new people, genotypes, phenotypes, laboratory evidence, or conflict resolutions into a family record.

Every staged ingestion travels a crisp, transparent 5-step clinical pipeline:
1. **Upload & Parse** — Accepts the **6 strict UTF-8 formats** (`GENINHERIT_JSON`, `PHENOPACKET`, `PED`, `CSV`, `VCF`, `FHIR_R4`) — **no XML**, max **`5 MB`**, JSON depth `≤ 20`, VCF `≤ 5,000` records, SHA-256 deduplicated.
2. **Validate (`R1`–`R9` + MVC)** — Streams real-time stage progress over SSE (`ingestion.status`), surfacing deterministic biological/structural issues with JSON paths — **never echoing raw patient or variant values** in error messages.
3. **Structural Diff (`DiffViewer`)** — Compares staged payload against the parent version (`v7`) showing Added (`+`), Changed (`~`), and Retired (`−`) records.
4. **Conflict Panel** — Separates **Notation-only conflicts** (build/HGVS normalization) from **True clinical conflicts** (conflicting zygosity or phenotype across labs).
5. **Approve & Commit (or Reject)** — Sends `expected_parent_version` for optimistic locking (`409` if another clinician committed `v8` concurrently), optional **Two-Key Approval** when retiring verified records, and automatically enqueues `insight_recompute` + `cache_invalidate`.

---

## 2. Route, Shell Integration & Queue Architecture

- **Review Queue Route:** `/care/review` (lists pending ingestions across authorized families + family-question escalation requests from Doc 18)
- **Wizard Route:** `/care/families/:familyId/ingestions/new` (or `/care/review/:ingestionId`)
- **Role Guard:** `CLINICIAN` and `ADMIN` only. Route absent from sidebar for `STUDENT`, `RESEARCHER`, and `PATIENT_MEDIATED`.
- **Idempotency Badge:** Displays SHA-256 upload fingerprint prefix (e.g., `sha256:9f4b…c21a`). Re-uploading identical bytes replays the existing staged ingestion rather than creating duplicates.

### 2.1 High-Fidelity ASCII Wireframe — Stepper Wizard (Desktop 1440px)

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [FAM-042 Smith-Cohort v] [Parent: v7 · a91f0c]  [Queue: 3 pending] [SYNTHETIC DATA]  |
+------------+-----------------------------------------------------------------------+-----------------------+
| SIDEBAR    | INGESTION WIZARD — Staged Ingestion ING-209                           | REVIEW CONTEXT (360px)|
|            | --------------------------------------------------------------------- | [X] Close             |
| Work       | STEPPER:                                                              |                       |
|  Today     |  [✓ 1. Upload] ── [✓ 2. Validate] ── [● 3. Diff] ── [4. Conflicts] ── [5. Approve]          |
|  Families  |                                                                       | INGESTION METADATA    |
|  Case chat | +-- STATUS BANNER (SSE live: ingestion.status) ---------------------+ | ID: ING-209           |
| >Review q. | | Status: NEEDS_REVIEW  · Format: VCF  · Size: 142 KB · SHA: 9f4b…  | | Parent: v7 (locked)   |
|            | | Validation: 0 Errors · 2 Warnings · MVC Admissibility: PASS       | | File: trio_panel.vcf  |
| Family     | +-------------------------------------------------------------------+ | Parser: VCF strict    |
|  Overview  |                                                                       | Records: 48 parsed    |
|  Pedigree  | +-- 3. STRUCTURAL DIFF vs v7 (DiffViewer) --------------------------+ |                       |
|  Ledger    | | Summary:  [+ 3 Added]   [~ 1 Changed]   [− 0 Retired]   [10 Unch.]| | STAGE HISTORY (SSE)   |
|  Insights  | | Filter :  [All changes] [Added] [Changed] [Retired] [Warnings]    | | ✓ uploaded   09:14:01 |
|  Risk      | | ----------------------------------------------------------------- | | ✓ parsed     09:14:01 |
|  Timeline  | | TAG | Path / Record ID   | Before (v7)         | After (Staged)   | | ✓ validated  09:14:02 |
|  Reports   | | ----+--------------------+---------------------+----------------- | | ● needs_rev. 09:14:02 |
|            | | [+] | IND: II-3 (LMNA)   | ◌/// STRICT_UNKNOWN | ● VERIFIED_PRES. | |                       |
|            | |     |                    |                     | HET · T1 · Lab-B | | SAFETY GUARANTEES     |
|            | | [+] | EV-021             | (none)              | NGS Panel v5     | | • No XML accepted     |
|            | |     |                    |                     | Excludes CNV     | | • Zero PHI in errors  |
|            | | [~] | IND: II-1 (LMNA)   | ● HET (EV-004, T2)  | ◐ CONFLICTING    | | • Atomic v7 → v8      |
|            | |     |                    |                     | Lab-B says WT    | | • Audit chained (F105)|
|            | | [+] | PHENO: IV-1        | (none)              | HP:0001639 · 14y | |                       |
|            | +-------------------------------------------------------------------+ | [Reject Ingestion]    |
|            | [← Back to Validation]              [Next: Review Conflicts (1) →]    | [Download Issue JSON] |
+------------+-----------------------------------------------------------------------+-----------------------+
```

### 2.2 High-Fidelity ASCII Wireframe — Step 1 Upload & Step 2 Validation

```text
STEP 1 — UPLOAD DROPZONE:
+------------------------------------------------------------------------------------------------------------+
|   ┌ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┐   |
|     [ ↑ ]   Drag & drop a genomic file here, or [ Browse local files ]                                    |
|             Max 5 MB · Strict UTF-8 · No XML · Depth ≤ 20 · VCF ≤ 5,000 records                           |
|   └ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ─ ┘   |
|   Format Selector: [GENINHERIT_JSON] [PHENOPACKET] [PED] [CSV*] [VCF] [FHIR_R4]   *(pick table type v)    |
|   CSV Table Type : (•) individuals  ( ) genomic_edges  ( ) variants  ( ) phenotypes  ( ) evidence         |
|   [Or paste structured JSON payload (advanced)...]                          [Validate & Stage (202)]       |
+------------------------------------------------------------------------------------------------------------+

STEP 2 — VALIDATION REPORT (R1–R9 & MVC):
+------------------------------------------------------------------------------------------------------------+
| R1–R9 BIOLOGICAL & INTEGRITY CHECKS (error messages show JSON paths only — never raw values!)              |
| [✓] R1 Sex / Karyotype        PASS     [✓] R4 IDs & References     PASS     [✓] R7 Edge Types        PASS |
| [⚠] R2 Ages & Lifespan        1 WARN   [✓] R5 Builds & Enums       PASS     [✓] R8 Provenance        PASS |
| [✓] R3 Acyclic Pedigree DAG   PASS     [✓] R6 Ploidy & Zygosity    PASS     [✓] R9 Twin Consistency  PASS |
| ---------------------------------------------------------------------------------------------------------- |
| ISSUES (sorted by severity):                                                                               |
| • [WARNING] E_ING_R2_PARENT_AGE   path: genomic_edges[4]   "Biological parent-child age difference         |
|                                                             outside [12, 90] years"                        |
| • [INFO]    E_ING_ASSAY_SCOPE     path: evidence[0]        "Assay scope excludes CNV/exon deletions"       |
| Note: Raw names, dates, and variant strings are intentionally redacted from validation messages.           |
+------------------------------------------------------------------------------------------------------------+
```

### 2.3 Review Queue Wireframe (`/care/review`)

```text
+------------------------------------------------------------------------------------------------------------+
| REVIEW QUEUE — Actionable Items Across Your Clinical Families                                              |
| Tabs: [* Pending Ingestions (3) *]  [Family Questions (2)]  [Completed / History (14)]                     |
+------------------------------------------------------------------------------------------------------------+
| Ingestion | Family  | Format | Parent | Diff Summary       | Issues      | Status       | Action           |
| ----------+---------+--------+--------+--------------------+-------------+--------------+----------------- |
| ING-209   | FAM-042 | VCF    | v7     | +3  ~1  −0         | 0E · 2W     | NEEDS_REVIEW | [Open Review ->] |
| ING-208   | FAM-019 | FHIR   | v3     | +12 ~0  −2 (2-key!)| 0E · 0W     | NEEDS_2ND    | [Co-Sign ->]     |
| ING-207   | FAM-088 | PED    | v1     | +6  ~0  −0         | 2E (R3 cyc) | NEEDS_DATA   | [View Errors ->] |
+------------------------------------------------------------------------------------------------------------+
```

---

## 3. Exact 6 Formats & 9 Integrity Rules (`R1`–`R9`)

### 3.1 Supported Strict UTF-8 Parsers (`app/ingestion/parsers.py`)

| Enum Value | Accepted Extensions | Key Constraints & UI Hints |
| :--- | :--- | :--- |
| `GENINHERIT_JSON` | `.json` | Max depth `20`, `extra="forbid"` rejects unknown fields |
| `PHENOPACKET` | `.json` | GA4GH Phenopacket JSON schema, no XML |
| `PED` | `.ped`, `.txt` | Standard 6-column linkage pedigree syntax |
| `CSV` | `.csv` | Requires explicit `csv_table_type` selector; formula-prefix checked |
| `VCF` | `.vcf` | Max `5,000` variant records; genome build verified (`R5`) |
| `FHIR_R4` | `.json` | FHIR R4 JSON Bundles only — **XML explicitly rejected** |

### 3.2 Integrity Rules Matrix (`app/ingestion/validators.py`)

| Rule | Code Prefix | What It Verifies | Blocking on Commit? |
| :-: | :--- | :--- | :-: |
| `R1` | `E_ING_R1_SEX_KARYOTYPE` | Biological sex vs karyotype (`MALE` + `46,XX` without `SRY`, `FEMALE` + `46,XY`) | Error (blocks) |
| `R2` | `E_ING_R2_LIFESPAN` / `_PARENT_AGE` | `death_year >= birth_year`; parent-child age gap within `[12, 90]` years | Error / Warning |
| `R3` | `E_ING_R3_CYCLE` | Biological pedigree graph is strictly a DAG (no cycles) | Error (blocks) |
| `R4` | `E_ING_R4_*` | Unique individual/evidence IDs & valid foreign-key references | Error (blocks) |
| `R5` | `E_ING_R5_*` | Allowed genome builds (`GRCh38`/`GRCh37`) & strict epistemic/zygosity enums | Error (blocks) |
| `R6` | `E_ING_R6_*` | Ploidy consistency (e.g., no `HET` on hemizygous X non-PAR male) | Error (blocks) |
| `R7` | `E_ING_R7_*` | Allowed edge types (`NUCLEAR_MOTHER`, `NUCLEAR_FATHER`, `GESTATIONAL_CARRIER`, `SOCIAL_PARENT`) | Error (blocks) |
| `R8` | `E_ING_R8_*` | Evidence provenance links & tier rules (`T1`/`T2`/`T3`) | Error / Warning |
| `R9` | `E_ING_R9_*` | Twin group & zygosity (`MZ`/`DZ`/`UNKNOWN`) consistency | Error / Warning |

---

## 4. Exact CSS Tokens & Tailwind Specs

```css
/* Ingestion Wizard, Validation Grid & DiffViewer */
.ing-dropzone {
  background: #F8FBFF;
  border: 2px dashed #C9DEFB;
  border-radius: 12px;
  padding: 36px 24px;
  transition: border-color 140ms ease, background-color 140ms ease;
}

.ing-dropzone--dragover {
  background: #EBF3FF;
  border-color: #1252B8;
  box-shadow: 0 0 0 4px rgba(47, 123, 234, 0.14);
}

.ing-stepper-line {
  height: 2px;
  background: #DCE5F1;
  flex: 1;
}

.ing-stepper-line--done {
  background: #1252B8;
}

.diff-row-added {
  background: rgba(13, 148, 136, 0.07);
  box-shadow: inset 3px 0 0 #0D9488;
}

.diff-row-changed {
  background: rgba(217, 119, 6, 0.07);
  box-shadow: inset 3px 0 0 #D97706;
}

.diff-row-retired {
  background: rgba(220, 38, 38, 0.06);
  box-shadow: inset 3px 0 0 #DC2626;
  text-decoration: line-through;
  color: #4A5A70;
}

.r-rule-card {
  border: 1px solid #DCE5F1;
  border-radius: 8px;
  padding: 8px 10px;
  background: #FFFFFF;
}

.r-rule-card--fail {
  border-color: rgba(220, 38, 38, 0.4);
  background: #FEF2F2;
}

.r-rule-card--warn {
  border-color: rgba(217, 119, 6, 0.4);
  background: #FEF6E7;
}
```

### 4.1 Tailwind Utility Recipes

| Element | Classes |
| :--- | :--- |
| Diff Tag `[+]` Added | `font-mono text-[11px] font-bold px-1.5 py-0.5 rounded bg-[#CCFBF1] text-[#0F766E]` |
| Diff Tag `[~]` Changed | `font-mono text-[11px] font-bold px-1.5 py-0.5 rounded bg-[#FEF3C7] text-[#92400E]` |
| Diff Tag `[−]` Retired | `font-mono text-[11px] font-bold px-1.5 py-0.5 rounded bg-[#FEE2E2] text-[#991B1B]` |
| Issue JSON Path | `font-mono text-[12px] text-[#0A2A5E] bg-[#EBF3FF] px-1.5 py-0.5 rounded` |
| Commit Lock CTA | `bg-[#1252B8] hover:bg-[#0A2A5E] text-white font-semibold px-4 py-2 rounded-[8px] disabled:opacity-45` |
| Two-Key Warning Box | `bg-[#FEF6E7] border border-[#D97706]/45 rounded-[10px] p-3.5 text-[#0F1B2D]` |

---

## 5. TypeScript Prop & Data Contracts

```ts
export type IngestionFormat =
  | 'GENINHERIT_JSON'
  | 'PHENOPACKET'
  | 'PED'
  | 'CSV'
  | 'VCF'
  | 'FHIR_R4';

export type IngestionStatus =
  | 'uploaded'
  | 'parsing'
  | 'validating'
  | 'needs_review'
  | 'needs_data'
  | 'needs_second_approval'
  | 'committed'
  | 'rejected';

export interface IngestionIssueDTO {
  code: string;                  // e.g. "E_ING_R2_PARENT_AGE"
  severity: 'error' | 'warning' | 'info';
  path: string;                  // JSON path only — NEVER echoes raw PHI
  message: string;
}

export interface StructuralDiffItem {
  op: 'ADDED' | 'CHANGED' | 'RETIRED';
  entity_type: 'individual' | 'edge' | 'variant' | 'phenotype' | 'evidence';
  record_id: string;
  path: string;
  before_summary: string | null;
  after_summary: string | null;
  is_conflict: boolean;
  conflict_kind?: 'NONE' | 'NOTATION_ONLY' | 'TRUE_CONFLICT';
  is_verified_retirement: boolean;
}

export interface StagedIngestionDetail {
  ingestion_id: string;
  family_id: string;
  format: IngestionFormat;
  status: IngestionStatus;
  sha256_prefix: string;
  byte_size: number;
  expected_parent_version: number;
  current_family_version: number;
  replayed_duplicate: boolean;
  mvc_status: 'PASS' | 'NEEDS_DATA';
  mvc_missing: string[];
  rule_results: Record<'R1'|'R2'|'R3'|'R4'|'R5'|'R6'|'R7'|'R8'|'R9', 'PASS' | 'WARN' | 'FAIL'>;
  issues: IngestionIssueDTO[];
  diff_summary: { added: number; changed: number; retired: number; unchanged: number };
  diff_items: StructuralDiffItem[];
  stage_history: Array<{ stage: string; timestamp: string }>;
  requires_two_key: boolean;
  first_approver_id?: string | null;
}

export interface CommitIngestionRequest {
  expected_parent_version: number;
  clinical_reason?: string;
  confirm_retire_text?: string; // Typed confirmation if retiring records
}

export interface IngestionWizardProps {
  familyId: string;
  parentVersion: number;
  existingIngestionId?: string;
  twoKeyPolicyEnabled: boolean;
  onCommitted: (newVersion: number, familyId: string) => void;
  onRejected: (ingestionId: string) => void;
}
```

---

## 6. Interaction Flows & Edge Cases

### 6.1 File Upload, Client Pre-Checks & SSE Progress
1. User drops a file onto `.ing-dropzone`. Client checks immediately (before wasting upload bandwidth):
   - File size `<= 5 MB` (`5 * 1024 * 1024` bytes)
   - Rejects `.xml` extension instantly with clear message: *"XML bundles are not accepted for parser security. Export FHIR R4 as JSON."*
   - Prompts for `csv_table_type` if `.csv` detected.
2. Submits `POST /v1/families/{id}/ingestions` (`multipart/form-data` or `JsonIngestionRequest`), receives `202 Accepted` with `ingestion_id`.
3. Immediately opens `EventSource` / streaming `fetch` to `GET /v1/ingestions/{id}/events` consuming `ingestion.status` events — advancing stepper checkmarks live (`uploaded → parsing → validating → needs_review | needs_data`).
4. If identical SHA-256 bytes were already staged, UI shows calm info pill: **`Duplicate upload matched existing ING-209 (idempotent)`**.

### 6.2 Optimistic Locking (`409 E_CONFLICT`) Recovery Flow
When Clinician A clicks **`Approve & Commit v7 → v8`**, the client sends `{ expected_parent_version: 7 }`:
- If Clinician B committed `v8` while A was reviewing, server responds **`409 Conflict` (`E_CONFLICT`)**.
- UI **never** silently overwrites or loses A's work. A clear modal/banner presents:
  *"Version conflict: this family ledger moved from `v7` to `v8` while you reviewed. Re-diff `ING-209` against `v8` before approving."*
- Primary CTA: **`Re-diff against v8`** · Secondary: **`Compare v7 → v8 in Timeline`**.

### 6.3 Two-Key Retirement Safeguard (Configurable Governance)
When `diff_summary.retired > 0` (retiring previously verified records):
- Step 5 displays a calm amber **Two-Key Governance Box** requiring:
  1. Optional rationale note (audit-logged via `F105`).
  2. Typed confirmation (`RETIRE 2 RECORDS`).
  3. When org policy `twoKeyPolicyEnabled = true`, commit moves status to `needs_second_approval` (`Pending 2nd Clinician Co-Sign` in `/care/review`).

### 6.4 Reject with Reason
Clicking **`Reject Ingestion`** opens a lightweight confirmation popover requiring a concise reason (e.g., *Wrong family ID*, *Duplicate lab report*, *Superseded draft*), calls `POST /v1/ingestions/{id}/reject`, and removes it from active pending count.

---

## 7. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Uploading / Parsing** | Animated thin blue progress bar + live `ingestion.status` event timestamps in right rail. Cancel stops polling safely (server keeps audit trace). | Wait or navigate away (queue retains status). |
| **Empty (Review Queue)** | Centered calm card with teal check icon: *"All caught up — zero ingestions or family questions awaiting review."* | **`Upload New Record`** |
| **Validation Blocked (`needs_data`)** | Commit button disabled; red-accented rule cards highlight exact `R1`–`R9` failures with JSON paths (`individuals[3]`, `genomic_edges[4]`). | **`Fix file & Re-upload`** or **`Download Issue JSON`** |
| **Error (`413 E_RESOURCE`)** | Inline alert: *"File exceeds the 5 MB limit (or VCF > 5,000 records / JSON depth > 20)."* | **`Split or filter dataset`** |
| **Error (`409 E_CONFLICT`)** | Optimistic lock banner preserving staged ingestion ID (`ING-209`). | **`Re-diff against latest version`** |
| **Offline** | Dropzone & Commit disabled with clear caption: *"Ingestion and atomic commits require an active server connection."* Cached queue remains readable. | Re-enables on reconnect. |
| **Reduced Motion** | Instant stepper transitions, static progress bar fill (no stripe marquee). | Respects OS `prefers-reduced-motion`. |

---

## 8. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `Alt+←` / `Alt+→` | Step backward / forward between completed wizard steps | Wizard open |
| `E` | Filter Validation list to **Errors only** | Step 2 |
| `D` | Cycle Diff filter (`All` → `Added` → `Changed` → `Retired`) | Step 3 |
| `J` / `K` | Move focus down / up across diff rows or queue items | Table focused |
| `Enter` | Open selected ingestion from Review Queue | Queue |
| `Escape` | Close context drawer or reject modal | Global |

---

## 9. WCAG 2.2 AA Accessibility Rules

1. **Accessible Dropzone:** Never div-only — wraps a real keyboard-focusable `<button>` / `<input type="file">` with explicit accepted formats linked via `aria-describedby`.
2. **Non-Color Diff Indicators:** Every diff row combines **prefix symbol** (`[+]`, `[~]`, `[−]`), **word tag** (`ADDED`, `CHANGED`, `RETIRED`), and **left border accent** (`3px`). Retired rows use `line-through` plus text prefix so screen readers announce `"Retired record"`.
3. **Live Region for SSE Stages:** Stepper updates announce politely (`aria-live="polite"`) on transitions (*"Validation complete: 0 errors, 2 warnings"*).
4. **Zero-PHI Redaction Verification:** Error messages are designed not to echo raw patient identifiers or allele strings; focus stays clear and safe even on shared screens.
5. **Contrast:** Added `#0F766E` on `#CCFBF1` (`5.2:1`); Changed `#92400E` on `#FEF3C7` (`6.2:1`); Retired `#991B1B` on `#FEE2E2` (`6.5:1`).

---

## 10. Backend API & Function Registry Mapping

| Feature | Backend Endpoint / Module | Security & Contract |
| :--- | :--- | :--- |
| Stage Ingestion Upload | `POST /v1/families/{family_id}/ingestions` | `CLINICIAN`/`ADMIN`; `202` SHA-256 idempotent; `extra="forbid"` |
| Fetch Staged Detail & Diff | `GET /v1/ingestions/{ingestion_id}` | Issues, stage history, structural diff |
| Stream Live Progress | `GET /v1/ingestions/{ingestion_id}/events` | SSE `ingestion.status` frames |
| Atomic Optimistic Commit | `POST /v1/ingestions/{ingestion_id}/commit` | `{expected_parent_version}` → `version + 1` or `409 E_CONFLICT` |
| Reject Staged Ingestion | `POST /v1/ingestions/{ingestion_id}/reject` | Audit-logged rejection |
| 6 Format Parsers | `app/ingestion/parsers.py` | No XML, UTF-8, `≤5MB`, depth `≤20`, VCF `≤5,000` |
| 9 Integrity Rules | `app/ingestion/validators.py` | `R1`–`R9` + `MvcPolicy` (`F024`) |
| Post-Commit Jobs | `insight_recompute`, `cache_invalidate` | Monitored via `GET /v1/admin/jobs` |
| Two-Key Governance Note | **Extension per UX Plan §12 #7** | Optional org policy for retiring verified records |

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **NEVER echo raw patient names, birth years, or HGVS strings inside validation error messages.** Display JSON paths (`individuals[3]`) and deterministic rule codes (`E_ING_R2_PARENT_AGE`) only.
2. **NEVER accept XML files** (including FHIR R4 XML) — reject early against XXE/entity-expansion risks.
3. **NEVER allow committing an ingestion with unresolved `R1`–`R9` blocking errors.**
4. **NEVER omit `expected_parent_version` on commit** — silent last-write-wins overwrites corrupt clinical provenance.
5. **NEVER silently swallow `409 E_CONFLICT`.** Always offer explicit re-diff against the newly committed version.
6. **NEVER hide `Retired` records inside the diff** or bury them behind collapsed accordions — retirements must be visually prominent and gated by typed confirmation.
7. **NEVER mix `NOTATION_ONLY` conflicts with `TRUE_CONFLICT` records** without distinct badges — crying wolf induces alert fatigue.
8. **NEVER auto-commit uploaded files without explicit clinician approval in Step 5.**
9. **NEVER show CSV upload without forcing explicit `csv_table_type` selection.**
10. **NEVER bypass the audit logger (`F105`) on commit or rejection.**

---

## 12. Ingestion State Machine, SSE Framing & Two-Key Sequence

### 12.1 Lifecycle State Machine (`GET /v1/ingestions/{id}`)

```text
  [uploaded] ──► [parsing] ──► [validating]
                                  │    │
                       (R1–R9 err)│    │(0 errors, MVC pass)
                                  ▼    ▼
                           [needs_data]  [needs_review] ──(Reject)──► [rejected]
                                           │      │
                          (no retire /     │      │ (retire > 0 &
                           1-key policy)   ▼      ▼  2-key enabled)
                                     [committed] [needs_second_approval]
                                     (vN -> vN+1)      │
                                      │           (2nd clinician sign)
                                      ▼                ▼
                          enqueue: insight_recompute  [committed]
                                   cache_invalidate
```

### 12.2 SSE Live Framing Contract (`GET /v1/ingestions/{id}/events`)

```text
id: 1
event: ingestion.status
data: {"ingestion_id":"ING-209","stage":"uploaded","sha256_prefix":"9f4bc21a","at":"2026-04-12T09:14:01Z"}

id: 2
event: ingestion.status
data: {"ingestion_id":"ING-209","stage":"validating","checks_done":9,"errors":0,"warnings":2}

id: 3
event: ingestion.status
data: {"ingestion_id":"ING-209","stage":"needs_review","diff":{"added":3,"changed":1,"retired":0}}
```

### 12.3 Exact Example Payloads for All 6 Accepted Formats (Quick-Help Reference Drawer)

| Format | Minimal Structural Snippet Shown in Help Popover |
| :--- | :--- |
| `GENINHERIT_JSON` | `{"individuals":[...],"genomic_edges":[...],"variants":[...],"phenotypes":[...],"evidence":[...]}` |
| `PHENOPACKET` | `{"id":"PP-1","subject":{"id":"III-1","sex":"MALE"},"phenotypicFeatures":[...],"interpretations":[...]}` |
| `PED` | `FAM042  III-1  II-1  II-3  1  2` *(6 tab/space-separated columns)* |
| `CSV` | `id,sex,karyotype,affected_status,birth_year` *(requires `csv_table_type` dropdown)* |
| `VCF` | `##fileformat=VCFv4.2` · `chr1 156137082 . G A ...` *(max 5,000 variant lines)* |
| `FHIR_R4` | `{"resourceType":"Bundle","type":"collection","entry":[...]}` *(JSON only, **no XML**)* |

### 12.4 Two-Key Retirement Co-Sign Sequence

```text
Clinician A (Reviews ING-208)             Backend (Atomic Lock)           Clinician B (Queue: Co-Sign)
──────────────────────────────            ─────────────────────           ────────────────────────────
Clicks "Sign Retirement (1/2)" ─────────► Stores 1st approval             Sees badge [NEEDS_2ND]
  (types "RETIRE 2 RECORDS")              Status -> needs_second_app.     Opens DiffViewer (retired red)
                                                                          Clicks "Co-Sign & Commit (2/2)"
                                          Verifies actorB != actorA  ◄────  sends expected_parent_version
                                          Commits v3 -> v4 + audit F105
                                          Enqueues insight_recompute
```

### 12.5 Mobile & Tablet Reflow (`<1024px`)
- Horizontal 5-step stepper collapses to a compact header pill (`Step 3 of 5 · Structural Diff`) with a thin blue progress bar and `< Back / Next >` footer dock.
- Diff table switches from side-by-side (`Before | After`) to stacked cards (`Before:` row above `After:` row) so zero columns truncate on `768px` tablets.
- File upload stays disabled cleanly only if device is offline; local file pickers work seamlessly on iPad/mobile Safari for small JSON/CSV bundles.

### 12.6 QA & Security Acceptance Checklist
- [ ] `.xml` files rejected client-side AND server-side with clear zero-jargon message.
- [ ] Upload `> 5 MB`, JSON depth `> 20`, or VCF `> 5,000` records shows clean `413 E_RESOURCE` notice.
- [ ] Identical file re-upload shows idempotent match badge instead of duplicating queue items.
- [ ] Every validation issue displays `code`, `severity`, and JSON `path` — **zero echoed PHI values**.
- [ ] `409 E_CONFLICT` preserves staged ingestion and offers one-click **`Re-diff against latest vN`**.
- [ ] Retired records require typed confirmation (`RETIRE N RECORDS`) and trigger Two-Key when org policy enabled.
- [ ] Post-commit triggers visible link to `Ledger vN+1` and `insight_recompute` status banner.

---

*Next specification: [16_reports_composer_and_family_release_centre.md](./16_reports_composer_and_family_release_centre.md)*
