# 02 — Login, Institutional SSO, API Tokens, and Privacy Pledge

```text
====================================================================================================
 DOCUMENT  : 02_login_sso_api_tokens_and_privacy_pledge.md
 PORTAL    : GenInherit Research — "The Cohort Observatory"
 IDEOLOGY  : "Every number has a recipe, and no individual is ever visible."
 ROUTES    : /login  |  /login?portal=research  |  /research/pledge  |  /research/api
 DENSITY   : Comfortable on auth screens (14px-16px), Compact on /research/api (14px)
 ACCENT    : --portal-accent: #2D3A8C | --portal-accent-bright: #4F46E5 | --portal-soft: #EEF0FC
 STATUS    : Locked Design System Specification (v1.0)
====================================================================================================
```

## 1. Entry Flow Architecture

Authentication bridges the public landing page to the strict aggregate-only Research boundary. While the **Research** card in the portal chooser is a UX *hint*, the **server always decides** access rights via the signed JWT `role` and `cohort_scopes` claims returned by `POST /auth/token` or institutional SSO exchange.

```text
Landing Page
     |
     v  [Sign in]
/login  (Portal Chooser: Care | Learn | Research)
     |
     +-- picks "Research Studio" card
     v
/login?portal=research  (Split layout: Auth Card + Research Boundary Summary)
     |
     +--> [Option A] Institutional SSO (OIDC / SAML 2.0) --+
     +--> [Option B] Email + Password (POST /auth/token) --+--> Server checks role === RESEARCHER
     |                                                     |
     |           (If role != RESEARCHER: calm redirect card, zero scope leakage)
     v
/research/pledge  (First login only OR when pledge version increments)
     |   1. Intended-use statement ("decision support / research aggregates; not diagnostic")
     |   2. No-re-identification Privacy Pledge (typed initials / checkbox)
     |   3. Small-cell k<5 & differencing-defense acknowledgement
     |   4. SYNTHETIC DATA phase disclosure (if active)
     v
/research/overview  (Optional skippable 4-step observatory tour)
```

---

## 2. Wireframes

### 2.1 Portal Chooser Highlight — Research Card (`/login`)

```text
+--------------------------------------------------------------------------------------------------+
|  GENINHERIT                                                   [SYNTHETIC DATA]   [EN v]  [Help]  |
+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|                            Choose your GenInherit workspace                                      |
|              Your account role determines which data boundary opens after sign-in.               |
|                                                                                                  |
|  +---------------------------+  +---------------------------+  +==============================+  |
|  | [Care icon]   CARE        |  | [Learn icon]  LEARN       |  | [Observatory]  RESEARCH  [*] |  |
|  |                           |  |                           |  |                              |  |
|  | Clinical & family         |  | Learning lab              |  | Research studio              |  |
|  | workspace                 |  |                           |  |                              |  |
|  |                           |  | Practise inheritance      |  | Explore de-identified        |  |
|  | Interpret a family's      |  | reasoning on safe,        |  | cohorts and reproduce        |  |
|  | inheritance with evidence |  | synthetic families.       |  | every result.                |  |
|  | you can defend.           |  |                           |  |                              |  |
|  |                           |  | [Synthetic data only]     |  | [! Aggregates only;          |  |
|  | [! Research use only      |  |                           |  |    small cells <5 hidden]    |  |
|  |    until validated]       |  |                           |  |                              |  |
|  |                           |  |                           |  | [ Continue to Research  -> ] |  |
|  +---------------------------+  +---------------------------+  +==============================+  |
|                                                                 Border: 2px solid #2D3A8C        |
|  Intended use: Research/decision support only; not a diagnostic device.  Privacy & Terms         |
+--------------------------------------------------------------------------------------------------+
```

### 2.2 Research Sign-In Screen (`/login?portal=research`)

```text
+--------------------------------------------------------------------------------------------------+
|  <- Back to portal chooser          GENINHERIT RESEARCH                [SYNTHETIC DATA]   [?]    |
+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|  +-------------------------------------------+  +---------------------------------------------+  |
|  |  Sign in to Research Studio               |  |  DATA BOUNDARY — COHORT OBSERVATORY         |  |
|  |  [Role pill: RESEARCHER]                  |  |                                             |  |
|  |                                           |  |  ● Aggregates only (de-identified)          |  |
|  |  +-------------------------------------+  |  |  ● Mandatory k<5 & complementary masking    |  |
|  |  | [Inst] Continue with Institutional  |  |  |  ● Every query logged to privacy budget     |  |
|  |  |        SSO (OIDC / SAML 2.0)        |  |  |  ● Sandbox code has zero network access     |  |
|  |  +-------------------------------------+  |  |                                             |  |
|  |                                           |  |  --- EPISTEMIC REMINDER ---                 |  |
|  |  ----------- or use email --------------  |  |  ● Present   ○ Absent   ◌ Unknown (hatched) |  |
|  |                                           |  |  Unknown is never rendered as absent.       |  |
|  |  Email address                            |  |                                             |  |
|  |  +-------------------------------------+  |  |  --- PROGRAMMATIC ACCESS ---                |  |
|  |  | researcher@university.edu           |  |  |  Already have a scoped CLI/API token?       |  |
|  |  +-------------------------------------+  |  |  Manage tokens after sign-in at             |  |
|  |                                           |  |  /research/api (same k<5 rules apply).      |  |
|  |  Password                     [Show]      |  |                                             |  |
|  |  +-------------------------------------+  |  |  [!] Need cohort access?                    |  |
|  |  | ••••••••••••••••••                  |  |  |  Request approval in Access & Privacy.      |  |
|  |  +-------------------------------------+  |  +---------------------------------------------+  |
|  |                                           |                                                   |
|  |  +-------------------------------------+  |                                                   |
|  |  |            Sign in                  |  |                                                   |
|  |  +-------------------------------------+  |                                                   |
|  |  (bg: #2D3A8C, height: 38px)              |                                                   |
|  |                                           |                                                   |
|  |  Role mismatch? Account rights come from  |                                                   |
|  |  the server token, never this card.       |                                                   |
|  +-------------------------------------------+                                                   |
|                                                                                                  |
+--------------------------------------------------------------------------------------------------+
```

### 2.3 First-Login Privacy Pledge & Intended-Use Gate (`/research/pledge`)

```text
+--------------------------------------------------------------------------------------------------+
|  GENINHERIT RESEARCH    |  Step 2 of 2: Observatory Pledge & Intended Use     [SYNTHETIC DATA]   |
+--------------------------------------------------------------------------------------------------+
|                                                                                                  |
|  +--------------------------------------------------------------------------------------------+  |
|  |  [ShieldCheck #2D3A8C]  Researcher Privacy Pledge  (Policy v2026.1)                        |  |
|  |  Please read and acknowledge once before entering /research/overview.                      |  |
|  |                                                                                            |  |
|  |  1. NO RE-IDENTIFICATION                                                                   |  |
|  |     I will not attempt to isolate, infer, or cross-link any individual or family using     |  |
|  |     external records or repeated differencing queries.                                     |  |
|  |                                                                                            |  |
|  |  2. RESPECT SMALL-CELL SUPPRESSION (k < 5)                                                 |  |
|  |     Suppressed cells (<5) and complementary masks protect privacy. I understand that       |  |
|  |     programmatic API tokens and Code Studio outputs enforce identical k<5 gating.          |  |
|  |                                                                                            |  |
|  |  3. LABEL EXPLORATORY VS. PRE-REGISTERED WORK                                              |  |
|  |     I will not present exploratory pattern-hunting findings as confirmatory without        |  |
|  |     multiple-comparison adjustments and explicit deviation disclosure.                     |  |
|  |                                                                                            |  |
|  |  4. INTENDED USE                                                                           |  |
|  |     GenInherit Research supports de-identified population analysis and reproducibility.    |  |
|  |     It is NOT a clinical diagnostic device.                                                |  |
|  |                                                                                            |  |
|  |  +--------------------------------------------------------------------------------------+  |  |
|  |  | [ ] I have read and accept the Privacy Pledge (v2026.1) and Intended-Use Statement.  |  |  |
|  |  | [ ] I acknowledge current demo cohorts are SYNTHETIC DATA where flagged.             |  |  |
|  |  +--------------------------------------------------------------------------------------+  |  |
|  |                                                                                            |  |
|  |  Optional acknowledgement note: [ Type full name or initials to sign ]                     |  |
|  |                                                                                            |  |
|  |  [ Sign out ]                                         [ Enter Cohort Observatory -> ]      |  |
|  +--------------------------------------------------------------------------------------------+  |
+--------------------------------------------------------------------------------------------------+
```

### 2.4 API & Scoped Tokens Management (`/research/api`)

```text
+--------------------------------------------------------------------------------------------------+
| API & TOKENS                                          [k<5 Enforced on All Tokens]  [+ New Token]|
+--------------------------------------------------------------------------------------------------+
|  [!] Scoped tokens inherit your server role (RESEARCHER), cohort_scopes, k>=5 suppression,       |
|      and privacy-budget accounting. Tokens NEVER bypass differencing defenses.                   |
+--------------------------------------------------------------------------------------------------+
|  TOKEN NAME            PREFIX         COHORT SCOPES        RATE LIMIT   LAST USED     STATUS     |
|  ----------------------------------------------------------------------------------------------  |
|  r-notebook-sync       gi_res_8f2a…   syn_demo_v4          60 req/min   14 min ago    ● Active   |
|                        Read: catalogue, cohorts, explore | Expires: 2027-03-29        [Revoke]   |
|  ci-repro-verify       gi_res_19c4…   syn_demo_v4, lit_v2  20 req/min   2 days ago    ● Active   |
|                        Read: analyses, repro-bundles     | Expires: 2027-01-15        [Revoke]   |
|  old-export-script     gi_res_b03e…   syn_demo_v3          60 req/min   41 days ago   ◌ Expired  |
+--------------------------------------------------------------------------------------------------+
|  QUICKSTART EXAMPLE (curl)                                                        [Copy snippet] |
|  curl -H "Authorization: Bearer $GI_RESEARCH_TOKEN" \                                            |
|       "https://api.geninherit.org/v1/research/cohorts/coh_89a1/stats"                            |
+--------------------------------------------------------------------------------------------------+
```

---

## 3. Exact Styling & Component Specs

| Element | CSS / Tailwind Spec |
| :--- | :--- |
| Portal card (active Research) | `bg-surface border-2 border-[#2D3A8C] rounded-[10px] p-6` |
| Portal card badge | `bg-[#EEF0FC] text-[#2D3A8C] text-[12px] font-medium px-2.5 py-1 rounded-full` |
| SSO button | `w-full h-10 bg-surface border border-[#DCE5F1] hover:bg-[#EEF0FC] text-[#0F1B2D] font-medium rounded-[8px]` |
| Primary Submit CTA | `w-full h-10 bg-[#2D3A8C] hover:bg-[#232E70] text-white font-medium rounded-[8px]` |
| Warning Pill (`Aggregates only`) | `bg-[#FFFBEB] border border-[#FCD34D] text-[#92400E] text-[12px] rounded-[6px] px-2.5 py-1.5` |
| Role-mismatch Alert | `bg-[#FEF2F2] border border-[#FECACA] text-[#991B1B] rounded-[8px] p-3 text-sm` |
| One-time Token Reveal Box | `bg-[#F2F7FE] border border-[#C9DEFB] font-mono text-[13px] rounded-[8px] p-3 select-all` |
| Session Expiry Toast (2 min left) | Fixed bottom-right, `border-l-4 border-[#D97706] bg-surface shadow-overlay` |

---

## 4. TypeScript Data & Prop Contracts

```ts
export type AuthRole = "CLINICIAN" | "RESEARCHER" | "STUDENT" | "PATIENT_MEDIATED";

export interface LoginCredentials {
  email: string;
  password: string;
  portalHint: "research";
}

export interface TokenResponseDTO {
  access_token: string;
  refresh_token: string;
  expires_in: number;       // seconds (short-lived JWT)
  role: AuthRole;
  user_id: string;
}

export interface MeResponseDTO {
  user_id: string;
  role: AuthRole;
  family_scopes: Record<string, string>;
  cohort_scopes: string[];
  feature_flags: {
    narrator_enabled: boolean;
    deep_mode_enabled: boolean;
  };
}

export interface InstitutionalSsoProvider {
  id: string;
  displayName: string;
  protocol: "OIDC" | "SAML2";
  domainHint: string;
}

export interface PrivacyPledgeState {
  policyVersion: string;          // e.g. "2026.1"
  acceptedAtUtc: string | null;
  syntheticAcknowledged: boolean;
  signerInitials?: string;
}

export interface ResearchApiToken {
  id: string;
  name: string;
  prefix: string;                 // e.g. "gi_res_8f2a" (secret NEVER re-shown)
  cohortScopes: string[];
  permissions: Array<"catalogue:read" | "cohort:read" | "explore:read" | "analysis:read" | "analysis:run">;
  rateLimitPerMin: number;
  expiresAtUtc: string;
  lastUsedAtUtc: string | null;
  status: "ACTIVE" | "EXPIRED" | "REVOKED";
  callsLast24h: number;
  suppressedResponsesLast24h: number;
}

export interface CreateApiTokenPayload {
  name: string;
  cohortScopes: string[];
  permissions: ResearchApiToken["permissions"];
  expiresInDays: 7 | 30 | 90 | 180;
}
```

---

## 5. Interaction Flows & Edge Handling

### 5.1 Role Verification Flow (Server Always Decides)
1. User clicks **Research Studio** card -> navigates to `/login?portal=research`.
2. User signs in via Institutional SSO or email/password (`POST /auth/token`).
3. Client receives `TokenResponseDTO` and inspects `role`.
4. If `role === "RESEARCHER"`, call `GET /me` to hydrate `cohort_scopes` and `feature_flags`, then check `pledgeState`.
5. If `role !== "RESEARCHER"` (for example, a `STUDENT` or `CLINICIAN` account chose the Research card), **do not mount `/research/*`**. Render an inline calm card:
   - Headline: *"This account is not enabled for the Research Studio."*
   - Secondary link: *"Open your assigned workspace (`Learn` / `Care`) ->"*
   - Never reveal which cohorts exist or list other roles' capabilities.

### 5.2 Rate-Limit & Brute-Force Lockout (`E_RATE`)
- `POST /auth/token` uses constant-time Argon2id verification and exponential failure throttling (`container.login_throttle`).
- On HTTP `429` (`E_RATE`), disable submit button and show a deterministic countdown sourced from `Retry-After` seconds (`"Too many attempts. Try again in 00:42."`). Do not disclose whether the email address exists.

### 5.3 Silent Refresh & 2-Minute Expiry Warning
- Schedule silent refresh via `POST /auth/refresh` at `80%` of `expires_in` while the tab is active.
- If refresh fails (revoked session or offline), present a non-blocking banner 120 seconds before expiry: *"Your session expires in 2:00. Draft analyses are autosaved locally."* Offer `[ Re-authenticate ]` modal without discarding open Cohort Builder state.

### 5.4 One-Time API Token Creation & Typed Revocation
1. Click `[+ New Token]` -> Drawer opens with scope selector (strictly subset of caller's `cohort_scopes`), permission checkboxes (never `raw_individual:read`), and expiry (`7 / 30 / 90 / 180` days).
2. Submit calls `POST /research/api-tokens` (NEW).
3. Modal shows full token **once** with `Copy` button and checkbox *"I have stored this token securely; I know it cannot be shown again."*
4. Closing the modal permanently clears the plaintext token from React state.
5. Revoking an active token requires typing the token name (`gi-revoke-confirm`) before firing `DELETE /research/api-tokens/:id`.

### 5.5 Auth & Pledge Finite State Machine

```text
+---------------+    pick card     +-------------------+    POST /auth/token    +------------------+
|  UNAUTH       | ---------------> | RESEARCH_AUTH     | ---------------------> | VERIFYING_ROLE   |
+---------------+                  +-------------------+   or SSO callback      +------------------+
        ^                                 |                                        |          |
        |                                 | 429 E_RATE                             | role !=  | role ===
        |                                 v                                        | RESEARCH | RESEARCHER
        |                          +-------------------+                           v          v
        |                          | RATE_LIMITED      |                 +--------------+  +---------------+
        |                          | countdown timer   |                 | ROLE_DENIED  |  | CHECK_PLEDGE  |
        |                          +-------------------+                 | redirect CTA |  +---------------+
        |                                                                +--------------+    |          |
        |                                                                          signed    |          | pending
        |                                                                    (accepted==true)|          v
        |      Sign out / Revoked                                                            |  +---------------+
        +------------------------------------------------------------------------------------+  | PLEDGE_GATE   |
                                                                                             |  +---------------+
                                                                                             |          | accept
                                                                                             v          v
                                                                                        +--------------------+
                                                                                        | OBSERVATORY_ACTIVE |
                                                                                        | (silent refresh)   |
                                                                                        +--------------------+
```

### 5.6 Token Lifecycle & Audit Events Matrix

| Event | Trigger | UI Feedback | Backend Audit Action |
| :--- | :--- | :--- | :--- |
| `login.ok` | Valid email/pw or SSO | Smooth transition to pledge or `/research/overview` | `auth.login` (outcome: `ok`) |
| `login.denied` | Wrong password / inactive user | Generic inline alert + `request_id` | `auth.login_failed` (outcome: `denied`) |
| `login.throttled` | Repeated failures (`E_RATE`) | Deterministic countdown; submit disabled | `auth.login_throttled` |
| `pledge.signed` | User checks boxes & confirms | Stores timestamp + policy version; launches tour | `research.pledge_accepted` |
| `token.created` | New scoped token submitted | One-time reveal modal; clears on close | `research.token_created` (prefix only) |
| `token.revoked` | Typed-name revocation | Row moves to `✕ Revoked`, live status toast | `research.token_revoked` |
| `token.suppressed` | API call returns `k<5` cell | Increments `suppressedResponsesLast24h` badge | `research.query_suppressed` |

### 5.7 Token Creation Drawer Wireframe (`/research/api`)

```text
+-------------------------------------------------------+
| Create Scoped API Token                        [ X ]  |
| Inherits role RESEARCHER & mandatory k>=5 masking.    |
+-------------------------------------------------------+
| Token Name (required)                                 |
| [ ci-nightly-repro                                  ] |
|                                                       |
| Authorized Cohort Scopes (subset of your /me scopes)  |
| [x] syn_demo_v4   (Synthetic, 4,200 records)          |
| [ ] lit_curated_v2 (Public lit, CC-BY-4.0)            |
|                                                       |
| Allowed Operations                                    |
| [x] catalogue:read      [x] cohort:read               |
| [x] explore:read        [x] analysis:read             |
| [ ] analysis:run        (consumes query budget)       |
| [DISABLED ABSENT] raw_individual:read never exists    |
|                                                       |
| Expiration                                            |
| ( ) 7 days   (•) 30 days   ( ) 90 days   ( ) 180 days |
|                                                       |
| Rate Limit Cap: 60 req/min | Narrow Queries: 20/hr    |
+-------------------------------------------------------+
| [ Cancel ]                    [ Generate Token -> ]   |
+-------------------------------------------------------+
```

### 5.8 Canonical API Error & Token Usage JSON Shapes

```json
{
  "error": {
    "code": "E_RATE",
    "message": "Too many failed login attempts",
    "request_id": "req_01JXYZ7A8B9C0D1E",
    "retry_after": 42
  }
}
```

```json
{
  "token_id": "tok_92ab11",
  "prefix": "gi_res_8f2a",
  "window": "24h",
  "total_requests": 184,
  "suppressed_responses": 19,
  "differencing_blocks": 0,
  "narrow_query_budget": { "used": 6, "limit": 20, "resets_at": "2026-12-29T19:00:00Z" }
}
```

---

## 6. Institutional SSO & MFA Considerations
- **OIDC / SAML 2.0 Discovery:** Entering an institutional email (`@cam.ac.uk`, `@ox.ac.uk`, etc.) subtly highlights the matching university SSO button without revealing whether the user has an account.
- **MFA Enforcement:** Institutional IdPs asserting `amr: ["pwd", "hwk"|"otp"]` pass straight through. Local email/password accounts for consented-data cohorts can require TOTP MFA before issuing the `RESEARCHER` JWT.
- **PKCE & CSRF Defense:** SSO redirect stores cryptographic `state` and `code_verifier` in `sessionStorage`; callback validates exact match before exchanging the authorization code server-side.
- **No Secret Persistence in Logs:** Frontend telemetry explicitly scrubs `Authorization`, `refresh_token`, `password`, and `gi_res_*` strings before sending any client diagnostic report.

---

## 7. States: Empty, Loading, Error, Offline, Reduced Motion

| State | Behavior |
| :--- | :--- |
| **Loading (Auth submit)** | Primary button swaps label to subtle spinner + `"Verifying credentials…"`; inputs read-only; no layout shift. |
| **Loading (SSO redirect)** | Full-card calm indigo progress bar + `"Connecting to university identity provider…"`. |
| **Empty (`/research/api`)** | Crisp icon + `"No scoped API tokens yet."` + 1-line explanation of `k<5` parity + primary `[Create first token]` button. |
| **Error (Invalid login)** | Generic `"Invalid email or password"` with `request_id` chip; preserves email field, clears password field, moves focus back to password. |
| **Error (SSO callback failed)** | Card displays error code (`sso_state_mismatch` or `account_inactive`), `request_id`, and `[Try email sign-in]` fallback. |
| **Error (Token revocation 409)** | Explains `"Token already expired or revoked"` and offers `[Refresh list]`. |
| **Offline** | Disable SSO/Login/Create Token buttons with banner: `"You appear offline. Reconnect to authenticate or manage tokens."` |
| **Reduced Motion** | Spinner replaced by static clock icon + `"Verifying…"`; step transitions snap instantly (`0ms`). |

---

## 8. First-Run Observatory Tour (Optional & Skippable)
Triggered once after accepting the Privacy Pledge (`[Skip tour]` always visible, `Esc` dismisses immediately):
1. **Spotlight 1 — Top Bar Privacy Meter:** *"This meter updates live. Green means k>=5; amber means small cells are masked; red blocks differencing."*
2. **Spotlight 2 — Version & Licence Bar:** *"Every chart and table is pinned to this dataset version and snapshot tuple."*
3. **Spotlight 3 — Epistemic Legend:** *"Unknown (hatched ◌) is never drawn like Verified absent (○)."*
4. **Spotlight 4 — Research Copilot Dock (`Ctrl+/`):** *"Ask for a plan before running analyses, or type `/hunt`, `/tune`, `/run`."*

---

## 9. Keyboard Shortcuts & Accessibility (WCAG 2.2 AA)

| Shortcut / Key | Behavior |
| :--- | :--- |
| `Tab` / `Shift+Tab` | Moves through SSO -> Email -> Password -> Show -> Submit -> Footer links in strict DOM order |
| `Enter` | Submits login or pledge confirmation when valid |
| `Ctrl+C` (in Token Reveal) | Copies token and triggers `role="status"` announcement `"Token copied to clipboard"` |
| `Esc` | Closes Token Creation drawer or Re-auth modal, restoring focus to trigger |

- **Password visibility toggle:** `<button type="button" aria-pressed={shown} aria-label="Show password">`.
- **Error announcements:** `role="alert"` on inline error banner; `aria-invalid="true"` + `aria-describedby` linking inputs to exact error text.
- **Autocomplete:** `autocomplete="username"` on email, `autocomplete="current-password"` on password, `autocomplete="off"` on token-name confirmation.
- **Minimum target size:** All buttons, checkboxes, and portal cards meet `>= 40x40px` hit target on auth pages and `>= 32x32px` on dense token tables.
- **Color independence:** Active/Expired/Revoked token statuses use `● Active`, `◌ Expired`, `✕ Revoked` glyphs + text labels.
- **Screen-reader pledge progress:** Heading receives programmatic focus (`tabIndex={-1}`) on route transition to `/research/pledge` so assistive tech immediately reads *"Step 2 of 2: Observatory Pledge & Intended Use"*.

---

## 10. Backend API & New Research-Service Mappings

| Feature | Endpoint / Contract | Status |
| :--- | :--- | :--- |
| Email/password login | `POST /auth/token` (`TokenRequest` -> `TokenResponse`, Argon2id + throttle) | Existing (`app/api/routers/auth.py`) |
| Refresh token rotation | `POST /auth/refresh` (`RefreshRequest` -> `TokenResponse`) | Existing (`app/api/routers/auth.py`) |
| Caller introspection | `GET /me` (`user_id`, `role`, `cohort_scopes`, `feature_flags`) | Existing (`app/api/routers/auth.py`) |
| Audit trail of logins | `auth.login`, `auth.login_failed` in `AuditRepository` | Existing |
| Institutional SSO (OIDC/SAML) | `GET /auth/sso/providers`, `POST /auth/sso/callback` | **NEW** auth extension |
| Privacy pledge ledger | `GET /research/pledge`, `POST /research/pledge/accept` | **NEW** research-service |
| Scoped API tokens CRUD | `GET / POST /research/api-tokens`, `DELETE /research/api-tokens/:id` | **NEW** research-service |
| Token usage & suppression telemetry | `GET /research/api-tokens/:id/usage` | **NEW** research-service |

---

## 11. Anti-Patterns ("Never Do")

| Anti-Pattern | Why It Fails Security or UX | Required Alternative |
| :--- | :--- | :--- |
| Trusting `?portal=research` on the client | Allows role probing or unauthorized UI shell flashes | Always gate on server JWT `role === "RESEARCHER"` |
| Allowing API tokens to omit `k<5` suppression | Creates a programmatic backdoor to re-identify individuals | Enforce `pool_and_suppress(min_cell=5)` inside API middleware identically to UI |
| Re-displaying plaintext API tokens after creation | Increases leak surface via screenshots and shared sessions | Hash at rest, show once on creation, display prefix only thereafter |
| Using dark-pattern pre-checked Privacy Pledge boxes | Undermines informed research governance | Require explicit user check before enabling `[Enter Cohort Observatory]` |
| Showing `"No account found for this email"` | Enables account enumeration attacks | Return identical `"Invalid email or password"` copy with constant-time verify |
| Hiding the `SYNTHETIC DATA` pill on `/login` | Misleads reviewers into treating demo cohorts as consented human data | Keep persistent `SYNTHETIC DATA` pill visible until deployment disables it |
| Automatically logging out without warning during edits | Destroys in-progress Cohort Builder filters or notebook drafts | Warn at 2 minutes left, autosave draft locally, offer in-place re-auth |
| Storing refresh tokens in `localStorage` | Exposes long-lived credentials to XSS attacks | Use `HttpOnly; Secure; SameSite=Strict` cookies in production |

---

## 12. QA Acceptance Checklist
- [ ] Trying `/login?portal=research` with a `STUDENT` or `CLINICIAN` account never mounts `/research/*` and offers the correct portal link.
- [ ] HTTP `429` (`E_RATE`) renders deterministic countdown from `Retry-After`.
- [ ] Privacy Pledge blocks entry to `/research/overview` until all required checkboxes are explicitly toggled.
- [ ] Newly created API token clears from React memory immediately after modal dismissal.
- [ ] Revoking an active token requires exact typed token name match.
- [ ] Token scopes cannot exceed the caller's `GET /me` `cohort_scopes`.
- [ ] Audit log verifies `auth.login` and `auth.login_failed` events without leaking passwords or raw emails.
- [ ] Screen reader announces password toggle state, inline validation errors, and clipboard copy confirmation.
- [ ] First-run tour is skippable via button or `Esc` and never re-appears once dismissed.
