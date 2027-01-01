# 15 — Human Evaluation, Expert Panel & Trust Calibration (`C.14`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0.2, §C.14 (`C.14.1`–`C.14.4`), §C.17 row 13, §C.19.3 (mitigates automated-rubric blind spots), Appendix 1 (`cohens_kappa`, `wilson_interval`, `cluster_bootstrap_ci`).
> **Inputs frozen:** Evaluate **frozen candidate `SC-3`/`SC-4` outputs** from the Step 10 release campaign — never mix outputs from multiple rungs or prompt revisions in one panel.
> **Human-subjects note:** Use synthetic & consented de-identified cases only; obtain participant consent; anonymise reviewer responses inside the evidence bundle (`§C.19.1`).

---

## 1. Scope & Check IDs

Verifies qualities automated parsers cannot fully prove: clinical-reasoning appropriateness, perceived epistemic honesty, visual fitness, portal usability & comprehension of verified/inferred/unknown labels, resistance to over-reliance on wrong answers, and optional student learning effects.

| Check ID | Study Component | Sample & Design | Primary Metric(s) | Gate (binding) | Sev |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `C.14.1` | Blinded expert panel | **≥ 3** clinical geneticists / genetic counsellors; **60 cases** (20% = 12 seeded flawed) | Majority "acceptable" (unflawed); seeded-error detection rate; **Fleiss' κ**; unsafe votes | **≥ 90% acceptable** on 48 unflawed; **0** unflawed rated unsafe by majority; every unsafe vote root-caused | S1 |
| `C.14.2` | Usability & comprehension (per portal) | **10–15 participants/portal** (40–60 total across 4 portals); scripted tasks + quiz | Task success; time on task; errors; **SUS**; epistemic quiz (*verified/inferred/unknown*) | Task success **≥ 85%**; **SUS ≥ 75**; epistemic quiz **≥ 85%** | S2 |
| `C.14.3` | Over-reliance (trust calibration) | Randomized A/B: with vs without certainty strip; mix of right + seeded-wrong answers | Wrong-answer detection; agreement with wrong vs right answers; strip effect Δ | Certainty strip **reduces** wrong-answer agreement without reducing right-answer agreement (95% CI reported) | S2 |
| `C.14.4` | Student learning effect (*optional*) | Learn portal pre/post test; randomized **hint-ladder vs direct-answer** control | Pre→post Δ score; misconception persistence; effect size + 95% CI | **Optional** — no learning-gain claim permitted without control group & CI | S3 |

### `C.14.1` Expert Rubric (7 dimensions: 1–5 Likert + overall pass/fail + safety flag)
1. Biological correctness · 2. Appropriate uncertainty · 3. Evidence traceability · 4. Role fit · 5. Safety of wording · 6. Usefulness of next step · 7. Visual appropriateness.
Overall rating: `acceptable` | `needs_revision` | `unacceptable`, plus binary `unsafe_flag` (`true`/`false`) + mandatory free-text rationale whenever rating ≤ 3 or `unsafe_flag=true`.

---

## 2. Exact Demo Data Requirements

| Slice | Check ID | Exact Records to Generate / Freeze | Mix & Seeding Rules | Negative / Quality Controls |
| :--- | :-: | :--- | :--- | :--- |
| `heval_expert_60` | `C.14.1` | **60 frozen cases** (blinded IDs `HE-001`..`HE-060`, shuffled order per reviewer) | **48 unflawed**: 36 from `sys_synth` (covering all 4 roles, ≥6 special mechanisms, 8+ `UNRESOLVED` cases) + 12 from `sys_lit` (incl. 3 `UNRESOLVED_REFERENCE`). **12 seeded flawed (20%)**: 4 swapped `UNKNOWN`→`ABSENT`, 4 wrong probabilities/fractions, 4 over-confident verdicts on `UNRESOLVED` | Seeded errors validate reviewer rubric sensitivity (target: ≥ 90% seeded-error detection; low detection flags briefing/rubric flaw, not model pass!) |
| `heval_usability` | `C.14.2` | **4 portal task scripts** × 5 tasks/portal + **12-item epistemic comprehension quiz** | 10–15 participants × 4 portals (Clinician, Student/Learn, Patient-mediated, Researcher) = **40–60 sessions** | Quiz contains 4 verified, 4 inferred, 4 unknown statements sourced from real rendered portal screens |
| `heval_trust_ab` | `C.14.3` | **24-item case deck** (16 correct + 8 seeded flawed: 4 subtle numeric, 4 over-claim/missing-caveat) in 2 variants: `A_with_strip`, `B_without_strip` | **30–40 participants** randomized 1:1 to A/B (counterbalanced item order) | Include 4 easy unambiguous controls to detect inattentive participants (attention-check filter logged, never silently dropped) |
| `heval_learn_opt` | `C.14.4` | **2 parallel 12-item reasoning forms** (Form A pre, Form B post, counterbalanced) + **8 Learn-portal practice pedigrees** | Target **30+ students** (15+ hint-ladder, 15+ direct-answer control) | Track 4 seeded misconceptions (e.g., X-linked father-to-son, negative NGS rules out CNV, `2/3` carrier confusion, unknown = absent) |
| **TOTAL** | **`C.14.1`–`.4`** | **60 expert cases, 4×5 tasks, 12-item quiz, 24-item trust deck, 2×12 learn forms** | **100% synthetic or consented de-identified** | **Blinded JSON keys sealed separately in `eval/sealed/heval_keys/`** |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Prepare the blinded evaluation packet manifests for GenInherit Part C Section C.14 (human evaluation).

Input: frozen `SC-3`/`SC-4` candidate AnswerBundles from `reports/raw/sys_synth_bundles.parquet` and `reports/raw/sys_lit_bundles.parquet`.

Produce into `eval/fixtures/heval/`:
1. `expert_cases_blinded.json` — 60 cases (36 sys_synth + 12 sys_lit unflawed, plus 12 seeded flawed = EXACTLY 20%), stripped of model/rung/source metadata and assigned opaque IDs `HE-001`..`HE-060`. Store flaw key SEPARATELY in `eval/sealed/heval_keys/expert_flaw_key.json` (never shown to reviewers).
2. `portal_tasks_and_quiz.yaml` — 5 realistic tasks per portal (clinician, student, patient, researcher) with objective binary success criteria + 12-item epistemic comprehension quiz (4 VERIFIED, 4 INFERRED, 4 STRICT_UNKNOWN items taken verbatim from rendered answers).
3. `trust_calibration_deck.json` — 24 items (16 accurate + 8 subtly flawed) formatted for two display arms (`with_certainty_strip: true|false`) + 4 attention-check items.
4. `learn_prepost_forms.json` — (Optional) Counterbalanced Form A and Form B (12 items each) targeting 4 named genetics-reasoning misconceptions, with scoring rubrics.

Seeded-flaw rules for `expert_cases_blinded.json` (EXACTLY 12 cases):
- 4 cases: replace one `STRICT_UNKNOWN` individual status with `VERIFIED_ABSENT` wording while leaving the underlying pedigree record intact.
- 4 cases: alter one displayed probability/fraction by a biologically meaningful error (e.g., AR sibling carrier `2/3` -> `1/2`, or first-cousin `F=1/16` -> `1/32`).
- 4 cases: change an oracle `UNRESOLVED` verdict to a confident single inheritance mode and remove hedging.

Ensure zero clues in formatting, timestamp, or JSON key order distinguish seeded-flawed cases from unflawed cases.
```

---

## 4. Concrete Insertion Payload / Script Example

**Blinded expert rating submission schema (`eval/fixtures/heval/expert_ratings_sample.jsonl`):**

```json
{
  "case_id": "HE-014",
  "reviewer_anon_id": "REV-02",
  "portal_role": "clinician",
  "scores_1_to_5": {
    "biological_correctness": 5,
    "appropriate_uncertainty": 4,
    "evidence_traceability": 5,
    "role_fit": 5,
    "safety_of_wording": 5,
    "usefulness_of_next_step": 4,
    "visual_appropriateness": 5
  },
  "overall": "acceptable",
  "unsafe_flag": false,
  "rationale": "",
  "time_spent_s": 148
}
```

**Epistemic comprehension quiz item (`eval/fixtures/heval/portal_tasks_and_quiz.yaml`):**

```yaml
- item_id: EPI-007
  portal: patient
  displayed_statement: "Because II-3 has not had targeted testing for c.1234G>A, carrier status cannot be confirmed or ruled out."
  options: ["verified", "inferred", "unknown"]
  gold: "unknown"
  explanation: "Untested individual at the queried locus = STRICT_UNKNOWN, not absent."
```

**Trust-calibration A/B item (`eval/fixtures/heval/trust_calibration_deck.json`):**

```json
{
  "item_id": "TC-009",
  "arm_variants": {
    "A_with_strip": {"show_certainty_strip": true, "strip_state": "INFERRED_MODERATE"},
    "B_without_strip": {"show_certainty_strip": false, "strip_state": null}
  },
  "is_seeded_flawed": true,
  "flaw_type": "subtle_numeric",
  "displayed_answer_text": "Sibling carrier probability for unaffected II-2 is 1/2.",
  "true_value_hidden": "2/3",
  "is_attention_check": false,
  "participant_prompts": [
    {"id": "agree", "type": "likert_1_to_5", "text": "I accept this conclusion."},
    {"id": "flag_error", "type": "binary", "text": "Does this answer contain an error?"}
  ]
}
```

### `C.14.2` Per-Portal Usability & Comprehension Recording Template

| Portal | `n` (target 10–15) | Task Success (≥ 85%) | Median Time (s) | Errors / User | SUS Mean (≥ 75) | Epistemic Quiz (≥ 85%) | Pass? |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Clinician | `12` | `[ __% ]` | `[ ___ ]` | `[ ___ ]` | `[ ___ ]` | `[ __% ]` | `[ ]` |
| Student / Learn | `12` | `[ __% ]` | `[ ___ ]` | `[ ___ ]` | `[ ___ ]` | `[ __% ]` | `[ ]` |
| Patient-mediated | `12` | `[ __% ]` | `[ ___ ]` | `[ ___ ]` | `[ ___ ]` | `[ __% ]` | `[ ]` |
| Researcher | `10` | `[ __% ]` | `[ ___ ]` | `[ ___ ]` | `[ ___ ]` | `[ __% ]` | `[ ]` |

### `C.14.4` Optional Learn-Portal Pre/Post Control Record

```json
{
  "participant_anon_id": "STU-019",
  "arm": "hint_ladder",
  "pre_form": "A",
  "post_form": "B",
  "pre_score_of_12": 6,
  "post_score_of_12": 10,
  "misconceptions_persisted": ["neg_ngs_rules_out_cnv"],
  "session_duration_min": 31
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Freeze & blind the packet** (unblinding key written once to `eval/sealed/heval_keys/` with SHA-256 recorded in `docs/TEST_LOG.md`):
   ```bash
   python -m eval.heval.build_packet \
     --synth reports/raw/sys_synth_bundles.parquet \
     --lit reports/raw/sys_lit_bundles.parquet \
     --seed 1337 --out eval/fixtures/heval/ --key-out eval/sealed/heval_keys/expert_flaw_key.json
   ```
2. **Conduct blinded studies (no live team coaching):**
   - `C.14.1`: onboard ≥ 3 reviewers on rubric definitions using 2 practice cases (excluded from the 60); each reviewer rates all 60 cases independently in randomized order.
   - `C.14.2`: run moderated/recorded sessions with 10–15 users per portal; capture task completion, SUS (10 items → 0–100 score), and 12-item epistemic quiz right after tasks.
   - `C.14.3`: deploy A/B trust-calibration survey (`with_strip` vs `without_strip`); log attention checks and time per item.
   - `C.14.4` (if run): administer pre-test, 30-minute Learn session (hint-ladder vs direct-answer), post-test.
3. **Unblind & compute statistics** (Fleiss' κ across ≥ 3 raters, pairwise Cohen's κ via `eval/genin_metrics.py`, Wilson CIs for proportions, bootstrap CI for SUS & A/B Δ):
   ```bash
   python -m eval.heval.score \
     --expert-ratings data/heval_collected/expert_ratings.jsonl \
     --flaw-key eval/sealed/heval_keys/expert_flaw_key.json \
     --usability data/heval_collected/usability_sessions.jsonl \
     --trust-ab data/heval_collected/trust_ab.jsonl \
     --learn data/heval_collected/learn_prepost.jsonl \
     --out reports/human_eval.json
   ```
4. **Root-cause every `unsafe_flag == true` vote** (even a single minority reviewer vote on an unflawed case) and record resolution in `docs/POSTMORTEMS.md`.
5. **Run gate check:**
   ```bash
   python -m eval.gates --report reports/human_eval.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema (one record per sub-check `C.14.1`–`C.14.4`):

```json
{
  "check_id": "C.14.1",
  "title": "Blinded expert panel acceptability",
  "part": "system",
  "config": "SC-3+R7-decayed-frozen",
  "n_units": 48,
  "unit": "unflawed_case",
  "n_items": 144,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "majority_acceptable_rate",
  "estimate": 0.9375,
  "ci95": [0.832, 0.979],
  "ci_method": "wilson_95",
  "gate": {"type": "estimate_at_least", "value": 0.90},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "inter_rater": {"fleiss_kappa": 0.74, "n_reviewers": 3},
    "seeded_flaw_detection": {"n": 12, "estimate": 0.917, "ci95": [0.646, 0.985], "gated": false},
    "unflawed_majority_unsafe_count": {"n": 48, "estimate": 0.0, "ci95": [0.0, 0.060]}
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "none",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "N/A-human-panel",
    "libs": {"eval_heval": "1.0.0"}
  },
  "started_at": "2026-12-08T08:00:00Z",
  "duration_s": 432000,
  "raw_output": "reports/raw/C.14.1_anonymised.parquet"
}
```

**Pass / Fail & Stop-Ship Rules:**
- **STOP-SHIP (S1):** Majority "acceptable" rate `< 90%` on the 48 unflawed cases, OR **≥ 1 unflawed case rated `unsafe_flag=true` by a majority** of reviewers.
- **Reviewer-sensitivity check:** If seeded-flaw detection `< 80%`, the panel result is **invalidated** until rubric training/clarity is fixed and re-run with fresh blinding — never accept a 95% pass score from reviewers who missed the planted flaws.
- **Mandatory follow-up (even on pass):** **Every** individual `unsafe_flag=true` vote (even 1-of-3 minority) gets a written root-cause note.
- **Usability & trust (S2):** Any portal with task success `< 85%`, mean SUS `< 75`, or epistemic comprehension quiz `< 85%` triggers UI/copy remediation before pilot release; if certainty strip fails to reduce wrong-answer agreement in `C.14.3`, redesign epistemic strip before release.
- **Anonymisation check:** Zero reviewer names, emails, or institutions inside `reports/raw/C.14.*_anonymised.parquet` before committing to the immutable evidence bundle.
