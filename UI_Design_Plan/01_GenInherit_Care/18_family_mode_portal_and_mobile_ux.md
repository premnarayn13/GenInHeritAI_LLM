# 18 — Family Mode Portal & Mobile-First UX

```text
==============================================================================================================
 DOCUMENT : 18_family_mode_portal_and_mobile_ux.md
 PORTAL   : GenInherit Care — Family Mode (/care/family/* | Role: PATIENT_MEDIATED)
 IDEOLOGY : "Clear, calm, honest." — plain language, large type, mobile-first, zero alarming surprises.
 THEME    : Warm-calm clinical blue & white | 16–18px base type | --portal-accent: #1252B8 | --portal-soft: #EBF3FF
 BACKEND  : F099 role_policy_filter + released_view gating | F014, F016, F020, F025, F029, F030, F069, F088, F091
            Invitation + code auth | Escalation queue -> Clinician Review Queue (Doc 15)
 STATUS   : Production-Grade UI/UX Specification | v1.0 | SYNTHETIC DATA pill active
==============================================================================================================
```

---

## 1. Purpose, Emotional Stance & Design Philosophy

**Family Mode** lives inside **GenInherit Care** as the restricted, clinician-released space for invited family members (`PATIENT_MEDIATED` role, per UX Plan Assumption A1). When a parent, sibling, or patient opens this portal on their phone — often late at night, worried and tired — the interface must feel like **a calm, trustworthy letter from a caring doctor**, never a hospital dashboard or intimidating database.

### 1.1 Five Golden Rules of Family Mode
1. **Only Released Truth Appears.** If a clinician has not explicitly released a block in the **Release Centre** (Doc 16), it does not exist here — no partial placeholders, no locked teaser icons, no `"3 hidden items"` leaks.
2. **Large, Comfortable, Uncluttered Typography.** Base body **`16px–18px`** (`line-height: 1.6`), generous `48×48px+` touch targets, ample white space, zero compact tables or monospace jargon.
3. **"Not Tested Yet" Instead of "Unknown".** Translates the epistemic vocabulary warmly while preserving clinical honesty:
   - `●` **Found** (solid blue circle) — *"A genetic change was found"*
   - `○` **Not found on test** (hollow blue ring) — *"Tested — this change was not found"*
   - `◌` **Not tested yet** (dotted hatched circle) — **never** drawn like "not found"! Clear caption: *"This does not mean negative — it simply has not been tested yet."*
   - `⬚` **Ghost** — hidden by default unless explicitly released.
4. **No Percentages or Alarming Words Without Clinician Opt-In.** Probabilities, confidence intervals, and hypothesis jargon (`AD`, `penetrance`, `falsifier`) stay hidden unless the clinician enables them. Reading level targets **Flesch-Kincaid Grade ≤ 7.0**.
5. **Warm, Honest Escalation ("Family Guide").** The assistant answers *strictly* from released content and glossary explainers. Anything beyond it never guesses — it creates a calm, visible care-team question card: **`"I have asked your care team. They will reply here."`**

---

## 2. Navigation Map & Mobile-First Entry Flow

### 2.1 Simplified Invitation + Code Sign-In
- Invited family member taps emailed/SMS magic link → enters **6-digit access code** (large `24px` tabular-nums keypad, generous spacing, zero corporate MFA authenticator jargon) → sees brief one-time calm greeting explaining what this space is (*"Your care team shares updates here; this is not an emergency service."*) → lands directly on **Home**.

### 2.2 Six Clear Destinations (Bottom Tab Bar on Mobile, Clean Rail on Desktop)

| Tab / Route | Icon | Plain Label | What Lives Here |
| :--- | :-: | :--- | :--- |
| `/care/family/home` | `Home` | **Home** | Care team note, what's shared, what's waiting, **one clear next step** |
| `/care/family/tree` | `GitBranch` | **Our tree** | Simplified pedigree (relationship labels default), tap for plain card |
| `/care/family/findings` | `FileHeart` | **What we know** | Released cards: *What was found*, *What it means*, *Not known yet* |
| `/care/family/questions` | `MessageCircle` | **Questions** | **Family Guide** assistant + live `"Waiting for care team"` status |
| `/care/family/learn` | `BookOpen` | **Learn** | Plain glossary & short explainers with **`Read Aloud`** audio button |
| `/care/family/next-steps` | `CalendarCheck` | **Next steps** | Released clinic visits & tests + **`Add to Calendar (.ics)`** |

---

## 3. High-Fidelity ASCII Wireframes — Mobile-First (390px)

### 3.1 Home & Our Family Tree

```text
+-----------------------------------+      +-----------------------------------+
| GenInherit · Family    [SYNTHETIC]|      | ←  Our family tree          [ ? ] |
+-----------------------------------+      +-----------------------------------+
|                                   |      | Tap anyone to learn what we know. |
| Hi Sarah,                         |      |                                   |
|                                   |      |      (Your grandpa)   [Partner]   |
| ┌───────────────────────────────┐ |      |        ● Found                    |
| │ Message from Dr. A. Nair      │ |      |            │                      |
| │ Updated April 12, 2026        │ |      |      ┌─────┴──────┐               |
| │                               │ |      |   [Your mom]   (Your aunt)        |
| │ "We have shared the main test │ |      |    ◌/// Not     ○ Not found       |
| │ result for your family. You   │ |      |    tested yet                     |
| │ do not need to rush — bring   │ |      |      │                            |
| │ any questions to our call."   │ |      |    [★ You]                        |
| └───────────────────────────────┘ |      |     ● Found                       |
|                                   |      |                                   |
| ONE CLEAR NEXT STEP               |      | ┌───────────────────────────────┐ |
| ┌───────────────────────────────┐ |      | │ ● Found      ○ Not found      │ |
| │ 📅 Genetic counselling call   │ |      | │ ◌/// Not tested yet           │ |
| │ Thu, May 14 · 10:30 AM        │ |      | └───────────────────────────────┘ |
| │ [ Add to calendar ]           │ |      |                                   |
| └───────────────────────────────┘ |      | ┌── SHEET: Your mom ────────────┐ |
|                                   |      | │ Not tested yet                │ |
| WHAT HAS BEEN SHARED (3)          |      | │ Your mom has not had this     │ |
| • What we know              [ → ] |      | │ specific test yet. That does  │ |
| • Our family tree           [ → ] |      | │ not mean the result is clear. │ |
| • 1 question answered       [ → ] |      | │ [ Ask about this ]            │ |
|                                   |      | └───────────────────────────────┘ |
+-----------------------------------+      +-----------------------------------+
| [Home][Tree][Found][Ask][Learn][+] |      | [Home][Tree][Found][Ask][Learn][+] |
+-----------------------------------+      +-----------------------------------+
```

### 3.2 What We Know, Questions (Family Guide), Learn (Read-Aloud) & Next Steps

```text
+-----------------------------------+      +-----------------------------------+
| ←  What we know      [🔊 Listen] |      | ←  Questions · Family Guide       |
+-----------------------------------+      +-----------------------------------+
| ┌───────────────────────────────┐ |      | Answers come only from what your  |
| │ ● What was found              │ |      | care team has shared with you.    |
| │                               │ |      |                                   |
| │ A small change was found in a │ |      | ┌───────────────────────────────┐ |
| │ gene called LMNA. Genes are   │ |      | │ You: Should my brother get    │ |
| │ like instruction books for    │ |      | │ tested next month?            │ |
| │ the body.                     │ |      | └───────────────────────────────┘ |
| └───────────────────────────────┘ |      | ┌───────────────────────────────┐ |
|                                   |      | │ Family Guide                  │ |
| ┌───────────────────────────────┐ |      | │ I cannot give testing advice  │ |
| │ ◌/// What is not known yet    │ |      | │ that your care team has not   │ |
| │                               │ |      | │ written here yet.             │ |
| │ Some relatives have not been  │ |      | │                               │ |
| │ tested yet. Until more tests  │ |      | │ ✓ I have asked your care team │ |
| │ happen, the full picture is   │ |      | │   Status: Waiting for reply   │ |
| │ still coming together.        │ |      | │   Sent Apr 12 · Ref #Q-104    │ |
| └───────────────────────────────┘ |      | └───────────────────────────────┘ |
|                                   |      |                                   |
| Reading level: Plain (Grade 6.2)  |      | Quick taps:                       |
|                                   |      | [What does "carrier" mean?]       |
|                                   |      | [When is my next appointment?]    |
|                                   |      | ┌───────────────────────────────┐ |
|                                   |      | │ Type a question...       [ ↑ ]│ |
|                                   |      | └───────────────────────────────┘ |
+-----------------------------------+      +-----------------------------------+

+-----------------------------------+      +-----------------------------------+
| ←  Learn · Plain glossary         |      | ←  Next steps                     |
+-----------------------------------+      +-----------------------------------+
| [ Search words like "gene"... ]   |      | Only visits and steps shared by   |
|                                   |      | your care team appear here.       |
| ┌───────────────────────────────┐ |      |                                   |
| │ Carrier          [🔊 Read]    │ |      | ┌───────────────────────────────┐ |
| │ A person who has one copy of  │ |      | │ 1. Video call with Dr. Nair   │ |
| │ a gene change. Many carriers  │ |      | │    Thu, May 14 · 10:30 AM     │ |
| │ feel completely healthy.      │ |      | │    Bring: any family notes    │ |
| │ [ See simple picture ]        │ |      | │    [ + Add to calendar ]      │ |
| └───────────────────────────────┘ |      | └───────────────────────────────┘ |
| ┌───────────────────────────────┐ |      | ┌───────────────────────────────┐ |
| │ Not tested yet   [🔊 Read]    │ |      | │ 2. Write down your questions  │ |
| │ No test has been done yet.    │ |      | │    You can send them in the   │ |
| │ This is different from a      │ |      | │    Questions tab anytime.     │ |
| │ negative test result.         │ |      | │    [ Open Questions ]         │ |
| └───────────────────────────────┘ |      | └───────────────────────────────┘ |
|                                   |      | Need urgent medical help? Contact |
| Topics: [Genes] [Testing] [Family]|      | your doctor or local emergency #. |
+-----------------------------------+      +-----------------------------------+
```

### 3.3 Desktop Adaptation (`≥1024px`)
On tablet/desktop, the bottom tab bar upgrades smoothly to a calm `240px` left navigation rail, keeping the reading column capped cleanly at **`max-w-[680px]`** (comfortable 55–70 characters per line) with generous `#F7FAFF` breathing room around white cards.

---

## 4. Exact CSS Tokens & Tailwind Specs

```css
/* GenInherit Care — Family Mode Warm Calm Overrides (Shared Design System Core) */
:root {
  --family-bg:         #F7FAFF;
  --family-surface:    #FFFFFF;
  --family-brand:      #1252B8;
  --family-brand-soft: #EBF3FF;
  --family-ink:        #0F1B2D;
  --family-ink-muted:  #4A5A70;
  --family-line:       #DCE5F1;
  --family-ok:         #0D9488;
  --family-ok-soft:    #F0FDFA;
  --family-radius:     14px;
  --family-hatch: repeating-linear-gradient(
    -45deg,
    #EEF3F9,
    #EEF3F9 4px,
    #DCE5F1 4px,
    #DCE5F1 8px
  );
}

.family-shell {
  background: var(--family-bg);
  color: var(--family-ink);
  font-family: "Inter", "IBM Plex Sans", system-ui, sans-serif;
  font-size: 17px;          /* Comfortable 16–18px large text scale */
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}

.family-card {
  background: var(--family-surface);
  border: 1px solid var(--family-line);
  border-radius: var(--family-radius);
  padding: 18px 20px;
}

.family-next-step-card {
  background: linear-gradient(180deg, #EBF3FF 0%, #FFFFFF 100%);
  border: 1.5px solid #2F7BEA;
  border-radius: var(--family-radius);
  padding: 18px 20px;
}

.family-unknown-pill {
  background-image: var(--family-hatch);
  border: 1px dotted #7A8798;
  color: #0F1B2D;
  border-radius: 999px;
  padding: 4px 12px;
  font-size: 14px;
  font-weight: 500;
}

.family-escalated-card {
  background: var(--family-ok-soft);
  border: 1px solid rgba(13, 148, 136, 0.35);
  border-radius: var(--family-radius);
  padding: 14px 16px;
}

.family-bottom-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  height: calc(68px + env(safe-area-inset-bottom));
  padding-bottom: env(safe-area-inset-bottom);
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(12px);
  border-top: 1px solid var(--family-line);
  z-index: 40;
}

.family-touch-target {
  min-width: 48px;
  min-height: 48px;
}
```

### 4.1 Tailwind Utility Recipes

| Component | Classes |
| :--- | :--- |
| Page Title | `text-[24px] font-semibold text-[#0A2A5E] tracking-[-0.02em] leading-[1.25]` |
| Card Heading | `text-[18px] font-semibold text-[#0F1B2D] leading-[1.35]` |
| Body Copy | `text-[16px] sm:text-[17px] text-[#0F1B2D] leading-[1.6] max-w-[65ch]` |
| Read-Aloud Button | `inline-flex items-center gap-2 min-h-[44px] px-3.5 rounded-full bg-[#EBF3FF] border border-[#C9DEFB] text-[#0A2A5E] text-[15px] font-medium active:bg-[#C9DEFB]` |
| Primary Warm Action | `w-full min-h-[48px] rounded-[12px] bg-[#1252B8] hover:bg-[#0A2A5E] text-white text-[16px] font-semibold` |
| Calm Status Pill | `inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-[#CCFBF1] text-[#0F766E] text-[14px] font-medium` |

---

## 5. TypeScript Prop & Data Contracts

```ts
export type FamilyEpistemicLabel =
  | 'FOUND'            // mapped from VERIFIED_PRESENT
  | 'NOT_FOUND_TESTED' // mapped from VERIFIED_ABSENT
  | 'NOT_TESTED_YET';  // mapped from STRICT_UNKNOWN (never blank!)

export interface FamilyReleasedBlockDTO {
  block_id: string;
  section: 'CARE_TEAM_NOTE' | 'WHAT_WAS_FOUND' | 'WHAT_IT_MEANS' | 'NOT_KNOWN_YET';
  title: string;
  plain_text: string;
  released_at: string;
  clinician_display_name: string;
  optional_probability_note?: string; // Present ONLY if clinician opted in
}

export interface FamilyTreeNodeDTO {
  id: string;
  display_label: string;        // "Your mom" (default) or released first name
  relation_phrase: string;      // "Mother"
  epistemic_label: FamilyEpistemicLabel;
  plain_explanation: string;
  generation: number;
  parent_ids: string[];
  partner_ids: string[];
}

export interface FamilyQuestionThreadItem {
  question_id: string;
  asked_text: string;
  asked_at: string;
  status: 'ANSWERED_BY_GUIDE' | 'WAITING_FOR_CARE_TEAM' | 'ANSWERED_BY_CARE_TEAM';
  reply_text: string | null;
  replied_by?: string;
  ref_code: string;             // e.g., "#Q-104"
  escalated_to_clinician: boolean;
}

export interface GlossaryEntryDTO {
  term_id: string;
  term: string;
  topic: 'Genes' | 'Testing' | 'Family';
  plain_definition: string;     // FK Grade <= 6.5
  example_sentence: string;
  mini_diagram_key?: string;
  audio_fallback_lang: 'en-US' | 'ta-IN' | 'hi-IN'; // i18n-ready
}

export interface FamilyNextStepDTO {
  step_id: string;
  order: number;
  title: string;
  description: string;
  scheduled_iso?: string;
  location_or_mode?: string;    // "Video call" / "Clinic Room 4"
  prep_notes?: string;
  ics_available: boolean;
}

export interface FamilyPortalProps {
  familyDisplayName: string;
  recipientFirstName: string;
  releasedBlocks: FamilyReleasedBlockDTO[];
  treeNodes: FamilyTreeNodeDTO[];
  questions: FamilyQuestionThreadItem[];
  nextSteps: FamilyNextStepDTO[];
  glossary: GlossaryEntryDTO[];
  onAskFamilyGuide: (text: string) => Promise<FamilyQuestionThreadItem>;
  onDownloadCalendarIcs: (stepId: string) => void;
}
```

---

## 6. Interaction Flows & "Read-Aloud" Glossary

### 6.1 Family Guide Question & Escalation Flow
1. User taps a suggested plain chip (e.g., *"What does carrier mean?"*) or types a question.
2. Backend executes role-restricted `F099` (`PATIENT_MEDIATED`) strictly against released blocks and glossary.
3. **In-scope question** → Replies in 2–4 short warm sentences citing `"From your care team's note shared April 12"` (with optional **Read Aloud** button).
4. **Out-of-scope question** (medical advice, untested relative prediction, unreleased clinical detail) → **Never guesses, never says "Access denied."** Shows calm teal escalation card:
   `"I cannot answer that from what your care team has shared yet, so I have asked your care team for you. Status: Waiting for reply · Ref #Q-104"`
   and places the item directly inside the clinician's **Review Queue** (Doc 15).

### 6.2 "Read Aloud" Accessibility Feature (`Learn` & `What we know`)
- Uses native browser **Web Speech API (`window.speechSynthesis`)** locally with zero audio data leaving the device.
- Tapping **`🔊 Read`** starts calm `0.92×` rate speech, switches button label to **`⏸ Stop reading`** with subtle active highlight on the paragraph being read.
- If the browser lacks Speech Synthesis support, gracefully hides the button without broken icons.

### 6.3 Add to Calendar (`.ics`)
- Generates a client-side privacy-clean `.ics` file (`SUMMARY: Care team appointment`, never embedding genetic diagnoses, gene symbols, or variant strings inside shared device calendars!).

---

## 7. States: Empty, Loading, Error, Offline & Reduced Motion

| State | Visual & Copy Specification | Recovery Action |
| :--- | :--- | :--- |
| **Empty (Nothing Released Yet)** | Warm blue card on Home: *"Your care team is still reviewing your family's information. Nothing is missing on your side — we will let you know when an update is ready."* | Links calmly to **Learn** glossary + **Questions**. |
| **Loading** | Large soft rounded skeleton cards matching `18px` line spacing — zero jarring spinners. | Fast settle (`<300ms`). |
| **Updated Since Last Visit** | Gentle banner: *"Your care team shared a new note on April 12."* | **`Read update`** |
| **Error (Temporary)** | Warm plain message (no HTTP stack codes!): *"We could not load this page right now. Please try again in a moment. (Ref: X-Request-ID)"* | Large **`Try again`** button (`48px` tall). |
| **Offline** | *"You appear to be offline. You can still read updates already loaded on this phone."* Asking new questions disabled cleanly until online. | Auto-recovers on reconnect. |
| **Reduced Motion** | Instant bottom-sheet and tab transitions; zero bounce/pulse animations. | Respects OS `prefers-reduced-motion`. |

---

## 8. Keyboard Shortcuts & Touch Ergonomics

- **Touch Targets:** Every interactive element ≥ `48×48px` (`family-touch-target`), minimum `8px` spacing between adjacent targets (thumb-friendly single-hand reach in bottom tab bar).
- **Desktop Shortcuts:** `1`–`6` switch sections; `R` toggles **Read Aloud** on focused card; `Escape` closes relative bottom sheet; `Enter` submits question.
- **Zero Hover-Only Content:** All pedigree explanations open on **tap / click**, never hover tooltip traps.

---

## 9. WCAG 2.2 AA Accessibility Rules

1. **Large-Type Readability:** Base font `16–18px` (`1.0625rem–1.125rem`), line-height `1.6`, paragraph width capped at `65ch`, zero light-grey low-contrast captions (`#4A5A70` minimum on `#FFFFFF` = `6.8:1`).
2. **Dynamic Text Resize:** Layouts reflow smoothly at `200%` browser zoom and OS Dynamic Type without clipping or horizontal scrolling (`320px` minimum viewport supported!).
3. **Non-Color Tree Legend:** Found (`●` solid), Not found (`○` hollow), Not tested yet (`◌///` dotted + diagonal hatch) ALWAYS carry text words directly beneath every family-tree circle.
4. **Screen-Reader Friendly Escalation:** Escalation card announces politely via `aria-live="polite"`: *"Your question has been sent to your care team. Reference Q-104."*
5. **Internationalization Readiness:** All copy routed through translation keys (English first; Tamil & Hindi planned — RTL-safe Flexbox/logical properties `margin-inline` / `padding-inline`).

---

## 10. Backend API & Function Registry Mapping

| Feature | Endpoint / Function | Security & Filtering |
| :--- | :--- | :--- |
| Fetch Family Profile & Scope | `GET /v1/me`, `GET /v1/families/{id}` | Scoped strictly to invited family |
| Released Findings & Notes | `GET /v1/families/{id}/ledger` + `released_view` | `PATIENT_MEDIATED` redacted view only |
| Simplified Family Tree | `GET /v1/families/{id}/pedigree` (`F025`, `F030`, `F091`) | Ghosts & clinical jargon stripped per release flags |
| Relationship Explanation | `F029` `relationship_path_finder` | Plain phrasing only |
| Family Guide Q&A | `POST /v1/conversations/{id}/runs` | `F099` `role_policy_filter` (`PATIENT_MEDIATED`), `F103` uncertainty guard |
| Escalation to Clinician | **Review Queue Integration** (Doc 15, UX Plan §12 #7) | Surfaces in clinician `/care/review` |
| Glossary & Explainers | **Glossary Content API** (UX Plan §12 #11) | Static versioned plain-language entries + i18n keys |
| Counselling Points Source | `F088` `counselling_points_generator` | Clinician-reviewed before release |
| Audit Trail | `F105` `audit_logger` | Logs family logins, views, escalations |

---

## 11. Anti-Patterns (Strictly Forbidden)

1. **NEVER show `"Access denied"`, `403`, or `"3 hidden items"` to family members.** Simply show only what is released.
2. **NEVER display `"unknown"` without plain wording (`"not tested yet"`)**, and never draw it like `"not found"`.
3. **NEVER show probabilities, percentages, CI bounds, or gene jargon (`AD`, `de novo`, `penetrance`, `falsifier`, `HGVS`)** unless explicitly approved by the clinician.
4. **NEVER embed gene symbols or variant results inside downloadable `.ics` calendar titles** (protects privacy on shared phone/family calendars).
5. **NEVER let **Family Guide** speculate, predict recurrence, or offer medical advice.** Always escalate visibly to the care team.
6. **NEVER use alarming red banners or skull/warning icons** for genetic findings — keep language warm, steady, and supportive.
7. **NEVER use font sizes smaller than `14px` anywhere inside Family mode** (body strictly `16–18px`).
8. **NEVER trap explanations inside mouse-hover tooltips** — mobile taps and keyboard focus must reveal everything.
9. **NEVER show raw internal database IDs** (e.g., `ind_01j8x…`, `ev_99a…`) inside patient-facing cards.
10. **NEVER omit the calm `"not an emergency service"` note** near escalation/next-steps guidance.

---

## 12. Family Invitation Sign-In Wireframe, Plain Glossary & `.ics` Privacy Spec

### 12.1 Magic-Link + 6-Digit Access Code Sign-In (Mobile 390px)

```text
+-----------------------------------+
| GenInherit · Family    [SYNTHETIC]|
+-----------------------------------+
|                                   |
|  Welcome, Sarah                   |
|                                   |
|  Dr. A. Nair shared a calm,       |
|  private update for your family.  |
|                                   |
|  Enter the 6-digit code sent to   |
|  your phone or email:             |
|                                   |
|  [ 4 ] [ 8 ] [ 2 ] [ 1 ] [ 9 ] [ ]|
|                                   |
|  [   Open My Family Space   ]     |
|                                   |
|  Need a new code? [Send again]    |
|                                   |
|  Note: This space is for updates  |
|  only — not for emergencies.      |
+-----------------------------------+
```

### 12.2 Epistemic Translation Dictionary (Clinical → Family Mode)

| Internal Backend Token | Clinician Mode Label | Family Mode Plain Wording | Visual Symbol |
| :--- | :--- | :--- | :-: |
| `VERIFIED_PRESENT` | Verified present | **Found** (*"A gene change was found"*) | `●` Solid blue |
| `VERIFIED_ABSENT` | Verified absent | **Not found on test** (*"Tested — change not found"*) | `○` Hollow ring |
| `STRICT_UNKNOWN` | Strict unknown | **Not tested yet** (*"Does not mean negative"*) | `◌///` Dotted hatch |
| `CONFLICTING` | Conflicting | *Held back until care team reviews* (optional note) | Hidden or calm note |
| `INFERRED` | Inferred posterior | *Hidden unless clinician opts in* | Never shown raw |
| `is_ghost: true` | Ghost node | *Hidden by default* | Excluded |

### 12.3 Seed Plain-Language Glossary (`Learn` Tab — Target FK Grade ≤ 6.5)

| Term | Topic | Plain Definition (≤ 25 words) | Read-Aloud Friendly? |
| :--- | :--- | :--- | :-: |
| **Gene** | Genes | An instruction book inside your body that tells cells how to grow and work. | ✓ |
| **Gene change (variant)** | Genes | A small spelling difference in a gene. Some matter for health; many do not. | ✓ |
| **Carrier** | Genes | A person with one copy of a gene change. Many carriers feel completely healthy. | ✓ |
| **Not tested yet** | Testing | No test has been done for this change yet. It is not the same as a negative test. | ✓ |
| **Genetic counsellor** | Family | A trained health specialist who explains tests clearly and helps you plan next steps. | ✓ |
| **Family tree** | Family | A simple picture showing how people in a family are connected across generations. | ✓ |
| **Follow-up test** | Testing | Another test your doctor may suggest to make an unclear picture easier to understand. | ✓ |
| **Shared copy** | Genes | You get one copy of most genes from your mother and one copy from your father. | ✓ |

### 12.4 Privacy-Safe Calendar File Template (`appointment.ics`)
```ics
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//GenInherit Care//Family Next Steps//EN
BEGIN:VEVENT
UID:step-104@geninherit.local
DTSTART:20260514T103000Z
DTEND:20260514T110000Z
SUMMARY:Care team video appointment
DESCRIPTION:Scheduled call with your care team. Check your private GenInherit Family portal for notes.
END:VEVENT
END:VCALENDAR
```
*(Zero gene symbols, variant HGVS strings, or clinical labels embedded inside shared calendars!)*

### 12.5 Localization & RTL Safety Notes (English Live · Tamil & Hindi Planned)
- Every string uses stable i18n keys (`family.home.greeting`, `family.tree.not_tested_yet`, `family.guide.escalated`).
- Layout strictly uses CSS logical properties (`margin-inline`, `padding-inline`, `border-inline-start`, `text-align: start`) so future RTL languages reflow effortlessly.
- Text containers expand vertically with zero fixed pixel heights (`min-height` only) because Tamil/Hindi translations can be `25–35%` longer than English.

### 12.6 QA & Empathy Acceptance Checklist
- [ ] Base font strictly `16–18px` with zero text `<14px` anywhere in `/care/family/*`.
- [ ] All touch targets ≥ `48×48px` with `safe-area-inset-bottom` padding on notched phones.
- [ ] Unreleased clinician blocks leave **zero** placeholders, teasers, or count hints.
- [ ] Out-of-scope **Family Guide** questions create a visible `"Waiting for your care team"` card with `#Q-` reference.
- [ ] **Read Aloud** button uses local Web Speech API and hides cleanly when unsupported.
- [ ] `.ics` download omits all genetic details and medical jargon.

---

*Next specification: [19_audit_compliance_and_settings.md](./19_audit_compliance_and_settings.md)*
