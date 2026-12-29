# 12 — Analyses Lifecycle & Preregistration Lock

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Routes:** `/research/analyses` (index) · `/research/analyses/:id` (workspace) · `/research/analyses/:id/prereg` (lock ceremony)  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Epistemic Discipline

Scientific credibility collapses when exploratory sweeps silently morph into "confirmatory" claims. The **Analyses Lifecycle** screen enforces an explicit, auditable state machine separating **Exploratory** work from **Preregistered, Sealed, Executed, and Published** studies.

Core guarantees:
1. **Immutable Preregistration Lock (`PREREG_LOCKED`):** Once a researcher seals hypotheses, endpoints, covariates, stopping rules, `α/q` thresholds, and cohort snapshot ID, the server signs a canonical SHA-256 manifest + RFC-3161-style ledger timestamp. Locked fields become read-only; any change requires an explicit **Protocol Amendment** record (visible forever in the timeline).
2. **Fork-on-Deviation:** Changing a test family or covariate post-lock automatically branches a new **Exploratory Post-Hoc Fork** clearly watermarked in amber (`POST-HOC DEVIATION`), never overwriting the locked analysis.
3. **Full Lineage Graph:** Every analysis links upstream to its Cohort Snapshot(s) and Pattern Observatory Sweep(s), and downstream to Compare/Diff runs (File 13), Code Studio notebooks (File 14), and Journal Reports (File 17).

---

## 2. Lifecycle State Machine

```text
  +---------+     Submit Prereg      +---------------+     Confirm Lock      +---------------+
  |  DRAFT  | ---------------------> | PREREG_REVIEW | --------------------> | PREREG_LOCKED |
  +----+----+                        +-------+-------+                       +-------+-------+
       |                                     | Request edits                         |
       | Quick Run (unsealed)                +--------------------> DRAFT            | Execute Locked Recipe
       v                                                                             v
  +-------------+                                                            +---------------+
  | EXPLORATORY | --- Fork to Prereg ---> DRAFT                              |    RUNNING    |
  +-------------+                                                            +-------+-------+
                                                                                     |
                            +-----------------------------+--------------------------+
                            | Failed / Cancelled          | Completed
                            v                             v
                      +-----------+               +---------------+     Publish      +-----------+
                      |  ABORTED  |               |   COMPLETED   | ---------------> | PUBLISHED |
                      +-----------+               +-------+-------+                  +-----------+
                                                          |
                                                          | Post-hoc tweak (creates child)
                                                          v
                                                  +---------------+
                                                  |  AMENDED_FORK | (watermarked POST-HOC)
                                                  +---------------+
                                                          |
                                                  (Any state -> ARCHIVED, soft-retained for audit)
```

---

## 3. Desktop Wireframe — Index & Workspace (1440px)

### 3A. Analyses Index (`/research/analyses`)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research  /  Analyses              [Search title, hash, author...]  [+ New Analysis]|
| Filters: [All 42] [Draft 6] [Prereg Locked 9] [Running 2] [Completed 18] [Post-Hoc 5] [Published 2]|
+----------------------------------------------------------------------------------------------------+
| ID          TITLE                            STATE            COHORT      RECIPE SHA   UPDATED     |
| ----------  -------------------------------  ---------------  ----------  -----------  ----------- |
| ANL-0104    PKD1 Renal Cyst Penetrance       [LOCKED]         gih-2026.12 8f31c9a20b   12m ago     |
| ANL-0103    XLR Rare-MOI Power Check         [RUNNING 64%]    gih-2026.12 a04c7de112   2m ago      |
| ANL-0102    BRCA2 Age-of-Onset Stratified    [COMPLETED]      gih-2026.11 55e90bc3a1   2d ago      |
| ANL-0102-A  BRCA2 Sensitivity (◌->Absent)    [POST-HOC FORK]  gih-2026.11 91ab22f004   1d ago      |
| ANL-0101    MT Maternal Transmission Audit   [DRAFT]          gih-2026.12 (unsealed)   3h ago      |
| ANL-0099    De Novo Rate Calibration v2      [PUBLISHED]      gih-2026.09 c71a8e99d0   14d ago     |
+----------------------------------------------------------------------------------------------------+
| Selected: ANL-0104   [Open Workspace]   [Compare vs ANL-0102]   [Verify Hash]   [Export Bundle]    |
+----------------------------------------------------------------------------------------------------+
```

### 3B. Analysis Detail & Preregistration Lock Workspace (`/research/analyses/:id`)

```text
+----------------------------------------------------------------------------------------------------+
| <- Analyses  /  ANL-0104: PKD1 Renal Cyst Penetrance          [LOCKED 2026-12-29T11:42Z]  [Menu v] |
| Manifest: sha256:8f31c9a20b...f91c  [Copy]  |  Parent: Sweep SWP-884  |  [Run Locked] [Create Fork]|
+----------------------+---------------------------------------------------+-------------------------+
| LIFECYCLE STEPS      |  [Protocol] [Endpoints] [Methods] [Runs] [Audit]  | SEAL & AMENDMENT LEDGER |
|                      |  -----------------------------------------------  | ----------------------- |
| [●] 1. Scope & Title |  HYPOTHESIS & ENDPOINTS  (Read-only · Locked)     | Seal Integrity          |
| [●] 2. Cohort Lock   |  +---------------------------------------------+  | ● SHA-256 Verified      |
| [●] 3. Hypotheses    |  | H1 (Primary): PKD1 AD carriers show OR > 2.5|  |   8f31c9a20b4e7d91      |
| [●] 4. Stats Recipe  |  | for renal cyst by age 40 vs non-carriers.   |  | ● Audit Chain Intact    |
| [●] 5. Power & k>=5  |  | Secondary (2):                              |  |   seq #4,182 -> #4,188  |
| [●] 6. Prereg Seal   |  |   S1: Sex-stratified attenuation check      |  | ● Signed by:            |
| [○] 7. Execute Run   |  |   S2: Unknown (◌) excluded vs MICE (m=5)    |  |   Dr. R. Rao (PI)       |
| [⬚] 8. Report Pin    |  +---------------------------------------------+  |   2nd Rev: Dr. M. Lin   |
|                      |                                                   | ----------------------- |
| Quick Summary        |  COVARIATES & EXCLUSIONS (Locked)                 | Deviation Watch         |
| N = 1,420 families   |  - Cohort: gih-coh-2026.12 (immutable pin)        | 0 post-lock mutations   |
| k-min = 5 (strict)   |  - Exclude: ◐ conflicting MOI pedigrees (n=18)    | 1 active fork:          |
| m = 1,248 (BH q<.05) |  - Unknown (◌): exclude primary; impute secondary |   ANL-0104-F1 (draft)   |
| Seed = 20261229      |  - Stopping rule: single look, fixed N            | ----------------------- |
|                      |                                                   | Deviation Log (0)       |
| [Download Lock PDF]  |  VALIDATION & PRE-FLIGHT CHECKS                   | + Record Amendment      |
| [Compare Two Runs]   |  [●] k-anonymity simulation passes (min cell 7)   | (triggers new child ID  |
|                      |  [●] Power >= 0.89 for OR >= 2.5 (α=0.05, BH)     |  or signed addendum)    |
|                      |  [●] 100% deterministic seed pinned               |                         |
|                      |  [◌] External replication cohort not linked       |                         |
+----------------------+---------------------------------------------------+-------------------------+
```

---

## 4. State Badge Tokens & Visual Grammar

| State | Chip BG | Text Color | Border | Icon | Meaning |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DRAFT` | `#F8FAFC` | `#4A5A70` | `1px dashed #94A3B8` | `⬚` | Editable; no statistical claims locked |
| `EXPLORATORY` | `#F2F7FE` | `#1252B8` | `1px solid #C9DEFB` | `◌` | Hypothesis-generating; not preregistered |
| `PREREG_REVIEW` | `#EEF0FC` | `#2D3A8C` | `1px solid #4F46E5` | `◐` | Awaiting optional co-reviewer sign-off |
| `PREREG_LOCKED` | `#2D3A8C` | `#FFFFFF` | `1px solid #0A2A5E` | `●` | Cryptographically sealed; read-only |
| `RUNNING` | `#EEF0FC` | `#2D3A8C` | `1px solid #4F46E5` | Spinner | Executing locked recipe in sandbox worker |
| `COMPLETED` | `#ECFDF5` | `#0F766E` | `1px solid #0D9488` | `●` | Run finished; reproducible output attached |
| `AMENDED_FORK` | `#FFFBEB` | `#92400E` | `1px solid #D97706` | `◐` | Post-hoc deviation; watermarked permanently |
| `ABORTED` | `#FEF2F2` | `#991B1B` | `1px solid #DC2626` | `×` | Cancelled or gate failure; log retained |
| `PUBLISHED` | `#0A2A5E` | `#FFFFFF` | `1px solid #0A2A5E` | `●` | Bundled into journal report (File 17) |

---

## 5. Preregistration Lock Ceremony Modal

Locking an analysis is a **deliberate, irreversible ceremony** (preventing accidental clicks):

```text
+----------------------------------------------------------------------+
|  SEAL PREREGISTRATION MANIFEST · ANL-0104                            |
+----------------------------------------------------------------------+
|  You are permanently locking the following recipe:                   |
|  - Cohort Snapshot:  gih-coh-2026.12 (immutable, N=1,420 families)   |
|  - Primary Test:     Firth Logistic (m=1,248, BH q<0.05)             |
|  - Unknown Policy:   Exclude (◌) primary / MICE (m=5) secondary      |
|  - k-Anonymity:      k >= 5 (server-enforced secondary masking)      |
|  - Random Seed:      20261229                                        |
|  - Canonical Digest: sha256:8f31c9a20b4e7d91c520a44f...              |
|                                                                      |
|  After sealing:                                                      |
|  [●] Endpoints, covariates, and alpha cannot be edited in place.     |
|  [●] Any later change creates a visible Amendment or Post-Hoc Fork.  |
|  [●] Lock timestamp is appended to the immutable audit hash chain.   |
|                                                                      |
|  [ ] I confirm no post-hoc peeking informed the primary threshold.   |
|  Type "LOCK ANL-0104" to confirm: [ ______________________ ]         |
|                                                                      |
|                         [Cancel]   [Seal & Lock Preregistration]     |
+----------------------------------------------------------------------+
```

---

## 6. Component Hierarchy & TypeScript Contracts

```ts
export type AnalysisState =
  | 'draft'
  | 'exploratory'
  | 'prereg_review'
  | 'prereg_locked'
  | 'running'
  | 'completed'
  | 'amended_fork'
  | 'aborted'
  | 'published'
  | 'archived';

export interface PreregSeal {
  manifest_sha256: string;
  audit_chain_seq: number;
  sealed_at_iso: string;
  sealed_by_user_id: string;
  sealed_by_name: string;
  co_reviewer_name: string | null;
  declaration_confirmed: boolean;
  canonical_json_url: string;
  signature_algorithm: 'Ed25519-AuditChain';
}

export interface ProtocolAmendment {
  amendment_id: string;
  parent_analysis_id: string;
  child_analysis_id: string | null;
  kind: 'clarification' | 'sensitivity_addition' | 'post_hoc_deviation';
  rationale: string;
  changed_fields: Array<{ path: string; before_hash: string; after_hash: string }>;
  created_at_iso: string;
  author_name: string;
  signed_by_pi: boolean;
}

export interface AnalysisPreflightCheck {
  check_id: string;
  label: string;
  status: 'verified_present' | 'unknown' | 'conflicting' | 'failed';
  detail: string;
  blocking: boolean;
}

export interface AnalysisRecord {
  analysis_id: string; // e.g. "ANL-0104"
  title: string;
  state: AnalysisState;
  is_post_hoc: boolean;
  parent_analysis_id: string | null;
  parent_sweep_id: string | null;
  cohort_snapshot_id: string;
  cohort_family_count: number;
  k_threshold: number;
  test_denominator_m: number;
  alpha_q: number;
  random_seed: number;
  primary_hypothesis: string;
  secondary_hypotheses: string[];
  exclusion_rules: string[];
  stopping_rule: 'fixed_n_single_look' | 'group_sequential_obrien_fleming' | 'exploratory_none';
  unknown_policy_primary: 'exclude' | 'mice_impute';
  seal: PreregSeal | null;
  preflight_checks: AnalysisPreflightCheck[];
  amendments: ProtocolAmendment[];
  latest_run_id: string | null;
  updated_at_iso: string;
}
```

---

## 7. CSS & Tailwind v4 Styling Specs

```css
.analysis-locked-fieldset {
  background: #F8FAFC;
  border: 1px solid var(--line);
  border-left: 3px solid var(--portal-accent);
  border-radius: 6px;
}

.post-hoc-watermark {
  position: relative;
  overflow: hidden;
}
.post-hoc-watermark::before {
  content: "POST-HOC DEVIATION";
  position: absolute;
  top: 10px;
  right: -34px;
  transform: rotate(35deg);
  background: #FEF3C7;
  color: #92400E;
  font-family: "JetBrains Mono", monospace;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  padding: 2px 40px;
  border: 1px solid #D97706;
  pointer-events: none;
}

.lifecycle-step-rail {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 12px;
  background: var(--brand-50);
  border-right: 1px solid var(--line);
}
```

- Locked input fields display a subtle padlock glyph (`12px`) at the trailing edge, `aria-readonly="true"` (still focusable & copyable for screen readers, unlike `disabled`).
- Every amendment diff row uses `font-mono text-[12px] tabular-nums` with `#FEF2F2` removed / `#ECFDF5` added stripes.

---

## 8. Core User Interaction Flows

### Flow 1 — Drafting & Pre-Flight Validation
1. Researcher creates **New Analysis** from scratch or imports context from Pattern Observatory (`SWP-884`).
2. Stepper tracks completion across Steps 1–5; unsaved changes auto-save locally + server draft every `2.5s` with subtle `"Saved 12:04:11"` indicator.
3. Clicking **Run Pre-Flight** triggers `Checking k-anonymity` → `Auditing assumptions` → verifies min expected cell count, statistical power (≥ 0.80 recommended; advisory amber if lower), deterministic seed, and cohort immutability.
4. Blocking failures (e.g., mutable cohort tag `latest` instead of pinned snapshot, or missing `k` policy) prevent transitioning to `PREREG_LOCKED`.

### Flow 2 — Sealing & Co-Review
1. If workspace policy requires dual sign-off, PI submits to `PREREG_REVIEW` and assigns a reviewer; reviewer receives inbox notification with read-only protocol diff.
2. Once approved, PI completes the **Seal Preregistration Manifest** modal (checkbox + typed confirmation phrase `"LOCK ANL-0104"`).
3. Server writes canonical JSON, computes SHA-256 digest, appends to audit hash chain, and broadcasts SSE state update `analysis.sealed`.
4. All form fields immediately transition to read-only with padlock affordance and live `● SHA-256 Verified` badge.

### Flow 3 — Handling a Post-Lock Change (Amendment vs Fork)
1. User clicks any locked field's padlock or **+ Record Amendment**.
2. Choice modal separates:
   - **Clarification Addendum** (typo/prose only; does not change executable recipe hash)
   - **Sensitivity Fork** (adds secondary check alongside primary; keeps primary intact)
   - **Post-Hoc Deviation Fork** (changes primary test/alpha/covariate; spawns `ANL-0104-F1` permanently watermarked `POST-HOC DEVIATION` with backlink to sealed parent).

### Flow 4 — Executing & Tracking a Locked Run
1. Clicking **Run Locked** executes the exact signed manifest in an isolated worker (`POST /v1/research/analyses/{id}/runs`).
2. Thinking bar displays: `Verifying hashes` → `Scoping cohort` → `Checking k-anonymity` → `Bootstrapping` → `Adjusting FDR` → `Sealing recipe`.
3. Completion unlocks `[Compare vs Previous Run]` (File 13) and `[Pin Output to Report]` (File 17).

---

## 9. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty (0 analyses)** | Clean onboarding card showing a 3-step horizontal diagram (`Draft -> Prereg Lock -> Reproducible Run`), button `[Create First Analysis]`, and template starters (`MOI Association`, `Age-of-Onset`, `Penetrance Calibration`). |
| **Loading** | Skeleton stepper (8 circular placeholders) + shimmer protocol cards; never shifts layout width when seal badge mounts. |
| **Draft Unsaved Conflict** | If another tab edited the draft, displays non-destructive conflict modal: `[Keep Mine as Fork]` · `[Load Remote]` · `[Diff Changes]`. |
| **Hash Verification Mismatch** | **CRITICAL Red Banner (`#DC2626`)**: `"Manifest digest mismatch! Audit chain integrity check failed. Execution and report pinning are blocked."` with `[Inspect Audit Event]` and `[Contact Admin]`. |
| **Offline Mode** | Locked analyses remain fully readable from cache; editing drafts queues locally with `"Sync pending"` chip; locking and running are disabled offline. |
| **Reduced Motion** | Step transitions and lock-seal pulse disabled; modal appears instantaneously; spinner swaps to static progress ring + `%`. |
| **High Contrast** | `POST-HOC DEVIATION` badge renders crisp solid outline border with `ButtonText` instead of rotated watermark behind text. |

---

## 10. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `n` | New Analysis (on Index) |
| `[` / `]` | Previous / Next lifecycle step |
| `Cmd/Ctrl + S` | Force save Draft now |
| `Cmd/Ctrl + Shift + L` | Open Prereg Lock ceremony (when pre-flight passes) |
| `v` | Re-verify manifest SHA-256 against audit chain |
| `d` | Open Compare/Diff picker against sibling analysis |
| `r` | Run locked analysis |

### Accessibility Details
- Locked inputs use `aria-readonly="true"` + `aria-describedby` pointing to `"Locked by preregistration seal 8f31c9a20b on 2026-12-29."`
- Post-hoc warning is announced via real DOM heading/badge text, **never** only a CSS `::before` pseudo-element (the CSS diagonal watermark is strictly `aria-hidden="true"` decorative reinforcement paired with real DOM text chip).
- Typing confirmation inside Lock modal prevents accidental Enter-key submission; button `aria-disabled="true"` until phrase matches exact string.

---

## 11. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Audit chain verification | `GET /v1/admin/audit/verify` | Existing (Phase-3) | Backs the `● Audit Chain Intact` integrity badge |
| Async run SSE model | `GET /v1/runs/{run_id}/events` | Existing pattern | Reused event-envelope & `Last-Event-ID` resume contract |
| List analyses | `GET /v1/research/analyses` | Proposed | Filter by `state`, `cohort`, `post_hoc`, `q` |
| Create / update draft | `POST /v1/research/analyses` · `PATCH /v1/research/analyses/{id}` | Proposed | Rejects `PATCH` on `prereg_locked` with `409 ANALYSIS_LOCKED` |
| Pre-flight validation | `POST /v1/research/analyses/{id}/preflight` | Proposed | Runs dry k-anonymity + power + determinism checks |
| Seal preregistration | `POST /v1/research/analyses/{id}/lock` | Proposed | Body requires `{ confirmation_phrase, declaration: true }`; returns `PreregSeal` |
| Record amendment / fork | `POST /v1/research/analyses/{id}/amendments` | Proposed | Spawns child `ANL-XXXX-F1` for recipe-changing edits |
| Execute locked recipe | `POST /v1/research/analyses/{id}/runs` | Proposed | Accepts only sealed manifest hash; streams SSE progress |

---

## 12. Anti-Patterns & Guardrails

1. **NEVER** allow editing `alpha_q`, `test_family`, or `cohort_snapshot_id` in place after `PREREG_LOCKED` — even for admins.
2. **NEVER** hide aborted or null runs from the default Analyses index; survivorship bias destroys research auditability.
3. **NEVER** allow sealing an analysis pointing to a floating cohort alias (`latest`) — require an immutable snapshot hash.
4. **NEVER** visually style a `POST-HOC FORK` identically to a `PREREG_LOCKED` study; amber distinction must persist across tables, exports, and citations.
5. **NEVER** put a single-click "Lock" button without typed confirmation phrase and explicit peeking attestation.

---

## 13. QA Acceptance Checklist

- [ ] `PATCH` against a locked analysis returns `409 ANALYSIS_LOCKED` and UI guides user to Amendment/Fork flow.
- [ ] `manifest_sha256` matches client-computed canonical JSON digest independently (byte-for-byte reproducible).
- [ ] Hash-mismatch simulation triggers hard blocking red alert and disables `Run Locked` and `Pin to Report`.
- [ ] Post-hoc forks carry real DOM badge + parent reference link in both index and workspace views.
- [ ] Draft auto-save handles offline tabs and concurrent-tab edit conflicts without losing user text.

---

## 14. Tablet & Compact Workspace Wireframe (`768px–1023px`)

```text
+----------------------------------------------------------------------+
| <- Analyses  /  ANL-0104: PKD1 Penetrance       [● LOCKED]  [Menu v] |
| Manifest: 8f31c9a20b  [Copy]   |   Step: 6/8 Seal Verified           |
+----------------------------------------------------------------------+
| [● Protocol]  [● Cohort]  [● Stats]  [● Pre-Flight]  [● Seal]  [Run] |
+----------------------------------------------------------------------+
|  HYPOTHESIS & ENDPOINTS  (Read-only · Locked by seal 8f31c9a20b)     |
|  +----------------------------------------------------------------+  |
|  | H1 (Primary): PKD1 AD carriers show OR > 2.5 for renal cyst    |  |
|  | by age 40 vs non-carriers.                                     |  |
|  | Secondary: S1 sex-stratified | S2 Unknown (◌) MICE m=5         |  |
|  +----------------------------------------------------------------+  |
|                                                                      |
|  SEAL & AMENDMENT LEDGER (Accordion)                                 |
|  [v] ● SHA-256 Verified · Audit seq #4,182 -> #4,188                 |
|  [>] Deviation Watch · 0 mutations · 1 active fork (ANL-0104-F1)     |
|  [>] Pre-Flight Checks · 3 passed · 1 advisory (◌ no ext. cohort)    |
+----------------------------------------------------------------------+
| [Verify Hash]          [Create Fork]          [Run Locked Recipe]    |
+----------------------------------------------------------------------+
```

---

## 15. Canonical Preregistration Manifest JSON Schema

The client and server both canonicalize this exact structure (`RFC 8785` sorted keys, UTF-8, no trailing whitespace) before computing `manifest_sha256`:

```json
{
  "analysis_id": "ANL-0104",
  "schema_version": "1.0.0",
  "cohort_snapshot_id": "gih-coh-2026.12",
  "cohort_snapshot_sha256": "99d1f4c7a08e2311b0c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9012345678902ab",
  "k_threshold": 5,
  "secondary_suppression": true,
  "parent_sweep_id": "SWP-884",
  "test_family": "firth_logistic",
  "correction": "benjamini_hochberg",
  "alpha_q": 0.05,
  "test_denominator_m": 1248,
  "unknown_policy_primary": "exclude",
  "unknown_policy_sensitivity": ["mice_impute_m5"],
  "conflict_policy": "exclude_primary_log_sensitivity",
  "stopping_rule": "fixed_n_single_look",
  "random_seed": 20261229,
  "primary_hypothesis": "PKD1 AD carriers show OR > 2.5 for renal cyst by age 40 vs non-carriers.",
  "exclusion_rules": ["exclude_conflicting_moi_pedigrees"],
  "declaration_no_peeking": true
}
```

### Independent Client Verification Algorithm
1. Fetch canonical JSON bytes from `seal.canonical_json_url`.
2. Hash locally via `crypto.subtle.digest('SHA-256', bytes)`.
3. Compare against `seal.manifest_sha256` AND `audit_chain_seq` returned by `GET /v1/admin/audit/verify`.
4. Only when **all three agree** does the shield pill display `● SHA-256 Verified`.

---

## 16. State-Transition Guard Matrix (Allowed Actions per State)

| State | Edit Fields | Delete | Lock | Execute | Fork | Pin to Report |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| `DRAFT` | Yes | Soft | If pre-flight OK | No (draft only) | Yes | No |
| `EXPLORATORY` | Yes | Soft | Convert to Draft | Yes (unsealed) | Yes | Watermarked only |
| `PREREG_REVIEW` | Reviewer comment | No | PI after approve | No | Yes | No |
| `PREREG_LOCKED` | **BLOCKED (409)** | **No** | Sealed | **Yes (exact)** | Yes (new child) | Ready after run |
| `RUNNING` | **BLOCKED** | **No** | Sealed | Cancel only | Yes | No |
| `COMPLETED` | **BLOCKED** | Archive only | Sealed | Repro run | Yes | **Yes (`●`)** |
| `AMENDED_FORK` | **BLOCKED** (if locked) | Archive only | Fork seal | Yes | Yes | **Yes (`◐` Post-Hoc)** |
| `ABORTED` | **BLOCKED** | Archive only | Sealed | Retry same hash | Yes | No |
| `PUBLISHED` | **BLOCKED** | **No** | Sealed | Repro only | Yes | Published |

---

## 17. Draft Auto-Save & Optimistic Concurrency Reducer

```ts
export type DraftSyncState =
  | { status: 'clean'; lastSavedIso: string; etag: string }
  | { status: 'dirty'; pendingSinceMs: number }
  | { status: 'saving'; attempt: number }
  | { status: 'saved'; lastSavedIso: string; etag: string }
  | { status: 'conflict'; localDraft: Partial<AnalysisRecord>; remoteEtag: string }
  | { status: 'offline_queued'; queuedAtIso: string };
```

- Every `PATCH /v1/research/analyses/{id}` sends `If-Match: <etag>`.
- `412 Precondition Failed` moves reducer into `status: 'conflict'` without clobbering user input, opening the 3-way merge modal (`[Keep Mine as Fork]`, `[Load Remote]`, `[Diff Changes]`).
- On `window.beforeunload`, warns only if `status === 'dirty' || status === 'saving'`.

---

## 18. Microcopy Deck & Governance Rationale

| Situation | Copy |
| :--- | :--- |
| Pre-flight advisory on low power | `"Estimated statistical power is 0.64 for OR=2.5 (below recommended 0.80). Null results may be inconclusive. You may still lock with rationale."` |
| Confirmation phrase mismatch | `"Phrase does not match exactly. Type LOCK ANL-0104 (uppercase) to enable sealing."` |
| Fork creation tooltip | `"Creating a fork preserves ANL-0104 untouched and permanently tags the new child analysis as POST-HOC DEVIATION."` |
| External replication missing | `"◌ No external replication cohort attached yet. Add one anytime as a linked follow-up analysis."` |

---

## 19. E2E Test Matrix & Audit Checkpoints

1. **Full Lock Ceremony:** Complete Steps 1–5 → pass pre-flight → open modal → verify button disabled until checkbox + exact phrase `"LOCK ANL-0104"` → confirm → assert `PATCH` returns `409 ANALYSIS_LOCKED` and all inputs carry `aria-readonly="true"`.
2. **Fork-on-Deviation:** Click locked `alpha_q` field → choose **Post-Hoc Deviation Fork** → assert child ID `ANL-0104-F1` renders real DOM amber chip `POST-HOC DEVIATION` and parent `ANL-0104` remains bit-identical.
3. **Client Hash Tamper Test:** Intercept canonical JSON response in Playwright and flip 1 byte → assert hard red `#DC2626` alert fires and disables `Run Locked` and `Pin to Report`.
4. **Concurrent Tab Conflict:** Open draft in two browser contexts → save tab A → edit tab B → assert `412` conflict modal preserves both edits losslessly.
