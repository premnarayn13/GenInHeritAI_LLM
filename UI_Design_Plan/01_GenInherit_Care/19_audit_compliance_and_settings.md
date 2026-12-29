# 19 — Audit, Compliance, Security & Settings

```text
==============================================================================================================
 DOCUMENT : 19_audit_compliance_and_settings.md
 PORTAL   : GenInherit Care (Clinician & Admin Mode — /care/audit & /care/settings)
 IDEOLOGY : "The Case Room" — every clinical action is cryptographically verifiable, calm & configurable.
 THEME    : Calm clinical-grade blue & white | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : GET /v1/admin/audit/verify (BLAKE2b chain), GET /v1/admin/jobs, GET /v1/me, POST /v1/auth/refresh
            F105 audit_logger | AES-256-GCM encryption at rest | RS256 15m JWT + refresh rotation
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Governance Mental Model & Design Stance

In a clinical-grade genomic workspace, **trust requires receipts**. The **Audit & Compliance** (`/care/audit`) and **Settings** (`/care/settings`) workspaces turn GenInherit's cryptographic backend guarantees into calm, legible, one-glance confidence:

1. **Verifiable Integrity (BLAKE2b Hash Chain).** Every sensitive event — login, family view, run execution, export, ingestion commit, rejection, release, revoke, and Decision Journal note — appends an entry chained via **BLAKE2b** (`app/orchestrator/audit.py`, `F105`). Admins can press **`Verify Hash Chain`** (`GET /v1/admin/audit/verify`) and see a crisp green-teal verification badge or pinpoint the exact broken sequence index immediately.
2. **Encryption & Auth Transparency.** Settings and Compliance clearly summarize active protections (`AES-256-GCM` payload encryption, `RS256` 15-minute access tokens, opaque refresh rotation, MFA status, 15-minute configurable Care idle auto-lock) without leaking secrets, keys, or PHI.
3. **Calm Personal Ergonomics.** Clinicians tailor density (`Compact` vs `Comfortable`), default Copilot mode (`Quick` / `Deep` / `Explain-steps`), notification digests, date/unit formats, language preference (i18n keys: English live, Tamil & Hindi planned), and review the keyboard shortcut directory.

---

## 2. High-Fidelity ASCII Wireframes

### 2.1 Audit & Compliance Page (`/care/audit`)

```text
+------------------------------------------------------------------------------------------------------------+
| TOP BAR: [GenInherit] [All Authorized Families v] [Role: ADMIN · CLINICIAN]  [SYNTHETIC DATA] [Lock Now]  |
+------------+-----------------------------------------------------------------------+-----------------------+
| SIDEBAR    | AUDIT & COMPLIANCE — Cryptographic Activity Log & Job Health          | ENTRY DETAIL (360px)  |
|            | --------------------------------------------------------------------- | [X] Close             |
| Admin      | +-- BLAKE2b INTEGRITY HERO BANNER (status-ok / status-danger) -------+|                       |
| >Audit     | | 🛡️  HASH CHAIN VERIFIED   Last check: 2026-04-12 09:12:44 UTC      || AUDIT ENTRY #4,812    |
|  Settings  | | Entries checked: 4,812 · Head hash: 7c3a90f2…e4b1  · Breaks: 0     || --------------------- |
|            | |                                 [⟳ Verify Chain Now] [Export Pack] || Action: ING_COMMIT    |
|            | +--------------------------------------------------------------------+| Actor : usr_01j8…     |
|            |                                                                       | Role  : CLINICIAN     |
|            | TABS: [* Audit Trail *]  [ Background Jobs (3) ]  [ Security Posture ]| Family: FAM-042 (v8)  |
|            | --------------------------------------------------------------------- | IP Hash: 91a4…c2f     |
|            | FILTER BAR:                                                           | Req ID : req_8f2a…    |
|            | [Date: Last 7d v] [Action: All v] [Family: All v] [Actor / Req ID...] |                       |
|            | Chips: [Releases] [Exports] [Commits] [Failed Auth] [Logins]          | HASH CHAIN LINK       |
|            | --------------------------------------------------------------------- | Prev  : 1a8f…90c1     |
|            | Seq   | Timestamp (UTC)     | Actor     | Action        | Family | H. | Entry : 7c3a…e4b1 ✓   |
|            | ------+---------------------+-----------+---------------+--------+----|                       |
|            | 4,812 | 2026-04-12 09:11:08 | Dr. Nair  | ING_COMMIT    | FAM-042|7c3a| METADATA (NO PHI)     |
|            | 4,811 | 2026-04-12 09:08:52 | Dr. Nair  | BLOCK_RELEASE | FAM-042|1a8f| parent_ver: 7 -> 8    |
|            | 4,810 | 2026-04-12 09:04:19 | Dr. Nair  | EXPORT_FHIR   | FAM-042|9d02| ingestion: ING-209    |
|            | 4,809 | 2026-04-12 08:58:03 | Dr. Rao   | RUN_EXECUTED  | FAM-019|44be| sha256: 9f4b…c21a     |
|            | 4,808 | 2026-04-12 08:51:40 | System    | AUDIT_VERIFY  | —      |b211|                       |
|            | 4,807 | 2026-04-12 08:44:12 | (anon)    | AUTH_FAIL x2  | —      |0e91| [Copy Proof JSON]     |
|            | --------------------------------------------------------------------- | [Copy Request ID]     |
|            | Showing 1–50 of 4,812 · Immutable append-only store (zero delete UI)  +-----------------------+
+------------+-----------------------------------------------------------------------+
```

### 2.2 Background Jobs Tab (`GET /v1/admin/jobs`)

```text
+------------------------------------------------------------------------------------------------------------+
| BACKGROUND QUEUE JOBS — Automatic Post-Commit & Maintenance Tasks                           [⟳ Refresh]    |
+------------------------------------------------------------------------------------------------------------+
| Job ID  | Type               | Family  | Trigger   | Attempts | Status      | Duration | Last Updated      |
| --------+--------------------+---------+-----------+----------+-------------+----------+------------------ |
| job_912 | insight_recompute  | FAM-042 | v7 → v8   | 1 / 3    | ● completed | 0.84s    | 09:11:09 UTC      |
| job_911 | cache_invalidate   | FAM-042 | v7 → v8   | 1 / 3    | ● completed | 0.11s    | 09:11:08 UTC      |
| job_908 | audit_verify       | (all)   | Scheduled | 1 / 3    | ● running   | 1.42s…   | 09:12:43 UTC      |
| job_904 | insight_recompute  | FAM-088 | v2 → v3   | 3 / 3    | ✕ failed    | 4.10s    | 08:30:12 UTC      |
+------------------------------------------------------------------------------------------------------------+
```

### 2.3 Settings Page (`/care/settings`)

```text
+------------------------------------------------------------------------------------------------------------+
| SETTINGS — Personal Workspace, Clinical Defaults & Security                                                |
+----------------------+-------------------------------------------------------------------------------------+
| SETTINGS NAV         | PREFERENCES (Changes save automatically with inline confirmation)                   |
| >Appearance & Mode   | ----------------------------------------------------------------------------------- |
|  Notifications       | Density Mode        : (*Compact 14px*)   ( Comfortable 16px )                         |
|  Security & Session  | Default Copilot Mode: (*Quick ≤8 fns*)   ( Deep ≤12 fns )   ( Explain-steps )         |
|  Language & Units    | Date & Time Format  : [ISO 2026-04-12 UTC v]   Units: [Metric / Years v]              |
|  Keyboard Shortcuts  | Motion Preference   : (*Follow OS setting*)  ( Reduce motion always )             |
|  Intended Use        |                                                                                     |
|                      | SECURITY & SESSION                                                                  |
|                      | Multi-Factor Auth   : ● Enabled (TOTP Authenticator)          [Manage MFA]          |
|                      | Idle Auto-Lock      : [15 minutes v]  (Care workspace default)  [Lock Screen Now]   |
|                      | Access Token        : RS256 · 15m TTL · Silent rotation active                      |
|                      | Storage Encryption  : AES-256-GCM at rest · `no-store` HTTP headers enabled           |
|                      | Active Sessions     : 2 devices (This browser, iPad Clinic 2) [Sign out others]     |
|                      |                                                                                     |
|                      | NOTIFICATIONS                                                                       |
|                      | [x] Pending ingestions & 2-key co-sign requests  [x] Family questions waiting       |
|                      | [x] Stale insights after commit                  [ ] Digest email summary (daily)   |
+----------------------+-------------------------------------------------------------------------------------+
```

---

## 3. Exact CSS Tokens & Tailwind Specs

```css
/* Audit, Compliance & Settings */
.audit-hero--verified {
  background: linear-gradient(90deg, #F0FDFA 0%, #FFFFFF 100%);
  border: 1px solid rgba(13, 148, 136, 0.45);
  border-left: 4px solid #0D9488;
  border-radius: 10px;
  padding: 14px 18px;
}

.audit-hero--tampered {
  background: #FEF2F2;
  border: 1.5px solid #DC2626;
  border-left: 5px solid #DC2626;
  border-radius: 10px;
  padding: 14px 18px;
}

.audit-hash-pill {
  font-family: "JetBrains Mono", ui-monospace, monospace;
  font-size: 12px;
  font-variant-numeric: tabular-nums;
  background: #F2F7FE;
  border: 1px solid #DCE5F1;
  color: #0A2A5E;
  padding: 2px 6px;
  border-radius: 5px;
}

.settings-card {
  background: #FFFFFF;
  border: 1px solid #DCE5F1;
  border-radius: 10px;
  padding: 18px 20px;
}

.session-lock-overlay {
  position: fixed;
  inset: 0;
  z-index: 100;
  background: rgba(10, 42, 94, 0.55);
  backdrop-filter: blur(18px);
  display: flex;
  align-items: center;
  justify-content: center;
}
```

### 3.1 Tailwind Utility Recipes

| Element | Classes |
| :--- | :--- |
| Verified Shield Pill | `inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#CCFBF1] text-[#0F766E] text-[12px] font-semibold` |
| Tampered Alert Pill | `inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#FEE2E2] text-[#991B1B] text-[12px] font-bold` |
| Security Spec Row | `flex items-center justify-between py-3 border-b border-[#DCE5F1] last:border-b-0 text-[14px]` |
| Failed Job Badge | `inline-flex items-center gap-1 px-2 py-0.5 rounded bg-[#FEE2E2] text-[#991B1B] font-mono text-[11px] font-semibold` |
| Lock Screen Button | `px-3 py-1.5 rounded-[8px] border border-[#DCE5F1] bg-white hover:bg-[#F2F7FE] text-[13px] font-medium text-[#0A2A5E]` |

---

## 4. TypeScript Prop & Data Contracts

```ts
export type AuditActionType =
  | 'AUTH_LOGIN' | 'AUTH_FAIL' | 'AUTH_REFRESH'
  | 'FAMILY_VIEW' | 'LEDGER_VIEW' | 'PEDIGREE_VIEW'
  | 'RUN_EXECUTED' | 'RUN_CANCELLED'
  | 'ING_UPLOAD' | 'ING_COMMIT' | 'ING_REJECT'
  | 'BLOCK_RELEASE' | 'BLOCK_REVOKE'
  | 'EXPORT_FHIR' | 'EXPORT_CSV' | 'EXPORT_JSON'
  | 'DECISION_NOTE' | 'AUDIT_VERIFY';

export interface AuditChainVerifyResponse {
  verified: boolean;
  checked_count: number;
  head_hash: string;
  first_broken_seq: number | null;
  checked_at: string;
  algorithm: 'BLAKE2b';
}

export interface AuditEntryDTO {
  seq: number;
  timestamp: string;
  actor_id: string;
  actor_display: string;
  role: 'CLINICIAN' | 'PATIENT_MEDIATED' | 'RESEARCHER' | 'STUDENT' | 'ADMIN' | 'SYSTEM';
  action: AuditActionType;
  family_id: string | null;
  request_id: string;
  prev_hash_prefix: string;
  entry_hash_prefix: string;
  metadata_sanitized: Record<string, string | number | boolean>;
}

export interface BackgroundJobDTO {
  job_id: string;
  job_type: 'insight_recompute' | 'cache_invalidate' | 'audit_verify';
  family_id: string | null;
  status: 'queued' | 'running' | 'completed' | 'failed';
  attempts: number;
  max_attempts: number;
  duration_ms: number | null;
  updated_at: string;
  error_code?: string | null;
}

export interface CareUserSettingsDTO {
  density: 'compact' | 'comfortable';
  default_copilot_mode: 'quick' | 'deep' | 'explain';
  date_format: 'ISO_UTC' | 'LOCAL_DMY' | 'LOCAL_MDY';
  reduce_motion_override: 'system' | 'always';
  idle_lock_minutes: 5 | 10 | 15 | 30;
  language: 'en' | 'ta' | 'hi';
  notifications: {
    pending_ingestions: boolean;
    family_questions: boolean;
    stale_insights: boolean;
    daily_digest: boolean;
  };
}
```

---

## 5. Interaction Flows

### 5.1 On-Demand Hash-Chain Verification
1. Admin clicks **`Verify Chain Now`** → calls `GET /v1/admin/audit/verify`.
2. While running, shield banner displays subtle progress pulse (`"Checking 4,812 BLAKE2b links…"`).
3. **Pass (`verified: true`):** Renders calm green-teal banner with head hash and UTC timestamp.
4. **Fail (`verified: false`):** Immediately flips hero banner to crisp `#DC2626` alert showing exact `first_broken_seq`, freezes export actions with tamper warning, and offers **`Copy Incident Report (Request ID)`** (zero stack traces).

### 5.2 Idle Auto-Lock & Session Expiry Warning
- **2-Minute Warning Toast:** Before `15m` RS256 token or configured idle timeout expires, a calm non-intrusive toast warns: *"Session locks in 2 minutes. [Stay signed in]"*.
- **Auto-Lock Overlay:** After idle threshold, glassmorphic `.session-lock-overlay` blurs the entire screen instantly, clearing rendered clinical data from view without losing unsaved composer drafts stored in encrypted session state. Entering password/MFA resumes right where the clinician left off.
- **Throttling Awareness:** Login card notes that repeated failed attempts (`>5`) trigger temporary rate limiting (`429 E_RATE` with `Retry-After` countdown).

### 5.3 Governance Export (Formula-Neutralized CSV / JSON)
- Clicking **`Export Governance Pack`** exports filtered audit entries (zero PHI inside metadata) along with the latest `AuditChainVerifyResponse` proof block.

---

## 6. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Loading** | Shimmer skeleton mirroring hero banner + 10 monospace table rows. | Auto-settles. |
| **Empty (Filter)** | *"No audit entries match your selected filter range."* | **`Clear filters`** |
| **Unauthorized (`403 E_POLICY`)** | If non-admin attempts direct navigation to `/care/audit`: clean calm screen explaining admin governance scope (route stays absent from non-admin sidebar). | **`Return to Today`** |
| **Job Failure** | Failed job row shows `#FEE2E2` badge + sanitized error code (`E_TIER1`) + request ID copy. | Alert admin ops. |
| **Offline** | Settings display `"Changes will sync when online"`; Audit verification button disabled cleanly with `"Server verification required"`. | Re-enables online. |
| **Reduced Motion** | Instant blur-lock overlay (no fade animation), static verification status dot. | Honors `prefers-reduced-motion`. |

---

## 7. Keyboard Shortcuts

| Shortcut | Action | Scope |
| :--- | :--- | :--- |
| `Ctrl+Shift+L` | **Lock screen immediately** (shared clinic workstation safety) | Care global |
| `V` | Trigger **`Verify Chain Now`** | Audit page (Admin) |
| `1` / `2` / `3` | Switch Audit tabs (`Audit Trail` / `Background Jobs` / `Security`) | Outside inputs |
| `J` / `K` | Step through Audit rows | Table focused |
| `Enter` | Open Entry Detail Drawer | Table focused |
| `Escape` | Close detail drawer | Global |

---

## 8. WCAG 2.2 AA Accessibility Rules

1. **High-Contrast Monospace Hashes:** `#0A2A5E` on `#F2F7FE` (`13.8:1`); `tabular-nums` prevents horizontal shift on live job timers.
2. **Non-Color Chain Verification:** Combines Shield icon (`✓` vs `!`) + bold text (`HASH CHAIN VERIFIED` vs `CHAIN INTEGRITY FAILURE`) + distinct border style.
3. **Auto-Lock Focus Trap:** `.session-lock-overlay` traps keyboard focus inside unlock input and applies `inert` to background DOM so clinical content cannot be accidentally read via Tab/screen-reader while locked.
4. **Auto-Save Announcements:** Settings switches announce polite confirmation (*"Compact density saved"*) via `aria-live="polite"`.
5. **Accessible Tables:** Semantic `<table>` with `scope="col"`, explicit `aria-label`, and copy buttons with descriptive names (*"Copy hash prefix 7c3a90f2"*).

---

## 9. Backend API & Function Registry Mapping

| Feature | Backend Endpoint / Function | Security Header / Rule |
| :--- | :--- | :--- |
| Verify Hash Chain | `GET /v1/admin/audit/verify` | `ADMIN` only; verifies entire BLAKE2b chain |
| List Background Jobs | `GET /v1/admin/jobs` | `ADMIN` only; `insight_recompute`, `cache_invalidate`, `audit_verify` |
| Current User Profile | `GET /v1/me` | Returns `user_id`, `role`, `family_scopes`, feature flags |
| Token Issue / Rotate | `POST /v1/auth/token`, `POST /v1/auth/refresh` | Throttled after 5 failures; 15m RS256 JWT + opaque refresh |
| Health Readiness | `GET /v1/health/live`, `GET /v1/health/ready` | Shows DB, downstream `healthy`/`degraded`, knowledge snapshot ID |
| Audit Logger | `F105` `audit_logger` + `app/orchestrator/audit.py` | Append-only BLAKE2b hash chain |
| Encryption at Rest | `app/core/encryption.py` | AES-256-GCM on conversations, messages, answers |
| Security Headers | `app/api/middleware.py` | `Cache-Control: no-store`, `nosniff`, `no-referrer`, `X-Request-ID` |

---

## 10. Anti-Patterns (Strictly Forbidden)

1. **NEVER render a "Delete Log Entry" or "Clear Audit History" button.** Audit logs are strictly append-only.
2. **NEVER display raw PHI, full prompts, variant values, or secret encryption keys inside audit table metadata.**
3. **NEVER show fake `"Verified"` green badges before `GET /v1/admin/audit/verify` actually succeeds.**
4. **NEVER leave Care screens un-blurred when idle lock activates** — always cover with `.session-lock-overlay` and mark underlying DOM `inert`.
5. **NEVER show non-admin users disabled `"Admin Audit"` menu teasing.** Hide the link cleanly unless authorized.
6. **NEVER store JWT access or refresh tokens carelessly in URLs or unprotected plaintext logs.**
7. **NEVER hide `AUTH_FAIL` or `BLOCK_REVOKE` spikes** behind noisy low-priority `LEDGER_VIEW` logs without quick filter chips.
8. **NEVER skip the `Last-check UTC timestamp`** next to the hash-chain verification badge.
9. **NEVER offer a toggle to disable `SYNTHETIC DATA` banner from user Settings** — that is strictly controlled by server deployment configuration.
10. **NEVER expose internal stack traces on failed jobs** — display sanitized `error_code` + `X-Request-ID`.

---

## 11. Session Lock Overlay, Security Posture & BLAKE2b Verification Flow

### 11.1 Idle Auto-Lock Overlay Wireframe (`Ctrl+Shift+L` or 15m Idle)

```text
+---------------------------------------------------------------------------------------------------+
| [BLURRED CARE CANVAS — Marked `inert`, unreadable by mouse, Tab, or screen reader]                |
|                                                                                                   |
|                       +---------------------------------------------------+                       |
|                       |  🔒  GenInherit Care Locked                       |                       |
|                       |  Dr. A. Nair · Idle timeout (15 min)              |                       |
|                       |                                                   |                       |
|                       |  Your unsaved drafts are safely encrypted.        |                       |
|                       |                                                   |                       |
|                       |  Password: [ •••••••••••••••• ]                   |                       |
|                       |  [  Unlock Workspace  ]                           |                       |
|                       |                                                   |                       |
|                       |  [Sign out & switch account]                      |                       |
|                       +---------------------------------------------------+                       |
+---------------------------------------------------------------------------------------------------+
```

### 11.2 Security Posture Tab Wireframe (`/care/audit?tab=security`)

```text
+---------------------------------------------------------------------------------------------------+
| ACTIVE SYSTEM PROTECTIONS (Read-Only Telemetry from /v1/health/ready & Policy Config)             |
+---------------------------------------------------------------------------------------------------+
| Control                        | Current State        | Specification                             |
| -------------------------------+----------------------+------------------------------------------ |
| Payload Encryption at Rest     | ● ACTIVE             | AES-256-GCM (conversations, msgs, ans.)   |
| Audit Log Tamper Protection    | ● VERIFIED (4,812)   | BLAKE2b sequential hash chain (F105)      |
| Access Token Signing           | ● ACTIVE             | RS256 asymmetric JWT · 15 min TTL         |
| Refresh Token Rotation         | ● ACTIVE             | Atomic opaque rotation (single-use)       |
| Auth Brute-Force Throttling    | ● ACTIVE             | Throttled after 5 failed attempts (429)   |
| HTTP PHI Route Hardening       | ● ACTIVE             | no-store · nosniff · no-referrer          |
| SSRF Outbound Protection       | ● ACTIVE             | app/core/ssrf.py allow-list guard         |
| Knowledge Snapshot ID          | ● hpo-2026.02-cv14   | Verified via /v1/health/ready             |
| Downstream Tier 2 Model        | ● healthy / degraded | Auto-fallback to F101 templates on drop   |
+---------------------------------------------------------------------------------------------------+
```

### 11.3 BLAKE2b Verification Algorithm & Broken-Chain Incident Flow

```text
Entry[0]: hash_0 = BLAKE2b(genesis || canonical_json(record_0))
Entry[k]: hash_k = BLAKE2b(hash_{k-1} || canonical_json(record_k))

If GET /v1/admin/audit/verify returns { verified: false, first_broken_seq: 3104 }:
  1. Hero Banner switches immediately to high-contrast #DC2626 Tamper Alert.
  2. Governance CSV/FHIR bulk exports pause with warning ("Chain integrity unverified").
  3. Table scrolls/highlights Row #3,104 with exact prev_hash mismatch indicator.
  4. Admin clicks "Copy Incident Proof JSON" containing seq, timestamps, expected vs actual hashes,
     and X-Request-ID — zero PHI, zero stack trace.
```

### 11.4 Care Global Keyboard Shortcut Cheat-Sheet (Settings → Shortcuts)

| Category | Shortcut | Action |
| :--- | :--- | :--- |
| Global | `Ctrl+K` | Open Command Palette (jump family, page, `/hunt`, `/tune`, export) |
| Global | `Ctrl+/` | Toggle / focus **Case Copilot** dock |
| Global | `Ctrl+Shift+L` | Lock Care screen immediately |
| Navigation | `G` then `T` / `F` / `R` | Jump to **Today** / **Families** / **Review Queue** |
| Ledger | `1`–`4`, `U`, `C`, `[` / `]` | Tabs, Unknowns only, Conflicts only, Version step |
| Risk & Tune | `H`, `P`, `T`, `W` | Hypotheses, Predictions, Next Best Test, **What-If Tune Panel** |
| Insights | `V`, `S`, `I`, `+` / `-` / `0` | Switch view, Stale filter, Hide insufficient, Graph zoom |
| Reports | `Alt+↑` / `Alt+↓`, `Ctrl+Shift+F` | Reorder block, Toggle **Preview as Family** |

### 11.5 Mobile & Tablet Adaptation (`<1024px`)
- Audit table collapses secondary columns (`IP Hash`, `Req ID`) into the tap-to-open Entry Detail bottom sheet, keeping `Timestamp`, `Action`, `Family`, and `Hash` cleanly visible.
- Settings side nav converts to horizontal scrolling category chips above stacked single-column cards.

### 11.6 Governance Export Pack Specification (`CSV` / `JSON`)
- Includes header envelope: `generated_at_utc`, `exported_by_user_id`, `chain_verified`, `head_hash`, `checked_count`, `synthetic_data_flag`.
- All string cells pass formula-injection neutralization (`=`, `+`, `-`, `@`, `\t`, `\r`).

### 11.7 QA & Governance Acceptance Checklist
- [ ] Zero delete/edit controls exist anywhere inside Audit Trail.
- [ ] Non-admin users never see Admin Audit link in sidebar; direct URL shows calm `E_POLICY` screen.
- [ ] Idle lock blurs underlying workspace AND sets `inert` so Tab/screen-reader cannot read behind lock.
- [ ] Session expiry warning fires `2 min` prior with one-click token refresh (`POST /v1/auth/refresh`).
- [ ] `Verify Chain Now` never shows cached green status without displaying exact `checked_at` UTC timestamp.
- [ ] `SYNTHETIC DATA` banner cannot be turned off inside personal user Settings.

### 11.8 Sample Settings Save Response & Audit Hook
```json
{
  "density": "compact",
  "default_copilot_mode": "quick",
  "idle_lock_minutes": 15,
  "language": "en",
  "updated_at": "2026-04-12T09:15:22Z",
  "audit_note": "Client display preferences updated; server security policies immutable from user settings."
}
```

### 11.9 Intended-Use Modal (Linked From Settings & Footer)
Displays the exact regulatory boundary statement reviewed at first login: *"GenInherit Care is clinical decision support for qualified healthcare professionals and invited family communication. It is not a standalone diagnostic device, does not prescribe treatment, and currently operates on synthetic demonstration data unless explicitly deployed under validated clinical governance."*

---

## 12. MFA Setup Flow, Session Refresh & Compliance Export Spec

### 12.1 Multi-Factor Authentication (TOTP) Management Wireframe (`Settings → Security`)

```text
+---------------------------------------------------------------------------------------------------+
|  Manage Multi-Factor Authentication (TOTP Authenticator)                                    [ X ] |
+---------------------------------------------------------------------------------------------------+
|  Status: ● Enabled on 2026-01-08 · Last verified: 2026-04-12 08:30 UTC                            |
|                                                                                                   |
|  1. Primary Device : Clinic Authenticator App (iOS)                                               |
|  2. Recovery Codes : 6 of 8 unused  [View with Re-Auth]  [Regenerate Codes]                       |
|  3. Policy         : Required for all CLINICIAN & ADMIN Care accounts (cannot be disabled)        |
|                                                                                                   |
|  Rotating your authenticator? Enter current 6-digit code to pair a new device:                    |
|  [ _ _ _  _ _ _ ]   [ Begin Device Rotation ]                                                     |
|                                                                                                   |
|  Note: Recovery code view and MFA rotation append immutable entries to BLAKE2b audit log (F105).  |
+---------------------------------------------------------------------------------------------------+
```

### 12.2 Silent Token Refresh & 2-Minute Expiry State Diagram

```text
  [AUTH_ACTIVE (RS256 15m JWT)]
       │
       ├──(13m elapsed: silent POST /v1/auth/refresh)──► 200 OK (new JWT + rotated refresh token)
       │                                                       │
       ├──(refresh failed / offline)──► [EXPIRY_WARN_TOAST]    ▼
       │                                 ("Locks in 2 min")  [AUTH_ACTIVE]
       │                                       │
       ├──(idle ≥ 15m OR Ctrl+Shift+L)─────────┴──────────► [SESSION_LOCKED_OVERLAY]
       │                                                     (DOM inert, drafts encrypted)
       └──(401 E_AUTH on any route)───────────────────────► [REDIRECT /login?next=...]
```

### 12.3 Complete Audit Filter Matrix & Governance Retention Notes

| Filter Control | Allowed Values | Indexed Server-Side? | Notes |
| :--- | :--- | :-: | :--- |
| **Date Range** | `Last 24h`, `Last 7d`, `Last 30d`, `Custom UTC` | ✓ | Max single export window: 90 days |
| **Action Category** | `Auth`, `Views`, `Runs`, `Ingestions`, `Releases`, `Exports`, `Admin` | ✓ | Maps directly to `AuditActionType` |
| **Family Scope** | Authorized `family_id` selector | ✓ | Respects caller role/tenant scope |
| **Actor / Request ID** | Exact `usr_*` or `req_*` lookup | ✓ | Supports fast incident tracing |
| **Hash Prefix** | Hex prefix match | ✓ | Verifies receipt copied from PDF/FHIR |

### 12.4 Language, Date & Unit Display Matrix (`Settings → Language & Units`)

| Preference | Options | Impact Across Care |
| :--- | :--- | :--- |
| **Language** | `English (Live)` · `Tamil (Planned)` · `Hindi (Planned)` | Drives all i18n keys; Family mode glossary follows key |
| **Date Format** | `ISO 2026-04-12 UTC` · `12 Apr 2026 (Local)` · `Apr 12, 2026 (Local)` | Applied via `Intl.DateTimeFormat` + `tabular-nums` |
| **Onset Age Units** | `Years (decimals)` · `Years & Months (pediatric)` | Displayed consistently in Ledger, KM chart & Family note |
| **Default Density** | `Compact (14px)` · `Comfortable (16px)` | Care Clinician only (Family mode locks `16–18px`) |

### 12.5 Additional Edge Cases & Recovery Rules
- **Concurrent Tab Lock:** Locking Care in Tab A broadcasts a `BroadcastChannel("geninherit_lock")` signal locking Tab B within `<100ms` so no unlocked clinical window lingers on a shared workstation.
- **Clock Skew Indicator:** If client clock drifts `> 2 min` from server `Date` header on `/v1/health/live`, Settings shows a subtle advisory note (*"Device clock differs from UTC — TOTP codes and timestamps may appear offset"*).
- **Empty Notifications Feed:** Calm state reads *"Zero pending clinical alerts"* without synthetic filler banners.
- **Accessible Copy Confirmation:** Clicking any hash or Request ID copy button swaps icon to teal check for `1.8s` and announces `"Copied to clipboard"` politely.

### 12.6 Final Compliance Summary Block
```text
┌────────────────────────────────────────────────────────────────────────────┐
│  Audit Chain : BLAKE2b (append-only, F105)   Encryption : AES-256-GCM      │
│  Auth Tokens : RS256 15m + opaque rotation   Headers    : no-store/nosniff │
│  Auto-Lock   : 15m default (Ctrl+Shift+L)    PHI in log : NEVER (redacted) │
└────────────────────────────────────────────────────────────────────────────┘
```

---

*Next specification: [20_responsive_accessibility_errors_and_backend_map.md](./20_responsive_accessibility_errors_and_backend_map.md)*
