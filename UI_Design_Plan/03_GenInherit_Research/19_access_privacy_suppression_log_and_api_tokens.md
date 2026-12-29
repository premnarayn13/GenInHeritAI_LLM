# 19 — Access, Privacy Budget, Suppression Log & API Tokens

**Portal:** GenInherit Research (`03_GenInherit_Research`)  
**Route:** `/research/governance` (tabs: `?tab=access|privacy|suppressions|tokens|audit`)  
**Ideology:** *"The Cohort Observatory — Every number has a recipe, and no individual is ever visible."*  
**Compact Base Density:** `14px` body (`Inter` / `IBM Plex Sans`), `JetBrains Mono` (`tabular-nums`)  
**Portal Accent:** `--portal-accent: #2D3A8C` · `--portal-accent-bright: #4F46E5` · `--portal-soft: #EEF0FC`

---

## 1. Purpose & Trust-by-Verification Architecture

The **Governance & Access** hub makes GenInherit Research's privacy guarantees **observable, quantifiable, and tamper-evident** — not buried inside a legal PDF nobody reads. It serves both individual researchers (managing scoped API tokens, checking remaining privacy/sweep budget, understanding why a query was suppressed) and PI/DPO reviewers (auditing suppression telemetry, rotating keys, verifying the immutable SHA-256 audit chain).

Five pillars live under one tab bar:
1. **Access & Cohort Roles:** RBAC matrix showing exact granted scopes (`cohort:agg_read`, `sweep:run`, `prereg:lock`, `bundle:export`, `code:sandbox`), active IRB/DUA expiration countdowns, and privacy-pledge attestation status.
2. **Privacy Budget & k-Anonymity Policy:** Workspace minimum `k` threshold (`k >= 5` default, configurable stricter up to `k >= 20`), optional Differential Privacy `(ε, δ)` query budget gauge (for adaptive iterative queries), and hourly sweep rate limits.
3. **Suppression Log:** Transparent, searchable ledger of every masked cell, secondary margin mask, differencing-attack block (`ΔN < k`), and blocked sandbox SQL probe — **metadata only, zero leaked values or identities**.
4. **API Tokens & Service Keys:** Scoped, short-lived Bearer tokens (`gr_live_...`), reveal-once generation modal, IP/CIDR allowlist, last-used telemetry, instant revocation, and copyable `curl` / Python SDK snippets.
5. **Audit Chain Verifier:** Live visual check backed by Phase-3's real `GET /v1/admin/audit/verify` endpoint proving sequential hash integrity from genesis block to head.

---

## 2. Desktop Wireframe — Privacy Budget & Suppression Log (1440px)

```text
+----------------------------------------------------------------------------------------------------+
| [=] GenInherit Research / Governance    [Access] [Privacy] [● Suppressions] [API Tokens] [Audit]   |
| Policy: k>=5 STRICT | DP Budget: ε=1.84 / 4.00 used | Chain: ● INTACT (#4,188) | DUA exp: 142d     |
+----------------------------------------------------------------------------------------------------+
| SUMMARY KPI CARDS                                                                                  |
| +---------------------+ +---------------------+ +---------------------+ +------------------------+ |
| | k-Anonymity Floor   | | DP Budget (ε, 30d)  | | Suppressions (7d)   | | Blocked Probes (7d)    | |
| | k >= 5  (locked)    | | 1.84 / 4.00 (46%)   | | 184 cells masked    | | 7 non-punitive blocks  | |
| | 2ndary mask: ● ON   | | [███████░░░░░]      | | 142 1° / 42 2°      | | 5 SQL / 2 Diff ΔN<k    | |
| +---------------------+ +---------------------+ +---------------------+ +------------------------+ |
+----------------------------------------------------------------------------------------------------+
| SUPPRESSION & GUARDRAIL LEDGER (Filter: [All 191] [1° k<5] [2° Margin] [Diff ΔN<k] [SQL Blocked])  |
| Search event code, surface, actor role, date...                                    [Export CSV*]   |
| -------------------------------------------------------------------------------------------------- |
| TIMESTAMP (UTC)    EVENT CODE                  SURFACE         REASON                 COUNT  ACTOR |
| -----------------  --------------------------  --------------  ---------------------  -----  ----- |
| 2026-12-29 12:04Z  CELL_PRIMARY_SUPPRESSED     Patterns/SWP884 cell < k (k>=5)         10    role  |
| 2026-12-29 12:04Z  CELL_SECONDARY_SUPPRESSED   Patterns/SWP884 margin disclosure       4    role  |
| 2026-12-29 11:51Z  SANDBOX_ROW_ACCESS_DENIED   Code Studio     raw table ref blocked   1    pi    |
| 2026-12-29 11:32Z  DIFF_BELOW_K_BLOCKED        Compare/Diff    |A Δ B| < k (policy)    1    anlst |
| 2026-12-29 10:15Z  PROMPT_ID_SCRUBBED          Copilot         IND token redacted      1    anlst |
| 2026-12-28 22:09Z  BUNDLE_GATE_WARN_DISCLOSED  Reports/RPT014  post-hoc fork tagged    1    pi    |
| -------------------------------------------------------------------------------------------------- |
| *Exported CSV contains metadata counts and event codes only — zero suppressed numbers or row IDs.  |
+----------------------------------------------------------------------------------------------------+
| Expanded Event Detail (2026-12-29 11:32Z · DIFF_BELOW_K_BLOCKED)                                   |
|  Rule: compare_symmetric_diff_guard   |  Policy k: 5   |  Action: Payload stripped (0 deltas sent) |
|  Audit seq: #4,185  |  Prev hash: sha256:9b21..44a0  |  User impact: Friendly guidance banner      |
|  Remediation link: [View Compare Privacy Policy]   [Mark Reviewed (DPO)]                           |
+----------------------------------------------------------------------------------------------------+
```

---

## 3. API Tokens Tab Wireframe (`?tab=tokens`)

```text
+----------------------------------------------------------------------------------------------------+
| API TOKENS & PROGRAMMATIC ACCESS                                              [+ Create API Token] |
| Base URL: https://api.geninherit.local/v1/research   |   Auth: Authorization: Bearer <token>       |
+----------------------------------------------------------------------------------------------------+
| TOKEN NAME              PREFIX          SCOPES                      EXPIRES     LAST USED  ACTION  |
| ----------------------  --------------  --------------------------  ----------  ---------  ------- |
| ci-repro-runner         gr_live_9f2a..  analyses:read, repro:run    2027-03-01  4m ago     [Revoke]|
| notebook-sdk-local      gr_live_44c1..  cohort:agg, sweep:run       2027-01-15  2h ago     [Revoke]|
| report-pdf-builder      gr_live_a01b..  reports:render              2026-12-28  expired    [Delete]|
+----------------------------------------------------------------------------------------------------+
| +------------------------------------------------------------------------------------------------+ |
| | REVEAL-ONCE TOKEN CREATED (shown ONLY now — copy immediately)                                  | |
| | gr_live_7b1e90a4c2d8f11e_***********************************   [Copy Token]  [Copy curl Test]  | |
| | Scopes: cohort:agg_read, sweep:run  |  IP Allow: 10.0.0.0/8  |  Expires: 2027-02-28 (60d)      | |
| | [x] I have stored this token securely in my secret manager.              [Close Permanently]   | |
| +------------------------------------------------------------------------------------------------+ |
+----------------------------------------------------------------------------------------------------+
```

---

## 4. Access & Roles Capability Matrix (`?tab=access`)

| Capability / Scope | `viewer` (Auditor) | `analyst` (Researcher) | `pi` (Principal Investigator) | `dpo` (Privacy Officer) |
| :--- | :-: | :-: | :-: | :-: |
| Browse k-masked aggregates (`cohort:agg_read`) | `●` | `●` | `●` | `●` |
| Run Pattern Observatory sweeps (`sweep:run`) | `○` | `●` | `●` | `○` |
| Draft & execute Analyses (`analysis:write`) | `○` | `●` | `●` | `○` |
| Seal Preregistration Lock (`prereg:lock`) | `○` | `◐` (co-rev) | `●` | `○` |
| Execute Code Studio Sandbox (`code:sandbox`) | `○` | `●` | `●` | `○` |
| Export Journal Repro Bundles (`bundle:export`) | `○` | `●` (gated) | `●` | `●` |
| Raise stricter `k` policy (`policy:tighten`) | `○` | `○` | `◐` | `●` |
| Lower `k` below workspace floor | **Blocked** | **Blocked** | **Blocked** | **Blocked** (sysadmin + IRB) |
| Read Suppression Log metadata (`audit:read`) | `●` | Own only | Workspace | All |

---

## 5. Exact CSS & Tailwind v4 Specs

```css
/* src/styles/research-governance.css */
.privacy-budget-meter {
  height: 10px;
  width: 100%;
  border-radius: 999px;
  background: var(--brand-50);
  border: 1px solid var(--line);
  overflow: hidden;
}
.privacy-budget-fill {
  height: 100%;
  border-radius: 999px;
  background: var(--status-ok);
  transition: width 240ms ease;
}
.privacy-budget-fill[data-tier="warn"]   { background: #D97706; } /* >= 75% consumed */
.privacy-budget-fill[data-tier="danger"] { background: #DC2626; } /* >= 90% consumed */

.suppression-event-badge {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 2px 7px;
  border-radius: 4px;
  font-family: "JetBrains Mono", monospace;
  font-size: 11px;
  font-weight: 500;
}
.suppression-event-badge[data-severity="routine"] {
  background: #F2F7FE;
  color: #1252B8;
  border: 1px solid #C9DEFB;
}
.suppression-event-badge[data-severity="guardrail"] {
  background: #FFFBEB;
  color: #92400E;
  border: 1px solid #D97706;
}
.suppression-event-badge[data-severity="security"] {
  background: #FEF2F2;
  color: #991B1B;
  border: 1px solid #DC2626;
}

.reveal-once-token-box {
  background: #EEF0FC;
  border: 1.5px solid var(--portal-accent);
  border-radius: 8px;
  padding: 14px;
  font-family: "JetBrains Mono", monospace;
}

.audit-chain-block {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border: 1px solid var(--line);
  border-radius: 6px;
  background: var(--surface);
  font-family: "JetBrains Mono", monospace;
  font-size: 12px;
}
```

---

## 6. Component Hierarchy & TypeScript Contracts

```ts
export type SuppressionEventCode =
  | 'CELL_PRIMARY_SUPPRESSED'
  | 'CELL_SECONDARY_SUPPRESSED'
  | 'DIFF_BELOW_K_BLOCKED'
  | 'SANDBOX_ROW_ACCESS_DENIED'
  | 'PROMPT_ID_SCRUBBED'
  | 'BUNDLE_GATE_BLOCKED'
  | 'BUNDLE_GATE_WARN_DISCLOSED'
  | 'DP_BUDGET_THROTTLED';

export type ResearchScope =
  | 'cohort:agg_read'
  | 'sweep:run'
  | 'analysis:write'
  | 'prereg:lock'
  | 'code:sandbox'
  | 'model:read'
  | 'reports:render'
  | 'bundle:export'
  | 'repro:run'
  | 'audit:read';

export interface PrivacyBudgetStatus {
  k_floor: number;
  secondary_suppression_enabled: true; // locked true invariant
  dp_enabled: boolean;
  epsilon_used: number;
  epsilon_limit: number;
  delta_bound: number;
  window_reset_iso: string;
  sweeps_used_hr: number;
  sweeps_limit_hr: number;
  tier: 'ok' | 'warn' | 'danger';
}

export interface SuppressionLogEntry {
  event_id: string;
  timestamp_iso: string;
  event_code: SuppressionEventCode;
  severity: 'routine' | 'guardrail' | 'security';
  surface: 'patterns' | 'compare' | 'code_studio' | 'copilot' | 'reports' | 'api';
  resource_ref: string; // e.g., "SWP-884" (never patient ID)
  reason_summary: string;
  suppressed_count: number; // how many cells masked, NOT their values!
  actor_role: 'viewer' | 'analyst' | 'pi' | 'dpo' | 'service_token';
  audit_seq: number;
  prev_hash_short: string;
  reviewed_by_dpo: boolean;
}

export interface ResearchApiToken {
  token_id: string;
  name: string;
  prefix: string; // e.g. "gr_live_9f2a"
  scopes: ResearchScope[];
  ip_allowlist: string[];
  created_at_iso: string;
  expires_at_iso: string;
  last_used_at_iso: string | null;
  status: 'active' | 'expired' | 'revoked';
}

export interface AuditChainVerifyResponse {
  intact: boolean;
  head_sequence: number;
  head_hash: string;
  verified_records: number;
  checked_at_iso: string;
  first_broken_seq: number | null;
}
```

---

## 7. Core User Interaction Flows

### Flow A — Creating & Safely Displaying a Reveal-Once API Token
1. User clicks **[+ Create API Token]**, sets descriptive name, picks **minimum least-privilege scopes**, sets max expiration (default `60 days`, hard cap `90 days` by policy), and optional CIDR allowlist.
2. Submitting calls `POST /v1/research/tokens`; plaintext token returns **once** inside `.reveal-once-token-box`.
3. `[Close Permanently]` remains disabled until user copies token or checks `"I have stored this token securely in my secret manager."`
4. Server stores only `Argon2id` / `SHA-256` hash + non-secret `prefix`. Reloading the page can never re-reveal plaintext.

### Flow B — Revoking a Compromised Token
1. User clicks `[Revoke]` -> lightweight confirmation showing `last_used_at` and active scopes.
2. Revocation takes effect immediately (cache bust + SSE `token.revoked` event) and logs entry in Audit Chain (`TOKEN_REVOKED`).

### Flow C — Investigating a DP Budget Warning (`>= 75%` consumed)
1. Persistent top-shell privacy meter shifts from teal (`#0D9488`) to amber (`#D97706`) with tooltip `"1.84 / 4.00 ε used in 30d window"`.
2. Clicking meter deep-links straight to `/research/governance?tab=privacy` showing top consumers *by analysis/sweep ID* (never exposing secret queries).
3. At `100%` (`4.00 / 4.00`), adaptive sweeps gracefully throttle with exact reset countdown; previously **sealed** analyses and cached reports remain fully readable.

### Flow D — Verifying the Cryptographic Audit Chain
1. On `?tab=audit`, user clicks **[Verify Full Chain Now]**.
2. Calls Phase-3 `GET /v1/admin/audit/verify`; streams progress through genesis block → head `#4,188`.
3. Shows teal **`● INTACT`** certificate with timestamp, verified record count, and copyable head hash; if `intact === false`, locks down bundle exports with red `#DC2626` incident banner.

---

## 8. Complete State Matrix

| State | Visual & Behavioral Specification |
| :--- | :--- |
| **Empty Tokens List** | Clean card with SDK snippet (`pip install geninherit-research`) + `[Create First Token]`. |
| **DUA / IRB Expiring (`<= 14d`)** | Persistent amber banner at portal top with countdown and `[Request Renewal]` workflow link. |
| **DP Budget Exhausted (`100%`)** | Red meter fill + clear non-punitive pause on new adaptive sweeps; read-only exploration of sealed snapshots unaffected. |
| **Audit Chain Broken** | Full-width `#DC2626` alert banner pinning `first_broken_seq`; disables Journal Bundle export (`File 17`) until DPO/Admin clears. |
| **Token Expired / Revoked** | Row dims gracefully (`opacity: 0.65`) with explicit `expired` / `revoked` text badge and `[Rotate]` CTA. |
| **Offline Mode** | Displays last verified audit hash & cached suppression summary with timestamp; token creation/revocation disabled. |
| **Reduced Motion** | Budget bar width changes snap immediately without 240ms transition. |

---

## 9. Keyboard Shortcuts & WCAG 2.2 AA Rules

| Shortcut | Action |
| :--- | :--- |
| `1` – `5` | Switch governance tab (`Access`, `Privacy`, `Suppressions`, `Tokens`, `Audit`) |
| `/` | Filter Suppression Log |
| `t` | Open Create API Token modal (on Tokens tab) |
| `v` | Trigger Audit Chain verification (on Audit tab) |
| `Esc` | Dismiss modal (except Reveal-Once box requires acknowledgement checkbox first) |

- **Non-Punitive Tone:** Guardrail events are framed clearly as privacy-preserving engineering (`"1 cell masked to protect k>=5"`), never intimidating surveillance language.
- **High-Contrast Token Reveal:** Prefix + secret live in crisp `JetBrains Mono` (`#0F1B2D` on `#EEF0FC` = **15.1:1** contrast) with `select-all` click behavior.
- **Copy Feedback:** Button announces `"API token copied to clipboard"` via `aria-live="polite"` (without reading the secret itself!).

---

## 10. Backend API & Research-Service Mappings

| Concern | Endpoint | Status | Notes |
| :--- | :--- | :--- | :--- |
| Auth JWT login/refresh | `POST /v1/auth/token` · `POST /v1/auth/refresh` | Existing (Phase-3) | Verified Bearer JWT enforcement |
| Current user & scopes | `GET /v1/me` | Existing (Phase-3) | Returns authenticated identity & role claims |
| Audit chain verify | `GET /v1/admin/audit/verify` | Existing (Phase-3) | Directly powers `?tab=audit` integrity verifier |
| Jobs inspection | `GET /v1/admin/jobs` | Existing (Phase-3) | Monitors background governance/eval jobs |
| Privacy budget status | `GET /v1/research/governance/privacy-budget` | Proposed | Returns `k_floor`, `(ε, δ)` usage, sweep rate limit |
| Suppression log query | `GET /v1/research/governance/suppressions` | Proposed | Paginated metadata-only events |
| Mark DPO reviewed | `POST /v1/research/governance/suppressions/{id}/review` | Proposed | Requires `dpo` role |
| Token CRUD & revoke | `GET/POST/DELETE /v1/research/tokens` | Proposed | Plaintext emitted strictly once on `201 Created` |

---

## 11. Anti-Patterns & Guardrails

1. **NEVER** store or display plaintext API tokens after the initial creation response.
2. **NEVER** show the *suppressed numeric count* (e.g., `"n=2 suppressed"`) inside the Suppression Log — record only `"cell < k (k>=5)"` and *how many cells* were masked!
3. **NEVER** echo raw forbidden SQL literals or scrubbed patient IDs inside the Suppression Log description.
4. **NEVER** allow any UI button to lower `k` below the system hard floor without out-of-band governance approval.
5. **NEVER** copy secret tokens into `localStorage`, URL params, or browser console telemetry.

---

## 12. QA Acceptance Checklist

- [ ] Reveal-once token cannot be fetched a second time after closing the creation dialog.
- [ ] Revoked token returns `401 Unauthorized` immediately on next Bearer request.
- [ ] Suppression Log displays zero suppressed values and zero raw identifiers across UI and CSV export.
- [ ] Audit Chain tab reflects real `GET /v1/admin/audit/verify` response and handles `intact: false` cleanly.
- [ ] DP budget meter updates color + text label at `75%` and `90%` thresholds.
- [ ] Copy-token live region confirms copy without announcing secret characters to screen readers.

---

## 13. Audit Chain Verifier Sub-View Wireframe (`?tab=audit`)

```text
+----------------------------------------------------------------------------------------------------+
| CRYPTOGRAPHIC AUDIT CHAIN VERIFIER (Backed by GET /v1/admin/audit/verify)                          |
+----------------------------------------------------------------------------------------------------+
| Status: ● INTACT   |   Head Seq: #4,188   |   Verified Records: 4,188   |   Checked: 12:19:02Z     |
| Head Hash: sha256:c4a89012f3d4e5a6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8991a  [Copy]         |
+----------------------------------------------------------------------------------------------------+
| RECENT VERIFIED CHAIN BLOCKS (Genesis #0001 -> Head #4,188)                                        |
|  [#4,188] 12:14Z  BUNDLE_GATE_CHECKED      prev:a91b..03d1  hash:c4a8..991a  ● linked              |
|  [#4,187] 12:04Z  ANALYSIS_PREREG_LOCKED   prev:8e20..11fc  hash:a91b..03d1  ● linked              |
|  [#4,186] 12:04Z  SWEEP_FDR_SEALED         prev:9b21..44a0  hash:8e20..11fc  ● linked              |
|  [#4,185] 11:32Z  DIFF_BELOW_K_BLOCKED     prev:44c9..8b12  hash:9b21..44a0  ● linked              |
|  [#4,184] 11:51Z  SANDBOX_ROW_ACCESS_DEN.  prev:0d32..77aa  hash:44c9..8b12  ● linked              |
+----------------------------------------------------------------------------------------------------+
| [Verify Full Chain Now]        [Download Audit Proof JSON]        [View Retention Policy (7 yrs)]  |
+----------------------------------------------------------------------------------------------------+
```

---

## 14. Privacy Budget & Policy Card Wireframe (`?tab=privacy`)

```text
+----------------------------------------------------------------------+
| WORKSPACE PRIVACY & DIFFERENTIAL PRIVACY POLICY                      |
| -------------------------------------------------------------------- |
| Minimum k-Anonymity Floor     [ 5 ]  (System hard floor: 5)          |
| Secondary Margin Suppression  [● LOCKED ON] (cannot be disabled)     |
| Adaptive DP Query Budget      ε = 1.84 / 4.00   δ = 1e-6             |
|   [███████████░░░░░░░░░░░░░]  46% consumed · Resets in 16 days       |
| Sweep Rate Limit              12 / 50 runs/hr                        |
| -------------------------------------------------------------------- |
| Top ε Consumers (by resource ID — no queries revealed):              |
|  • SWP-884   (Patterns)       ε = 0.62                               |
|  • SWP-879   (Patterns)       ε = 0.48                               |
|  • NB-PKD1   (Code Studio)    ε = 0.41                               |
|  • PL-204    (Copilot Sweep)  ε = 0.33                               |
| -------------------------------------------------------------------- |
| DPO Only: [Tighten k Floor (5 -> 10)] (requires change rationale)    |
+----------------------------------------------------------------------+
```

---

## 15. Token Creation Modal Spec & Copyable SDK Snippets

Once created, the reveal-once box displays two ready-to-copy snippets using a placeholder `$GENINHERIT_TOKEN` env var (never hardcoding secrets inside code snippets!):

```bash
# Quick health & scope check (curl)
curl -sS https://api.geninherit.local/v1/me \
  -H "Authorization: Bearer $GENINHERIT_TOKEN"
```

```python
# Research Python SDK
import os, geninherit_research as gr
client = gr.Client(token=os.environ["GENINHERIT_TOKEN"])
print(client.privacy_budget())
```

### Token Security Rules
- Prefix format `gr_live_<8hex>` identifies token safely in logs without exposing secret entropy.
- Expiration presets: `7d` (CI smoke), `30d`, `60d` (default), `90d` (hard maximum; no `"Never expire"` option allowed!).
- Optional CIDR allowlist (`10.0.0.0/8`, `192.168.1.0/24`) validated strictly on save.
- Scope picker groups dangerous scopes (`prereg:lock`, `bundle:export`) with subtle indigo lock badge and requires confirmation if > 3 scopes checked.

---

## 16. Governance Mobile / Tablet Adaptations (`< 1024px`)

- KPI cards render as a `2×2` grid (`160px+` min card width) at `360px`–`767px`.
- Suppression Log switches from 6-column table to compact expandable cards highlighting **Event Code**, **Surface**, **Masked Count**, and **UTC Timestamp**.
- Token revocation requires a clear 2-step slide/confirm button on touch devices (`>= 44×44px` hit target) to prevent accidental taps.

---

## 17. Automated Governance Security & Privacy Tests

1. **Zero Secret Persistence Test:** Create token → reload page → inspect DOM, `localStorage`, `sessionStorage`, IndexedDB, and network GET response → assert plaintext secret appears **nowhere** after initial `201`.
2. **Suppression Log Non-Leak Test:** Trigger `CELL_PRIMARY_SUPPRESSED` for a synthetic cell with true count `3`; assert neither UI DOM nor exported CSV contains integer `3` in the event row.
3. **Never-Expire Guard:** Attempt `POST /v1/research/tokens` with `expires_in_days: 365` → assert `422` validation error capped at `90` days.
4. **Tampered Audit Chain Test:** Mock `GET /v1/admin/audit/verify` returning `{ intact: false, first_broken_seq: 4186 }` → assert red banner blocks Journal Bundle export across File 17.
5. **Scope Enforcement Test:** Authenticate as `viewer` role → assert `[+ Create API Token]`, `[Tighten k Floor]`, and `[Run Sweep]` render disabled with clear role explanation tooltip.

---

## 18. Detailed Governance Component Props & RBAC Hook Contract

```ts
export interface PrivacyMeterProps {
  budget: PrivacyBudgetStatus;
  compact?: boolean; // true inside persistent top shell
  onInspect: () => void;
}

export interface SuppressionTableProps {
  entries: SuppressionLogEntry[];
  activeFilter: SuppressionEventCode | 'all';
  onFilterChange: (filter: SuppressionTableProps['activeFilter']) => void;
  onMarkReviewed: (eventId: string) => Promise<void>;
  canMarkReviewed: boolean; // true strictly for DPO role
}

export interface TokenCreatePayload {
  name: string;
  scopes: ResearchScope[];
  expires_in_days: 7 | 30 | 60 | 90;
  ip_allowlist: string[];
}

export interface AuditChainPanelProps {
  verification: AuditChainVerifyResponse | null;
  verifying: boolean;
  onVerifyNow: () => void;
  onDownloadProof: () => void;
}
```

### Alerting Thresholds & Calm Escalation Ladder
| Metric | Normal (`●` Teal) | Warning (`◐` Amber) | Critical (`×` Red) |
| :--- | :--- | :--- | :--- |
| DP Budget (`ε`) | `< 75%` consumed | `75% – 89%` consumed | `>= 90%` / `100%` throttled |
| DUA / IRB Expiry | `> 30` days left | `15 – 30` days left | `<= 14` days left |
| Blocked Probes / hr | `0 – 2` routine | `3 – 9` elevated (guidance) | `>= 10` (DPO review flag) |
| Audit Chain Integrity | `intact === true` | unreachable (offline cache) | `intact === false` (exports locked) |
| Token Expiry | `> 14` days left | `<= 14` days left | expired / revoked |

### Exported Suppression CSV Column Contract (Guaranteed Zero-Value-Leak)
Exact allowed columns: `event_id,timestamp_utc,event_code,severity,surface,resource_ref,suppressed_count,actor_role,audit_seq,prev_hash_short,reviewed_by_dpo`.  
Notice: **NO** `raw_count`, **NO** `query_text`, **NO** `user_email`, **NO** `family_id`, **NO** `patient_id`.

### Cross-Portal Governance Touchpoints
- **Top Shell Meter:** Clicking `[k>=5 · ε=1.84/4]` on *any* Research page deep-links directly to `/research/governance?tab=privacy`.
- **Bundle Gate Hook:** File 17 calls `GET /v1/admin/audit/verify` before permitting `"Journal-Ready"` bundle sealing.
- **Session Expiry UX:** `401` on expired token triggers clean re-auth modal without discarding Code Studio or Draft Analysis buffers.
