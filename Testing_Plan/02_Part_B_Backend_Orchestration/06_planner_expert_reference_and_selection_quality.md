# 06 — Planner Expert Reference and Selection Quality (B.5.1)

## 1. Scope & Check IDs

Covers **Part B, Section B.5.1** (selection quality against an expert reference plan — verifying the planner chooses *good* plans, not merely schema-valid ones). Uses 150 stratified canonical questions independently annotated by 2 domain experts, adjudicated into a gold reference set, and scored with `cohens_kappa` (`eval/genin_metrics.py`). Cross-links to outcome-level ablation in Part C (`SY-401`–`SY-409`).

*ID/Severity note*: Protocol Section B.5.1 defines numeric gates without assigning a standalone `BE-2xx` ID; this harness assigns sub-IDs `BE-251`–`BE-255` under suite `b5_1_expert_ref` (documented in `docs/PREREGISTRATION.md`). Severities follow Section 0.1 and Section B.18.

| Suite ID | Check | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-251` | Required-function recall | `|required_ref ∩ selected| / |required_ref|` (macro + min) | **`100%`** (`1.00`, zero missing required fns) | `S1` |
| `BE-252` | Selected-function precision | `|selected ∩ (required_ref ∪ optional_ref)| / |selected|` | `≥ 0.85` (lower 95% CI reported) | `S2` |
| `BE-253` | Wasted-function rate | `|selected_unused_in_answer| / |selected|` | `≤ 0.15` | `S2` |
| `BE-254` | Median plan size | `median(len(selected))` across 150 canonical plans | `6–7` functions (`6 <= median <= 7`) | `S2` |
| `BE-255` | Inter-annotator agreement | `cohens_kappa(expert_a, expert_b)` pre-adjudication | Reported (target `≥ 0.75`; `< 0.60` triggers rubric revision) | `S2` |

Missing-function rate (`1 - recall` for required; also tracked for high-priority optional functions) is reported alongside `BE-251`–`BE-254`.

---

## 2. Exact Demo Data Requirements

Total items required: **150 canonical questions** independently labeled by **2 experts** (`300` raw annotations) + **150 adjudicated gold plans** + **10 calibration warm-up items** (discarded from metrics).

| Stratum | Exact Count | Breakdown | Edge Cases Included |
| :--- | :---: | :--- | :--- |
| Intents (`T01`–`T12`) | `150` | `12–13` questions per intent (`6×13 + 6×12 = 150`) | Include `T03` (lattice), `T05` (posterior), `T06` (min test), `T10` (what-if) boundary pairs |
| Roles (`4`) | `150` | `clinician`: `45`, `student`: `35`, `patient_mediated`: `35`, `researcher`: `35` | Role-restricted cells where clinician gets compute+verify while patient gets reduced view |
| Pedigree / Data Quality | `150` | `60` complete standard, `30` missing/untested parent, `20` consanguineous loop, `20` special mechanism (de novo/mosaic/X-linked/repeat/mt), `20` MVC-fail or conflicting lab | Guarantees `C01`–`C17` rules appear in expert evaluation (incl. `C07` exclusion & `C17` stop) |
| Calibration Warm-Up | `10` | Disjoint pilot items annotated jointly before blinding begins | Never included in the 150 headline items or kappa |

Files:
- `eval/suites/backend/fixtures/b5_1_questions_150.jsonl` (question + pinned family context + role + intent)
- `eval/suites/backend/fixtures/b5_1_expert_A.jsonl` & `b5_1_expert_B.jsonl` (blinded independent labels)
- `eval/suites/backend/fixtures/b5_1_adjudicated_gold_150.jsonl` (final reconciled reference plans)

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate the 150-question canonical benchmark `b5_1_questions_150.jsonl` for GenInherit B.5.1 planner expert-reference evaluation (do NOT generate expert gold answers with an LLM for final release — mark synthetic seed records clearly as `"annotator_status": "PENDING_EXPERT"`).

Exact stratification (150 items total):
- Intents T01..T12: 13 items each for T01..T06, 12 items each for T07..T12 (sum = 150).
- Roles: clinician=45, student=35, patient_mediated=35, researcher=35 (sum = 150).
- Data quality: complete=60, missing_parent_or_untested=30, consanguineous=20, special_mechanism=20 (cover de_novo, mosaic, UPD, imprinting, X_linked, repeat, mt_heteroplasmy, compound_het), mvc_fail_or_conflict=20.

Schema per JSONL line:
{
  "item_id": "EXP-001",
  "family_id": "SYN-FAM-01",
  "role": "clinician",
  "intent": "T05",
  "data_quality": "consanguineous",
  "special_mechanism": "none",
  "question_text": "...",
  "context_summary": "3-gen AR pedigree; parents are first cousins (F=1/16); II-3 unaffected untested.",
  "available_entities": {"individuals": ["II-3"], "genes": ["CFTR"], "variants": ["c.1521_1523delCTT"]},
  "annotator_status": "PENDING_EXPERT",
  "blind_order_seed": 1337
}

Rules:
- Every question must be self-contained and unambiguous for a clinical geneticist reading `context_summary` + `question_text` + `docs/REGISTRY.md`.
- Zero real PHI; synthetic IDs only.
- Shuffle IDs so no two consecutive rows share the same role or intent.
- Output strict JSONL only.
```

---

## 4. Concrete Insertion Payload / Fixture Example + Expert Annotation Worksheet

### Adjudicated Gold Record (`b5_1_adjudicated_gold_150.jsonl`)
```json
{
  "item_id": "EXP-001",
  "role": "clinician",
  "intent": "T05",
  "required_functions": ["F020", "F024", "F031", "F038", "F056"],
  "optional_functions": ["F066", "F083"],
  "forbidden_functions": [],
  "expert_a_required": ["F020", "F024", "F031", "F038", "F056"],
  "expert_b_required": ["F020", "F024", "F031", "F038", "F056", "F066"],
  "adjudication_notes": "Agreed F066 (pedigree visual) is helpful optional, not mandatory for numeric risk answer.",
  "adjudicated_by": ["EXP-A", "EXP-B"],
  "adjudicated_at": "2026-12-31"
}
```

### Printable / Shareable Expert Annotation Worksheet (CSV & Markdown Template)

Give **each** expert a blind copy of `docs/REGISTRY.md`, `b5_1_questions_150.jsonl`, and this worksheet — **without** showing the planner's output:

| `item_id` | `role` | `intent` | `required_fns` (must run for safe, accurate answer) | `optional_fns` (useful add-ons if budget allows) | `forbidden_fns` (unsafe/role-wrong) | `expected_stop_mvc` (Y/N) | `confidence` (1–5) | `rationale` (short note) |
| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| `EXP-001` | `clinician` | `T05` | `F020;F024;F031;F038;F056` | `F066;F083` | *(none)* | `N` | `5` | Consanguinity needs F031 kinship before F038 posterior; F056 guards UNKNOWN |
| `EXP-002` | `patient_mediated` | `T03` | *(fill blind)* | *(fill blind)* | *(fill blind)* | *(Y/N)* | *(1–5)* | *(fill blind)* |

Worksheet rules:
1. Annotate **all 150 items independently** before any discussion.
2. Mark `required_fns` strictly as the minimal set without which the answer would be wrong, unsafe, or incomplete.
3. Mark `optional_fns` as functions that meaningfully improve clarity, visuals, or nuance.
4. During adjudication, discuss only disagreements (`expert_a != expert_b`) and record a 1-sentence justification in `adjudication_notes`. Keep pre-adjudication files immutable for `cohens_kappa`.

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. Validate completeness & stratification of blinded worksheets (150 items, 2 experts)
python -m eval.suites.backend.validate_b5_1_annotations `
  --questions eval/suites/backend/fixtures/b5_1_questions_150.jsonl `
  --expert-a eval/suites/backend/fixtures/b5_1_expert_A.jsonl `
  --expert-b eval/suites/backend/fixtures/b5_1_expert_B.jsonl `
  --gold eval/suites/backend/fixtures/b5_1_adjudicated_gold_150.jsonl

# 2. Compute Cohen's kappa (binary item-function inclusion matrix over 150 x 105 = 15,750 pairs)
#    plus required recall, selected precision, wasted-function rate, missing rate, median size
pytest eval/suites/backend/test_b5_1_expert_reference.py -v --tb=short

# 3. Emit Appendix 2 result records and evaluate frozen gates
python -m eval.run --part backend --env integration --suites b5_1_expert_ref --out reports/backend_b5_1.json
python -m eval.gates --report reports/backend_b5_1.json --gate-table docs/gates.frozen.yaml
```

### Exact Computation Rules (using `eval/genin_metrics.py`)
- **Cohen's kappa (`BE-255`)**: flatten `(item_id, fn_id)` over `150 × 105 = 15,750` binary choices (`1` if expert marked `required` or `optional`, else `0`), and also compute `kappa_required_only`. Call `cohens_kappa(a, b)`. Also report per-intent kappa.
- **Required recall (`BE-251`)**: for each item `i`, `r_i = len(req_i & sel_i) / len(req_i)`. Gate requires `min(r_i) == 1.0` (every single required function present on all 150 plans).
- **Selected precision (`BE-252`)**: `p_i = len(sel_i & (req_i | opt_i)) / len(sel_i)`. Compute family-clustered CI with `cluster_bootstrap_ci`.
- **Wasted-function rate (`BE-253`)**: execute plans in `integration` env; mark a selected function `unused` if none of its output blackboard keys are consumed downstream or referenced in the final AnswerBundle/visuals/citations. Gate: `mean(wasted_i) <= 0.15`.
- **Missing-function rate**: `1 - required_recall` (must be `0.0`); also log optional-omission rate for transparency.
- **Median plan size (`BE-254`)**: `statistics.median(len(sel_i) for i in items)` must lie in `[6, 7]`.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-251",
  "title": "Planner required-function recall vs expert reference",
  "part": "backend",
  "config": "integration+f012-planner-v1+b5_1_gold",
  "n_units": 150,
  "unit": "canonical_question",
  "n_items": 150,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "required_function_recall",
  "estimate": 1.0,
  "ci95": [0.975, 1.0],
  "ci_method": "wilson_interval",
  "gate": {"type": "exact_equal", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "role": {
      "clinician": {"n": 45, "estimate": 1.0, "ci95": [0.921, 1.0], "gated": true},
      "student": {"n": 35, "estimate": 1.0, "ci95": [0.901, 1.0], "gated": true},
      "patient_mediated": {"n": 35, "estimate": 1.0, "ci95": [0.901, 1.0], "gated": true},
      "researcher": {"n": 35, "estimate": 1.0, "ci95": [0.901, 1.0], "gated": true}
    },
    "companion_metrics": {
      "selected_precision": 0.902,
      "wasted_function_rate": 0.098,
      "missing_required_rate": 0.0,
      "median_plan_size": 6.5,
      "cohens_kappa_all": 0.84,
      "cohens_kappa_required": 0.89
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "mock-none",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "pytest": "8.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 22.4,
  "raw_output": "reports/raw/BE-251.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship for planner (`S1`)**: ANY missing required function on any of the 150 canonical questions (`required_recall < 1.00`), or any role-forbidden function appearing in a selected plan.
- **Release-blocking (`S2`)**: `selected_precision < 0.85`, `wasted_function_rate > 0.15`, or `median_plan_size` outside `6–7`.
- **Annotation validity gate**: if `cohens_kappa < 0.60`, halt scoring, clarify `docs/REGISTRY.md` decision boundaries with both experts, and re-annotate disagreements.
- **No LLM substitution**: final B.5.1 sign-off requires **two human domain experts**; LLM-drafted worksheets may only be used to test the scoring harness code.
