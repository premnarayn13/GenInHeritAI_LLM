# GenInherit Learn — 02. Login, Onboarding & Synthetic Safety Gate

```text
================================================================================
 DOCUMENT   : 02_login_onboarding_and_synthetic_safety_gate.md
 PORTAL     : GenInherit Learn ("The Pedigree Dojo")
 ROUTE SCOPE: /login, /login/learn, /learn/onboarding, /learn/safety-gate
 DATA SCOPE : SYNTHETIC DATA ONLY (hard server + UI enforcement)
 STATUS     : Production-grade UI/UX Design Specification v1.0
 IDEOLOGY   : "Mistakes are free here because every family is synthetic."
================================================================================
```

## 1. Entry Architecture & End-to-End Flow

Learn shares the unified `/login` gateway with Care and Research, where the
selected portal card is strictly a **UI hint** — the server's JWT `role` claim
from `POST /auth/token` decides portal access. First-time students pass through
a mandatory, one-time **Synthetic Safety Gate** (intended-use + "no real patient
data" pledge) before entering an optional 60-second **Epistemic Primer Tour**.

```text
Landing Page
   |
   v [Sign in]
+-----------------------------------------------------------------------+
| /login — Portal Chooser (3 Blue-White Cards)                          |
|  [ Care ]          [ Learn (Sky-Cyan Accent) ]          [ Research ]  |
+------------------------------------+----------------------------------+
                                     | click Learn
                                     v
+-----------------------------------------------------------------------+
| /login/learn — Credentials (Email/Password or Institutional SSO)      |
|   POST /auth/token  -->  Argon2id + throttle + JWT (role: student)    |
+------------------------------------+----------------------------------+
                                     |
          +--------------------------+--------------------------+
          | role !== 'student'                                  | role === 'student'
          v                                                     v
   Role-Mismatch Interstitial                         First login for Learn?
   "Not enabled for Learn"                            |         |
   [Go to my portal: Care/Research]                   | Yes     | No
                                                      v         v
                                     Synthetic Safety Gate   /learn/home
                                     (checkbox + pledge)
                                              |
                                              v
                                     Diagnostic Calibration (Optional)
                                     & 4-Stop Epistemic Tour (Skippable)
                                              |
                                              v
                                         /learn/home
```

---

## 2. ASCII Wireframes

### 2.1 Portal Chooser (`/login`) — Learn Card Focus

```text
+------------------------------------------------------------------------------+
|  [G] GenInherit                                     [Help]  [Language: EN v] |
+------------------------------------------------------------------------------+
|                                                                              |
|                      Choose your GenInherit workspace                        |
|               One verified reasoning engine. Three environments.             |
|                                                                              |
|  +-----------------------+  +-----------------------+  +-------------------+ |
|  | [+] CARE              |  | [o] LEARN  (Selected) |  | [#] RESEARCH      | |
|  | Clinical & Family     |  | The Pedigree Dojo     |  | Cohort Studio     | |
|  |                       |  |                       |  |                   | |
|  | Interpret a family's  |  | Practise inheritance  |  | Explore de-id     | |
|  | inheritance with      |  | reasoning on safe,    |  | cohorts and       | |
|  | defensible evidence.  |  | synthetic families.   |  | reproduce stats.  | |
|  |                       |  |                       |  |                   | |
|  | [! Research use only] |  | [SYNTHETIC DATA ONLY] |  | [Aggregates >= 5] | |
|  |                       |  |                       |  |                   | |
|  | [ Sign in to Care ->] |  | [ Start practising ->]|  | [ Sign in -> ]    | |
|  +-----------------------+  +-----------------------+  +-------------------+ |
|                                                                              |
|  Your account role on the server determines which workspace opens.           |
|  Need an account? Contact your university or training coordinator.           |
+------------------------------------------------------------------------------+
```

### 2.2 Learn Credentials Screen (`/login/learn`)

```text
+------------------------------------------------------------------------------+
|  <- All portals     [G] GenInherit | LEARN    [SYNTHETIC DATA ONLY]  [?]     |
+------------------------------------------------------------------------------+
|                                                                              |
|  +----------------------------------+  +----------------------------------+  |
|  | Sign in to GenInherit Learn      |  |  THE PEDIGREE DOJO               |  |
|  | Safe, synthetic practice lab.    |  |                                  |  |
|  |                                  |  |  [●] Observed   [○] Absent       |  |
|  | [ Continue with University SSO ] |  |  [◌] Unknown    [◐] Conflict     |  |
|  |                                  |  |                                  |  |
|  | -------- or use email ---------  |  |  "You reason first; the engine   |  |
|  |                                  |  |   checks you; the AI coaches,    |  |
|  | Email                            |  |   it does not hand over answers."|  |
|  | [ student@university.edu       ] |  |                                  |  |
|  |                                  |  |  Mini interactive pedigree       |  |
|  | Password                         |  |  preview (II-2 hatched = ?)      |  |
|  | [ ••••••••••••••         [eye] ] |  |      (I-1)--[]--(I-2)            |  |
|  |                                  |  |          |                       |  |
|  | [ Sign in to Learn             ] |  |      [II-1 ●]  (II-2 ◌ ?)        |  |
|  |                                  |  |                                  |  |
|  | [x] Keep me signed in (7 days)   |  |  Hover/tap II-2: "Untested is    |  |
|  | Forgot password?                 |  |  NEVER drawn like negative."     |  |
|  +----------------------------------+  +----------------------------------+  |
|                                                                              |
|  Educational use only · Never upload real patient data · Request ID: -       |
+------------------------------------------------------------------------------+
```

### 2.3 Mandatory Synthetic Safety Gate (`/learn/safety-gate`)

```text
+------------------------------------------------------------------------------+
|  [G] GenInherit | LEARN                        STEP 1 OF 2 · SAFETY AGREEMENT|
+------------------------------------------------------------------------------+
|                                                                              |
|            +----------------------------------------------------+            |
|            |  [shield-check]  Before you enter the dojo         |            |
|            |                                                    |            |
|            |  GenInherit Learn runs entirely on SYNTHETIC       |            |
|            |  pedigrees generated for education.                |            |
|            |                                                    |            |
|            |  Please confirm these three ground rules:          |            |
|            |                                                    |            |
|            |  [ ] 1. Educational practice, not medical advice.  |            |
|            |         Never use Learn outputs to diagnose, treat,|            |
|            |         or counsel a real person or family.        |            |
|            |                                                    |            |
|            |  [ ] 2. Never enter real patient information.      |            |
|            |         Do not type real names, medical record IDs,|            |
|            |         or real lab reports into chat, builder,  |            |
|            |         or Python code cells.                      |            |
|            |                                                    |            |
|            |  [ ] 3. Synthetic mistakes are safe and expected.  |            |
|            |         Every case uses fictional genomes so you   |            |
|            |         can test bold hypotheses freely.           |            |
|            |                                                    |            |
|            |  [x] I understand the intended-use statement (v1.2)|            |
|            |                                                    |            |
|            |  Reading comfort: (o) 16px Comfortable ( ) 18px Lg |            |
|            |  Starting level:  ( ) Beginner (o) Intermed ( ) Adv|            |
|            |                                                    |            |
|            |  [ Enter the Dojo -> ]   (enabled when all checked)|            |
|            |  [ Sign out ]                                      |            |
|            +----------------------------------------------------+            |
|                                                                              |
+------------------------------------------------------------------------------+
```

### 2.4 Interactive First-Run Tour Overlay (4 Stops, Skippable)

```text
+------------------------------------------------------------------------------+
| STOP 1/4: THE EPISTEMIC SYMBOLS                    [Skip tour]   [Next ->]   |
+------------------------------------------------------------------------------+
|  Spot the difference before you solve a single case:                         |
|                                                                              |
|  +---------------+   +---------------+   +---------------+                   |
|  |   (  ●  )     |   |   (  ○  )     |   |   ( ◌ /// )   |                   |
|  | Verified      |   | Verified      |   | UNKNOWN       |                   |
|  | Present       |   | Absent        |   | (Hatched!)    |                   |
|  +---------------+   +---------------+   +---------------+                   |
|                                                                              |
|  Quick check: Click the symbol that means "we have NOT tested this person."  |
|  -> Selecting [◌ ///] triggers teal ring + "Sharp eye! Never assume ○."      |
+------------------------------------------------------------------------------+
|  Remaining stops:  (2) Hint Budget   (3) Socratic Tutor   (4) Ctrl+K Palette |
+------------------------------------------------------------------------------+
```

### 2.5 Session Expiry Modal & Role-Mismatch Card

```text
+--------------------------------------+   +----------------------------------+
| Session expires in 01:47             |   | Wrong workspace for your account |
| Any worksheet draft is autosaved.    |   |                                  |
|                                      |   | Signed in as: clinician@hosp.org |
| [ Stay signed in ]   [ Sign out ]    |   | Role: Clinician                  |
+--------------------------------------+   | This account does not open Learn.|
                                           | [ Open GenInherit Care -> ]      |
                                           | [ Switch account ]               |
                                           +----------------------------------+
```

---

## 3. Exact CSS / Tailwind Specs

- **Page background:** `bg-brand-50` (`#F2F7FE`) with subtle top 3px accent strip:
  `bg-gradient-to-r from-[#0A2A5E] via-[#0B6B9E] to-[#0EA5E9]`.
- **Learn chooser card (active/hover):**
  `rounded-bento bg-surface border border-portal-border ring-2 ring-portal-soft p-6 transition-all duration-180 ease-dojo hover:border-portal-bright hover:shadow-pop`
- **Synthetic Data Pill (safety badge):**
  `inline-flex items-center gap-1.5 rounded-full bg-[#E8F6FD] border border-[#BAE6FD] px-3 py-1 text-xs font-semibold tracking-wider uppercase text-[#0B6B9E]`
- **Gate Checklist Row:**
  `flex items-start gap-3 p-4 rounded-card border border-line bg-white has-[:checked]:border-[#0B6B9E] has-[:checked]:bg-[#E8F6FD]/45 transition-colors duration-150`
- **Primary Button on Learn Entry:**
  `h-11 rounded-control bg-[#1252B8] text-white font-semibold text-base hover:bg-[#0A2A5E] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#0EA5E9] focus-visible:ring-offset-2 disabled:bg-[#DCE5F1] disabled:text-[#7A8798] disabled:cursor-not-allowed`
- **SSO Button:**
  `h-11 rounded-control bg-white border border-line text-ink-900 font-medium hover:bg-brand-50 hover:border-portal-border`

```css
/* Safety gate subtle entry animation */
@keyframes gateReveal {
  from { opacity: 0; transform: translateY(10px) scale(0.99); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.gate-card {
  animation: gateReveal 260ms var(--ease-emphasized) both;
}
/* Password field monospace dots for uniform width */
input[type="password"] {
  font-family: var(--font-mono);
  letter-spacing: 0.12em;
}
```

---

## 4. TypeScript Props & Data Contracts

```ts
// types/auth-learn.ts
export type ServerRole = 'clinician' | 'student' | 'researcher' | 'patient_mediated';

export interface LearnLoginRequest {
  email: string;
  password: string;
  portalHint: 'learn';
}

export interface AuthTokenResponse {
  access_token: string;
  refresh_token: string;
  expires_in: number;       // seconds (e.g. 900)
  role: ServerRole;
  user_id: string;
}

export interface SafetyGateAcceptance {
  intendedUseVersion: string;           // e.g. "learn-v1.2"
  acceptedEducationalOnly: boolean;
  acceptedNoRealPatientData: boolean;
  acceptedSyntheticExpectation: boolean;
  preferredReadingLevel: 'beginner' | 'intermediate' | 'advanced';
  preferredDensity: 'comfortable' | 'large';
  acceptedAtIso: string;
}

export interface OnboardingState {
  safetyGateCompleted: boolean;
  safetyGateVersion: string | null;
  tourCompleted: boolean;
  tourSkipped: boolean;
  diagnosticCompleted: boolean;
  epistemicMicroCheckPassed: boolean;
}

export interface LoginErrorViewModel {
  code: 'E_AUTH' | 'E_RATE' | 'E_ROLE_MISMATCH' | 'E_NETWORK' | 'E_SERVER';
  message: string;
  retryAfterSeconds?: number;
  requestId?: string;
  suggestedPortal?: 'care' | 'research';
}

export interface SyntheticSafetyGateProps {
  intendedUseVersion: string;
  onAccept: (payload: SafetyGateAcceptance) => Promise<void>;
  onSignOut: () => void;
  isSubmitting: boolean;
  error?: string | null;
}

export interface EpistemicTourStep {
  id: 'symbols' | 'hint_budget' | 'socratic_tutor' | 'command_palette';
  title: string;
  targetSelector: string;
  interactivePrompt?: {
    question: string;
    options: Array<{ id: string; label: string; glyph: string; correct: boolean }>;
    feedbackCorrect: string;
    feedbackRetry: string;
  };
}
```

---

## 5. Interaction Flows & Edge Cases

### 5.1 Credential Submit & Rate Limiting (`E_RATE`)

1. User submits email + password -> client trims email, disables button, shows inline spinner (`Signing in...`).
2. `POST /auth/token` fires.
3. **200 OK with `role === 'student'`:** Store `access_token` in memory (never `localStorage`), refresh token in httpOnly cookie (or rotated token store per deployment), fetch `GET /api/learn/v1/onboarding`. Route to `/learn/safety-gate` if `!safetyGateCompleted` or version bumped; else `/learn/home`.
4. **200 OK with `role !== 'student'`:** Never expose Learn nav. Render Role-Mismatch card pointing to the user's true portal. Do NOT reveal whether another email exists.
5. **401 (`E_AUTH`):** Constant generic message: *"Email or password didn't match. Check your spelling or reset your password."* Shake input container gently (`180ms` unless reduced motion).
6. **429 (`E_RATE`):** Disable submit button and render live `tabular-nums` countdown: *"Too many attempts. Try again in 0:42."* Derived directly from `retry_after` header/body (`container.login_throttle`).

### 5.2 Real-Data Leak Warning (Client Pre-Check During Onboarding)

Remind learners with an interactive example contrasting:
- **Safe:** `"Synthetic case SYN-014, proband II-1 affected, mother untested."`
- **Forbidden:** `"Patient R. Kumar, MRN 44812, clinic lab PDF."`
Note that the Pedigree Builder and Socratic Tutor composer also run client-side
pattern warnings if someone pastes MRN/SSN/email/phone patterns later.

### 5.3 Silent Token Refresh & Expiry UX

- At `expires_in - 120s`, call `POST /auth/refresh` silently.
- If refresh succeeds -> seamless continuation, no flash.
- If refresh fails (revoked / network offline) -> show modal with 120s countdown, preserve any unsaved worksheet/builder draft in `IndexedDB`, and offer **Sign in again** opening in-place overlay so learners never lose reasoning work.

---

## 6. Empty, Loading, Error, Offline & Reduced-Motion States

| State | UI Behaviour |
| :--- | :--- |
| **Loading (Checking session)** | Brand-50 canvas + centered GenInherit sky-cyan monogram ring pulsing gently (`<= 120ms` delay before showing shimmer so instant logins never flash). |
| **Empty (Fresh student account)** | Welcome card on `/learn/safety-gate` with clean 3-item pledge and zero overwhelming dashboards behind it. |
| **Error (Server 5xx / `E_AUTH` / `E_RATE`)** | Inline `role="alert"` banner with `status-danger` left accent stripe (`#DC2626`), clear human wording, and copyable `Request ID` for support. |
| **Offline** | Sign-in form disabled with amber notice: *"You appear to be offline. Reconnect to sign in to GenInherit Learn."* Previously cached glossary/reference stays readable. |
| **Reduced Motion** | Card hover transforms, error shake, monogram pulse, and `gateReveal` slide are suppressed; only instant opacity changes remain. |

---

## 7. Keyboard Shortcuts & Focus Management

| Shortcut / Key | Action |
| :--- | :--- |
| `Tab` / `Shift+Tab` | Natural order: Portal cards -> Email -> Password -> Eye toggle -> Submit -> SSO |
| `Enter` | Submit credentials or advance tour stop when primary button focused |
| `Space` | Toggle safety gate pledge checkboxes |
| `Escape` | Dismiss tour overlay (`Skip tour`) or close Forgot Password drawer |
| `ArrowLeft` / `ArrowRight` | Navigate between Care / Learn / Research cards on `/login` |

**Focus trap rules:** Safety Gate modal and Session Expiry modal trap focus
and announce heading via `aria-labelledby`. On tour completion or skip, focus
lands explicitly on the `/learn/home` main `<h1>` (`tabIndex={-1}`).

---

## 8. WCAG 2.2 AA Accessibility Rules

- **Authentication without cognitive burden (SC 3.3.8):** Password managers and paste (`onPaste`) are **fully enabled**; offer email/SSO passkey flow where available; zero CAPTCHA puzzles that block assistive tech.
- **No auto-timeout surprise (SC 2.2.1):** 2-minute visible warning with one-click session extension.
- **Show/hide password toggle:** Accessible button with `aria-label="Show password"` / `aria-pressed` state.
- **Live regions:** `E_RATE` countdown updates politely (`aria-live="off"` for every second tick, `aria-live="polite"` at 30s and 0s to avoid screen-reader spam); auth errors use `role="alert"`.
- **Target sizes (SC 2.5.8):** All portal cards, checkboxes (`44x44px` hit target wrapping visual `20x20px` box), and buttons exceed `24x24px` (Learn uses `44px` comfortable height).
- **Interactive micro-check:** Keyboard-operable radio cards with text labels alongside glyphs (`●`, `○`, `◌`).

---

## 9. Backend API & Learning Service Mapping

| Step / Component | Backend Endpoint | Notes |
| :--- | :--- | :--- |
| Authenticate email/password | `POST /auth/token` | Existing `app/api/routers/auth.py`; constant-time argon2id + `login_throttle` + `auth.login` audit |
| Silent token refresh | `POST /auth/refresh` | Existing atomic refresh token rotation |
| Read caller role & scopes | `GET /me` | Existing `MeResponse`; guards `/learn/*` |
| Read onboarding & gate status | `GET /api/learn/v1/onboarding` | New Learning State Service (#3) |
| Submit Safety Gate acceptance | `POST /api/learn/v1/safety-gate` | Persists `intendedUseVersion`, timestamp, initial reading level & density |
| Complete / skip tour | `POST /api/learn/v1/onboarding/tour` | Persists `tourCompleted` / `epistemicMicroCheckPassed` |
| Server-side logout | `POST /auth/logout` | Revokes refresh token, clears cookies, logs `auth.logout` |

> **Security invariant:** Even if a user bypasses the Safety Gate route via
> devtools URL edit, every `/api/learn/v1/cases/*` and `/runs` endpoint checks
> `safety_gate_version == CURRENT_VERSION` and returns `403 E_GATE_REQUIRED`,
> redirecting cleanly back to `/learn/safety-gate`.

---

## 10. Error Code Matrix & Auth Response Contracts

Every auth failure renders plain human copy mapped deterministically from the
backend `ErrorCode` enum — never leaking stack traces or account existence.

| Backend Code | HTTP | User-Facing Copy | UI Recovery Action |
| :--- | :---: | :--- | :--- |
| `E_AUTH` | 401 | "Email or password didn't match. Double-check and try again." | Gentle shake (`180ms`), focus email field, keep email value |
| `E_RATE` | 429 | "Too many failed attempts. Try again in 0:42." | Live `tabular-nums` timer from `retry_after`; disable submit |
| `E_ROLE_MISMATCH` | 403 | "This account is registered for Care/Research, not Learn." | Show Role-Mismatch card with one-click portal jump |
| `E_GATE_REQUIRED` | 403 | "Please confirm the Synthetic Safety Gate before continuing." | Redirect cleanly to `/learn/safety-gate`, preserve return URL |
| `E_TOKEN_EXPIRED` | 401 | "Your session ended while away — drafts are saved." | Open in-place re-auth modal without losing worksheet state |
| `E_SSO_UNAVAILABLE` | 503 | "University SSO is temporarily unavailable." | Suggest email/password fallback or retry in 1 minute |
| `E_NETWORK` | — | "Cannot reach GenInherit Learn. Check your connection." | Offer Retry + read-only access to cached Concepts |

### 10.1 Sample API Request / Response Payloads

```json
// POST /api/learn/v1/safety-gate
{
  "intendedUseVersion": "learn-v1.2",
  "acceptedEducationalOnly": true,
  "acceptedNoRealPatientData": true,
  "acceptedSyntheticExpectation": true,
  "preferredReadingLevel": "intermediate",
  "preferredDensity": "comfortable"
}

// 200 OK
{
  "safetyGateCompleted": true,
  "safetyGateVersion": "learn-v1.2",
  "nextRoute": "/learn/onboarding/tour",
  "auditEventId": "aud_01JF9X3K2Q",
  "hintBudgetSeeded": 3
}
```

### 10.2 Client-Side Real-Data Warning Pattern Heuristic

To reinforce ground rule #2 across Learn without sending accidental sensitive
input to the server, the Safety Gate explains (and composer/builder inputs
apply) a lightweight **pre-submit regex check**:

```ts
// utils/syntheticSafetyGuard.ts
export interface SafetyWarnMatch {
  kind: 'email' | 'phone' | 'mrn_like' | 'ssn_like';
  label: string;
}

const PATTERNS: Array<{ kind: SafetyWarnMatch['kind']; regex: RegExp; label: string }> = [
  { kind: 'mrn_like', regex: /\b(MRN|UHID|PATIENT\s*ID)\s*[:#-]?\s*\d{4,}/i, label: 'Possible medical record number' },
  { kind: 'ssn_like', regex: /\b\d{3}-\d{2}-\d{4}\b/, label: 'Possible national ID pattern' },
  { kind: 'phone',    regex: /\b(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b/, label: 'Possible phone number' },
  { kind: 'email',    regex: /\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/i, label: 'Possible personal email address' },
];

export function detectPotentialRealData(text: string): SafetyWarnMatch[] {
  return PATTERNS.filter((p) => p.regex.test(text)).map(({ kind, label }) => ({ kind, label }));
}
```

> When matched, show a calm inline amber banner: *"Wait — this looks like a
> possible real identifier. GenInherit Learn is synthetic-only. Edit or remove
> before submitting."*

---

## 11. Responsive Breakpoints & Viewport Rules

| Viewport | Layout Behaviour | Touch Target Min |
| :--- | :--- | :---: |
| `>= 1280px` (Desktop) | 3-column portal chooser; 2-column split login (form + Dojo preview SVG) | `40px` |
| `768–1279px` (Tablet) | 3-column compact chooser (`gap-4`); stacked login with condensed preview strip | `44px` |
| `< 768px` (Mobile) | Single-column portal cards (Learn prioritized if `?portal=learn`); preview SVG collapses below form; sticky footer link | `48px` |

---

## 12. Anti-Patterns (Strictly Forbidden)

1. **No Letting the Portal Card Grant Access:** Never trust `portalHint=learn` on the client; always read `role` from the server JWT.
2. **No Blocking Password Paste:** Disabling paste breaks password managers and violates WCAG 2.2 SC 3.3.8.
3. **No Pre-Checked Safety Gate Boxes:** The three ground-rule pledges MUST start unchecked so acceptance is intentional (only non-risk reading defaults can be pre-selected).
4. **No Care/Research Teasing Buttons:** On role mismatch, never show disabled tabs of other portals; show one clean interstitial with a direct link to the authorized portal.
5. **No Silent Redirection Loops:** Guard `/login` vs `/learn/home` vs `/learn/safety-gate` deterministically with an explicit fallback error view after 1 failed check.
6. **No Long Terms-of-Service Walls:** Keep the Safety Gate concise (~80 words total) with scannable numbered rules and a link to the full policy modal.
7. **No Storing Access Tokens in `localStorage`:** Keep short-lived JWT in memory and rely on rotated refresh token cookie.
8. **No Auto-Playing Audio or Video Tours:** Onboarding tour is self-paced, text + interactive SVG, silent by default.
9. **No Flashing Skeletons on Fast Logins:** Delay loading skeleton by `120ms`.
10. **No Asking Students for Birthdate or Real Clinical Info:** Collect only institutional email and learning preferences.

---

## 13. QA & Verification Checklist

- [ ] Clinician credentials on Learn card show Role-Mismatch card and never flash `/learn/home`.
- [ ] `429 E_RATE` displays live `tabular-nums` retry timer matching backend `Retry-After`.
- [ ] Unchecking any Safety Gate rule disables `[ Enter the Dojo -> ]` and explains which rule remains.
- [ ] Interactive tour micro-check correctly accepts `◌` hatched unknown and gently coaches when `○` absent is picked.
- [ ] Refresh failure opens expiry modal while preserving in-memory/IndexedDB drafts.
- [ ] Real-data warning guard flags `"MRN: 12345"` cleanly without blocking `"II-1 (c.1521_1523delCTT)"`.
- [ ] Full flow completable via keyboard alone with visible `#0EA5E9` focus ring.
