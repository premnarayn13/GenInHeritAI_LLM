# 02 — Login, Portal Chooser, MFA & Family Invite (GenInherit Care)

> **Portal**: GenInherit Care (`CLINICIAN` mode & `PATIENT_MEDIATED` Family mode)
> **Routes**: `/login`, `/login/care`, `/login/mfa`, `/login/intended-use`, `/login/tour`, `/invite/:token`
> **Ideology**: Calm, authoritative entry that establishes trust, clarifies scope (`SYNTHETIC DATA` + decision-support notice), enforces server-side role truth, and offers a warm, large-print path for invited family members.
> **Backend anchor**: `POST /v1/auth/token`, `POST /v1/auth/refresh`, `GET /v1/me`, RS256 15-min access JWT + opaque rotating refresh token, rate-limited after 5 failures (`429 E_RATE`), `F001`, `F002`, `F105`.

---

## 1. Entry Flow Architecture

```text
+---------------+    [Sign in]    +------------------+   pick Care   +--------------------+
| Landing Page  | --------------> |  Portal Chooser  | ------------> |  Care Credentials  |
| (external)    |                 | Care|Learn|Res.  |               |  (email + pwd)     |
+---------------+                 +------------------+               +---------+----------+
                                           |                                   |
                              invite link  | (direct bypass)         200 OK (requires MFA)
                                           v                                   v
                                  +--------------------+             +--------------------+
                                  |  Family Invite     |             |   MFA Challenge    |
                                  |  Link + 6-digit    |             |  TOTP / WebAuthn   |
                                  |  Code (large text) |             |  + recovery code   |
                                  +---------+----------+             +---------+----------+
                                            |                                  |
                                            +----------------+-----------------+
                                                             v
                                              +------------------------------+
                                              | Intended-Use Acknowledgement |
                                              | (first login per portal)     |
                                              +--------------+---------------+
                                                             |
                                            first run only   v
                                              +------------------------------+
                                              | First-Run Tour (skippable)   |
                                              +--------------+---------------+
                                                             |
                                      +----------------------+----------------------+
                                      v                                             v
                           /care/today (Clinician)                      /care/family/home (Family)
```

### 1.1 Golden Auth Rule: *The Card Is a Hint; the Server Decides*
If a user with role `STUDENT` clicks the **Care** card and enters valid credentials, the frontend **never** fakes a Care screen or silently drops them into a degraded page. Instead, it renders a calm inline mismatch panel:
> *"This account is not enabled for the clinical workspace. Your account has access to **GenInherit Learn**. Continue to Learn?"* — `[Go to GenInherit Learn]` `[Use another account]`.

---

## 2. Screen Wireframes

### 2.1 Portal Chooser (`/login`)

```text
+---------------------------------------------------------------------------------------------------+
| [Logo] GenInherit                                          [SYNTHETIC DATA]   [Intended use] [?]  |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|                          Choose your workspace to sign in                                         |
|                 One verified inheritance truth, shaped for your work.                             |
|                                                                                                   |
|  +---------------------------+  +---------------------------+  +---------------------------+      |
|  | [*] CARE                  |  | [o] LEARN                 |  | [ ] RESEARCH              |      |
|  | Clinical & family         |  | Learning lab              |  | Research studio           |      |
|  | workspace                 |  |                           |  |                           |      |
|  |                           |  | Practise inheritance      |  | Explore de-identified     |      |
|  | Interpret a family's      |  | reasoning on safe,        |  | cohorts and reproduce     |      |
|  | inheritance with evidence |  | synthetic families.       |  | every result.             |      |
|  | you can defend.           |  |                           |  |                           |      |
|  |                           |  |                           |  |                           |      |
|  | [!] Research use only     |  | [pill] Synthetic data     |  | [!] Aggregates only;      |      |
|  |     until clinically      |  |        only               |  |     cells < 5 hidden      |      |
|  |     validated             |  |                           |  |                           |      |
|  |                           |  |                           |  |                           |      |
|  | [ Enter Care         -> ] |  | [ Enter Learn        -> ] |  | [ Enter Research     -> ] |      |
|  +---------------------------+  +---------------------------+  +---------------------------+      |
|                                                                                                   |
|  -----------------------------------------------------------------------------------------------  |
|  Have a family invitation link from your care team?   [ Open family invite sign-in -> ]           |
|                                                                                                   |
|  Footer: Decision support for qualified professionals; not a diagnostic device.  Privacy · Audit  |
+---------------------------------------------------------------------------------------------------+
```

**Visual spec**: Canvas is `brand-50` (`#F2F7FE`) with subtle radial top wash (`radial-gradient(60% 45% at 50% 0%, #EBF3FF 0%, #F2F7FE 100%)`). Cards are `surface` (`#FFFFFF`), `1px solid #DCE5F1`, `radius: 10px`, equal height (`grid-cols-3 gap-5 max-w-[1040px]`). The **Care** card uses a `3px` top accent bar in `--portal-accent` (`#1252B8`) and a clean hovered border transition to `#2F7BEA`. No hero illustrations or stock doctor photos—pure calm clinical geometry.

### 2.2 Care Clinician Credentials (`/login/care`)

```text
+---------------------------------------------------------------------------------------------------+
| <- Back to workspaces       [Logo] GenInherit Care         [SYNTHETIC DATA]   [Intended use]      |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|       +--------------------------------------------+   +----------------------------------+       |
|       | [pill] Clinician workspace                 |   | Security & session details       |       |
|       | Sign in to GenInherit Care                 |   |                                  |       |
|       |                                            |   | ● RS256 signed 15-min sessions   |       |
|       | [! Research use only until clinically      |   | ● MFA required for clinician     |       |
|       |    validated]                              |   |   accounts                       |       |
|       |                                            |   | ● Auto-locks after 15 min idle   |       |
|       | Work email                                 |   | ● Every view & run is logged in  |       |
|       | +----------------------------------------+ |   |   the BLAKE2b audit chain        |       |
|       | | dr.meera.nair@clinic.example           | |   |                                  |       |
|       | +----------------------------------------+ |   | -------------------------------- |       |
|       |                                            |   | Invited family member?           |       |
|       | Password                                   |   | Family accounts use a link +     |       |
|       | +----------------------------------+-----+ |   | 6-digit code in large print.     |       |
|       | | ••••••••••••••••••               | [o] | |   | [ Switch to Family sign-in -> ]  |       |
|       | +----------------------------------+-----+ |   +----------------------------------+       |
|       |                                            |                                              |
|       | [ Sign in & continue to MFA          -> ]  |                                              |
|       |                                            |                                              |
|       | ------------------------------------------ |                                              |
|       | Single Sign-On: [ Institutional SSO ]      |                                              |
|       | Trouble signing in? Contact clinic admin.  |                                              |
|       +--------------------------------------------+                                              |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

### 2.3 MFA Challenge (`/login/mfa`)

```text
+---------------------------------------------------------------------------------------------------+
|  +---------------------------------------------------------------------------------------------+  |
|  |  Step 2 of 2 · Multi-factor verification                              [Cancel & sign out]   |  |
|  |                                                                                             |  |
|  |  Verify it's you, Dr. Meera Nair                                                            |  |
|  |  Enter the 6-digit code from your authenticator app, or tap your security key.              |  |
|  |                                                                                             |  |
|  |     +---+  +---+  +---+    +---+  +---+  +---+                                              |  |
|  |     | 4 |  | 8 |  | 2 |  - | 9 |  | 1 |  | _ |    (auto-advances; paste-friendly)           |  |
|  |     +---+  +---+  +---+    +---+  +---+  +---+                                              |  |
|  |                                                                                             |  |
|  |  [ Verify & open workspace -> ]        [ Use WebAuthn passkey ]                             |  |
|  |                                                                                             |  |
|  |  Lost your device?  [ Enter a one-time recovery code ]                                      |  |
|  |                                                                                             |  |
|  |  [i] Policy: Clinician MFA tokens expire every 30s. Re-verification required after lock.    |  |
|  +---------------------------------------------------------------------------------------------+  |
+---------------------------------------------------------------------------------------------------+
```

### 2.4 Family Invite Sign-In (`/invite/:token`) — Large Print, Warm & Calm

Density automatically switches to `data-density="family"` (`17px` body, `48px` controls, `1.65` line height, max reading width `520px`, zero jargon).

```text
+---------------------------------------------------------------------------------------------------+
|  [Logo] GenInherit Care · Family Space                                 [Text size: A- | A | A+]   |
+---------------------------------------------------------------------------------------------------+
|                                                                                                   |
|          +-----------------------------------------------------------------------------+          |
|          |                                                                             |          |
|          |  Welcome. Your care team shared a private page with you.                    |          |
|          |                                                                             |          |
|          |  Shared by:  Clinic Genetics Team                                           |          |
|          |  Link status: ● Ready to open (expires in 6 days)                           |          |
|          |                                                                             |          |
|          |  Enter the 6-digit code your care team gave you:                            |          |
|          |  (We sent it by letter, phone call, or text message.)                       |          |
|          |                                                                             |          |
|          |      +-----+  +-----+  +-----+     +-----+  +-----+  +-----+                |          |
|          |      |  3  |  |  7  |  |  1  |  -  |  5  |  |  0  |  |  8  |                |          |
|          |      +-----+  +-----+  +-----+     +-----+  +-----+  +-----+                |          |
|          |                                                                             |          |
|          |  +-----------------------------------------------------------------------+  |          |
|          |  |                      Open my family page  ->                          |  |          |
|          |  +-----------------------------------------------------------------------+  |          |
|          |                                                                             |          |
|          |  [?] Need help? Call your care team or read aloud [Play audio]              |          |
|          |                                                                             |          |
|          |  Note: This page shows only what your clinician chose to share.             |          |
|          |  No unexpected medical predictions appear here.                             |          |
|          +-----------------------------------------------------------------------------+          |
|                                                                                                   |
+---------------------------------------------------------------------------------------------------+
```

### 2.5 Intended-Use Acknowledgement & First-Run Tour

Rendered once per user per portal (or re-shown when `intended_use_version` bumps). A calm single-column bento card (`max-w-[640px]`):
- Clinician summary bullets: (1) decision support for qualified professionals, **not a diagnostic device**; (2) outputs separate Observed / Inferred / Unknown; (3) nothing is released to families without explicit clinician approval; (4) current deployment shows `SYNTHETIC DATA` only.
- Checkbox: `I understand these limits and my responsibility as a qualified user.` (primary button stays disabled until checked).
- Optional **4-step skippable first-run tour** highlighting: Top Bar `v7` version badge, `Ctrl+K` palette, Pedigree Studio epistemic legend, and `Case Copilot` dock (`Skip tour` always visible; `Esc` skips).

### 2.6 Session Timeout Warning & Care Auto-Lock Modal

```text
+-------------------------------------------------------+
|  [!] Your session expires in 01:47                    |
|                                                       |
|  To protect patient-context records, GenInherit Care  |
|  auto-locks after 15 minutes of inactivity.           |
|  Your unsaved draft in Family F-042 is preserved.     |
|                                                       |
|  [ Stay signed in ]            [ Lock now ]           |
+-------------------------------------------------------+
```

When locked, the workspace blurs behind an opaque `#F2F7FE` privacy veil (so **zero PHI stays visible on a clinic wall monitor**!) and shows only the clinician's initials, lock timestamp, and password/passkey unlock field.

---

## 3. Exact CSS / Tailwind Component Specs

```css
.portal-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-card);
  padding: 28px 24px 24px;
  position: relative;
  overflow: hidden;
  transition: border-color var(--dur-base) var(--ease-clinical),
              transform var(--dur-base) var(--ease-clinical);
}
.portal-card::before {
  content: "";
  position: absolute;
  inset: 0 0 auto 0;
  height: 3px;
  background: var(--line);
  transition: background-color var(--dur-base) var(--ease-clinical);
}
.portal-card[data-portal="care"]::before {
  background: var(--portal-accent);
}
.portal-card:hover,
.portal-card:focus-within {
  border-color: var(--portal-accent-bright);
  transform: translateY(-2px);
}
.otp-digit {
  width: 48px;
  height: 56px;
  text-align: center;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 24px;
  font-weight: 600;
  color: var(--ink-900);
  background: var(--surface);
  border: 1px solid var(--line);
  border-radius: var(--radius-ctrl);
  transition: border-color var(--dur-fast) var(--ease-clinical);
}
.otp-digit:focus {
  outline: none;
  border-color: var(--brand-500);
  box-shadow: var(--focus-ring);
}
/* Family mode enlarges tap/readability */
[data-density="family"] .otp-digit {
  width: 56px;
  height: 64px;
  font-size: 28px;
}
.privacy-lock-veil {
  position: fixed;
  inset: 0;
  z-index: 700;
  background: rgba(242, 247, 254, 0.985);
  display: grid;
  place-items: center;
}
```

---

## 4. TypeScript Prop & Data Contracts

```ts
export type BackendRole = 'CLINICIAN' | 'PATIENT_MEDIATED' | 'RESEARCHER' | 'STUDENT';
export type PortalChoice = 'care' | 'learn' | 'research';

export interface TokenResponse {
  access_token: string;         // 15-minute RS256 JWT (kept in memory only!)
  refresh_token: string;        // Opaque rotating refresh token
  token_type: 'bearer';
  expires_in: number;           // 900 seconds
}

export interface MeResponse {
  user_id: string;
  email: string;
  display_name: string;
  role: BackendRole;
  family_scopes: string[];
  cohort_scopes: string[];
  mfa_verified: boolean;
  intended_use_accepted_version: string | null;
  feature_flags: {
    synthetic_only: boolean;
    sso_enabled: boolean;
    family_invites_enabled: boolean;
    idle_lock_minutes: number;  // Default 15 for Care
  };
}

export interface PortalCardProps {
  portal: PortalChoice;
  headline: string;
  subline: string;
  warningText?: string;
  badgeText?: string;
  isHighlighted?: boolean;
  onSelect: (portal: PortalChoice) => void;
}

export interface LoginFormState {
  email: string;
  password: string;
  showPassword: boolean;
  submitting: boolean;
  attemptsRemaining: number | null;
  retryAfterSeconds: number | null;
  error: ProblemDetails | null;
  roleMismatch: { actualRole: BackendRole; suggestedPortal: PortalChoice } | null;
}

export interface ProblemDetails {
  type: string;
  title: string;
  status: number;
  detail?: string;
  code:
    | 'E_AUTH'
    | 'E_POLICY'
    | 'E_RATE'
    | 'E_VALIDATION'
    | 'E_INTERRUPTED'
    | 'E_INTERNAL';
  request_id: string;
}

export interface FamilyInviteContext {
  token: string;
  clinic_label: string;         // Never leaks clinician private ID or family surname
  expires_at_iso: string;
  status: 'active' | 'expired' | 'revoked' | 'used';
  text_scale: 1 | 1.125 | 1.25;
}

export interface MfaChallengeProps {
  userDisplayName: string;
  allowWebAuthn: boolean;
  allowRecoveryCode: boolean;
  onVerifyTotp: (sixDigitCode: string) => Promise<void>;
  onVerifyWebAuthn: () => Promise<void>;
  onVerifyRecovery: (code: string) => Promise<void>;
  onCancel: () => void;
}
```

---

## 5. Interaction Flows & Edge Cases

### 5.1 Silent Token Refresh & Multi-Tab Sync
- Access JWT (`15m` RS256) resides in React memory (never `localStorage`, mitigating XSS exfiltration).
- At `T - 120s` before expiry, the client calls `POST /v1/auth/refresh` with the opaque refresh token (serialized behind a cross-tab `BroadcastChannel('geninherit-auth')` mutex so two tabs never race a rotating refresh token!).
- If the refresh succeeds, active SSE streams continue transparently and swap headers on reconnect.
- If the refresh returns `401 E_AUTH`, display the re-auth modal without losing unsaved drafts in the composer.

### 5.2 Rate Limiting (`429 E_RATE`)
- Backend throttles after **5 failed attempts** and returns `Retry-After` header.
- UI freezes the submit button, swaps copy to `"Too many attempts. Try again in 00:42."` with a tabular countdown timer (`aria-live="polite"` announcing at 30s, 10s, and 0s only—not every tick).
- Password field retains focus; password value is cleared for security.

### 5.3 Family Invite Token Lifecycle
| Status | UI Message (plain, calm language) | Action |
| :--- | :--- | :--- |
| `active` | *"Ready to open. Enter the 6-digit code from your care team."* | Shows 6-box code entry |
| `expired` | *"This link has expired for your privacy. Please ask your care team for a new link."* | Shows clinic phone/help action |
| `revoked` | *"Your care team closed this link. No action is needed from you."* | Offers link back to home |
| `wrong code` | *"That code didn't match. Please check the 6 digits and try again."* | Clears inputs, keeps cursor on box 1 |

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | Screen Treatment |
| :--- | :--- |
| **Initial Boot (`GET /v1/me`)** | Centered Care emblem + crisp 2-bar static/shimmer skeleton on `brand-50` (`< 200ms` fast path). Never flashes the Login form for already-authenticated users. |
| **Submitting Credentials** | Button width locks (`min-w`) to prevent shift; label switches to `"Signing in..."` with inline `14px` monochrome arc spinner; inputs remain readable but `aria-busy="true"`. |
| **Invalid Credentials (`401 E_AUTH`)** | Single inline banner (`status-danger-soft`, `#991B1B` text) reading `"Email or password didn't match. Please try again."` — intentionally ambiguous to prevent account enumeration. Shows `request_id` in mono caption. |
| **Server Unavailable (`503 E_INTERRUPTED`)** | Calm amber banner: `"Sign-in service is temporarily unavailable. Please retry in a moment."` with copyable `X-Request-ID`. |
| **Offline** | Disables submit button and displays `"No internet connection — cannot verify sign-in right now."` Auto-re-enables when connectivity returns. |
| **Reduced Motion** | Disables card `-2px` hover lift, smooth slide between step 1/2/intended-use, and spinner rotation (swaps spinner for crisp `"..."` ellipsis). |

---

## 7. Keyboard Shortcuts

| Shortcut | Screen | Action |
| :--- | :--- | :--- |
| `1`, `2`, `3` | Portal Chooser | Focuses Care (`1`), Learn (`2`), or Research (`3`) card (`Enter` opens). |
| `Enter` | Credentials / MFA | Submits current form cleanly. |
| `Ctrl+V` | MFA / Invite OTP | Pastes 6 digits (stripping spaces/dashes) across all 6 boxes and focuses Verify. |
| `Backspace` | MFA / Invite OTP | Clears current box and moves focus backward if empty. |
| `Escape` | Tour / Recovery modal | Closes overlay safely (returns focus to opener). |

---

## 8. WCAG 2.2 AA Rules

- **No cognitive-function test blocking (WCAG 3.3.8)**: Password inputs include `autocomplete="current-password"`, allow paste (`onPaste` never blocked!), and provide a clear reveal toggle (`aria-label="Show password"` / `"Hide password"`). WebAuthn passkeys are supported alongside TOTP.
- **Form semantics**: Every input links a visible `<label htmlFor>`, inline error via `aria-describedby`, and `aria-invalid="true"` when invalid.
- **Live regions**: Auth errors use `role="alert"`; OTP countdown updates politely at key intervals only.
- **Family mode**: Enforces `>= 16px` font (`17px` default), `>= 48px` hit targets, `A- / A / A+` scaler, and optional `Read aloud` (`speechSynthesis` button, gracefully hidden if unsupported).
- **Focus management**: Step transitions (Chooser -> Credentials -> MFA -> Intended-Use) explicitly move focus to the step's `<h1>` with `tabIndex={-1}` so screen readers immediately announce the new stage.

---

## 9. Backend API & Function Mappings

| Screen / Action | Endpoint / Contract | Backend Reality / Notes |
| :--- | :--- | :--- |
| Credentials submit | `POST /v1/auth/token` | Returns 15m RS256 access JWT + opaque refresh token; throttled after 5 failures (`429 E_RATE`). |
| Silent token rotation | `POST /v1/auth/refresh` | Atomic rotation of opaque refresh token; invalidates previous token. |
| Role check & feature flags | `GET /v1/me` | Authoritative `role`, `family_scopes`, `cohort_scopes`, `feature_flags`. UI enforces route guard `/care/*`, backend enforces API guard (`F001`, `F002`). |
| Login / lock / logout audit | Backend auth middleware | Emits immutable BLAKE2b hash-chained entry (`F105 audit_logger`). |
| Error rendering | Any `/v1/auth/*` failure | RFC 9457 `application/problem+json` (`E_AUTH`, `E_POLICY`, `E_RATE`, `E_VALIDATION`, `E_INTERNAL`). |
| **Backend gap note (Phase-3+)** | MFA verify, SSO callback, and Family Invite code exchange | Existing Phase-3 backend provides `POST /v1/auth/token` + `refresh` + `GET /v1/me`; dedicated `/v1/auth/mfa/verify`, `/v1/auth/webauthn/*`, and `/v1/invites/{token}/redeem` endpoints are planned companion auth routes (UI isolates them behind `AuthAdapter` interface so mock/SSO/local JWT swap seamlessly). |

---

## 10. Anti-Patterns to Avoid

1. **NO storing access JWTs in `localStorage` or `sessionStorage`**: Hold short-lived RS256 tokens strictly in memory.
2. **NO trusting the selected portal card for authorization**: Never route a `STUDENT` into `/care` based on client click state; always gate on `GET /v1/me` `role`.
3. **NO blocking password paste or autofill**: Breaks password managers and fails WCAG 3.3.8 (Accessible Authentication).
4. **NO account enumeration copy**: Never say `"No account exists with that email"` or `"Wrong password for Dr. Nair"`. Use uniform mismatch text.
5. **NO leaving PHI visible behind an idle-lock modal**: Always cover the workspace with an opaque privacy veil (`--brand-50`), never just a dim scrim.
6. **NO silent concurrent refresh-token races**: Always serialize refresh calls across browser tabs so rotating tokens don't forcibly log out the user.
7. **NO clinical jargon on the Family Invite page**: Never display words like `"RS256"`, `"JWT"`, `"TOTP"`, `"PATIENT_MEDIATED"`, or `"epistemic"`.
8. **NO auto-checking the Intended-Use checkbox**: Requires explicit affirmative user click before entering the portal.
9. **NO unthrottled OTP retry loops**: Respect `Retry-After` headers verbatim and display countdown cleanly.
10. **NO hiding the `SYNTHETIC DATA` pill on login screens**: Trust starts before authentication—show synthetic status right on the Portal Chooser.

---

## 11. Concrete REST Payloads & Error Envelope Examples

```json
// POST /v1/auth/token — 200 OK
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "rt_01JXYZ8A9B2C3D4E5F6G7H8J9K",
  "token_type": "bearer",
  "expires_in": 900
}

// POST /v1/auth/token — 429 Too Many Requests (RFC 9457)
{
  "type": "https://geninherit.local/errors/E_RATE",
  "title": "Too many sign-in attempts",
  "status": 429,
  "detail": "Sign-in is temporarily paused. Please wait before trying again.",
  "code": "E_RATE",
  "request_id": "req_01JXYZ99AA11BB22CC33"
}

// GET /v1/me — 200 OK (Care Clinician)
{
  "user_id": "usr_cln_04",
  "email": "dr.meera.nair@clinic.example",
  "display_name": "Dr. Meera Nair",
  "role": "CLINICIAN",
  "family_scopes": ["fam_042", "fam_019", "fam_018", "fam_091"],
  "cohort_scopes": [],
  "mfa_verified": true,
  "intended_use_accepted_version": "2026.1",
  "feature_flags": {
    "synthetic_only": true,
    "sso_enabled": false,
    "family_invites_enabled": true,
    "idle_lock_minutes": 15
  }
}
```

---

## 12. Responsive Layouts, i18n Keys & QA Acceptance Checklist

### 12.1 Mobile & Tablet Adaptation (`< 768px`)
- **Portal Chooser**: Stacks `Care` → `Learn` → `Research` vertically (`gap-4`), preserving `3px` `#1252B8` top rail on Care card; Family Invite bar sits pinned beneath the third card.
- **Credentials & MFA**: Collapses the right-hand `"Security & session details"` sidebar card into an expandable `<details>` accordion (`"View security & session policy"`) beneath the primary form.
- **OTP Inputs**: Shrink slightly to `42×50px` on `320px` screens so all 6 digits stay cleanly on a single line with zero horizontal scroll.
- **Family Invite**: Single column full-bleed card, `48px` primary button (`width: 100%`), `A- / A / A+` bar stays pinned inside sticky minimal header.

### 12.2 Canonical i18n Keys (English Active; Tamil / Hindi Ready)
| Key | English Copy (`en`) | Context |
| :--- | :--- | :--- |
| `auth.chooser.title` | `Choose your workspace to sign in` | `/login` H1 |
| `auth.care.headline` | `Clinical and family workspace` | Care card |
| `auth.care.warning` | `Research use only until clinically validated` | Care card notice |
| `auth.mismatch.body` | `This account is not enabled for the clinical workspace.` | Role mismatch panel |
| `auth.mfa.title` | `Verify it's you, {name}` | `/login/mfa` H1 |
| `auth.invite.welcome` | `Welcome. Your care team shared a private page with you.` | Family invite H1 |
| `auth.lock.countdown` | `Your session expires in {mm}:{ss}` | Timeout warning |
| `auth.error.invalid` | `Email or password didn't match. Please try again.` | `401 E_AUTH` |

### 12.3 Production QA / Storybook Acceptance Checklist
- [ ] Verify Portal Chooser displays `SYNTHETIC DATA` pill and all 3 cards have identical height across `1024px`, `1280px`, `1440px`.
- [ ] Verify pasting `"482-910"` into MFA box 1 fills all 6 boxes, strips the dash, and focuses Verify button.
- [ ] Verify entering a `STUDENT` account on the Care card displays the mismatch card offering `Go to GenInherit Learn` (never lands on `/care`).
- [ ] Verify idle timer modal triggers at `13:00` (2-minute warning) and opaque `#F2F7FE` veil hides 100% of underlying DOM text at `15:00`.
- [ ] Verify `document.cookie` / `localStorage` contain zero access JWTs or clinical family payloads after login.
- [ ] Verify axe-core passes zero violations on `/login`, `/login/care`, `/login/mfa`, and `/invite/:token` at `200%` zoom.
- [ ] Verify `BroadcastChannel` refresh mutex fires exactly **one** `POST /v1/auth/refresh` when 3 tabs approach token expiry simultaneously.

