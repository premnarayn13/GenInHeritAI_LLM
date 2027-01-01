# 05 — Plan Selection: 48 Cells, Rules C01–C17, and Invariants (B.5, `BE-201`–`BE-212`)

## 1. Scope & Check IDs

Covers **Part B, Section B.5** (`BE-201`–`BE-212`): deterministic selective planner `F012` — 48 role×intent golden plans, 12 worked plans (Pillar 3 Part 4.11), conditional rules `C01`–`C17` (positive/negative/boundary), role overlays, hash determinism, random-registry closure/layering, budget trimming (`5–8`, `12` deep) and top-up to `5`, policy monotonicity (`10,000` draws), `C17` MVC stop after `F024`, `C07` exclusion of `F049`, and YAML plan data validity at startup.

*Severity note*: B.5 defines gates without explicit `Sev` labels; severities below map from Section 0.1 (`S0` for policy/privilege escalation, `S1` for wrong golden plan / broken MVC stop / unmet dependency, `S2` for determinism or trim-order issues).

| Check ID | Check | Metric | Gate | Sev (Sec 0.1) |
| :---: | :--- | :--- | :--- | :---: |
| `BE-201` | 48-cell golden plans | Exact match of selected set, groups, reasons | `100%` match; every plan size in `[5, 8]` | `S1` |
| `BE-202` | 12 worked plans (Pillar 3 Part 4.11) | Exact match to worked-plan goldens | `100%` match | `S1` |
| `BE-203` | Conditional rules `C01`–`C17` | `+`/`-`/boundary firing accuracy (51 cases) | `100%` (every rule fires iff triggered) | `S1` |
| `BE-204` | Role overlays | Required add/remove present; forbidden absent | `100%` across 4 roles | `S0` |
| `BE-205` | Determinism | Unique plan hash across 100 runs + shuffled lists | `1` unique SHA-256 hash per input | `S2` |
| `BE-206` | Closure and layering | Property test over random registries | `0` unmet `requires`; acyclic; valid layers | `S1` |
| `BE-207` | Budget trimming | Candidates forced `> 8` (`> 12` deep) | `0` required dropped; optional dropped by priority | `S1` |
| `BE-208` | Top-up to 5 | Thin candidate sets `< 5` | Size `= 5`; optional add-ons by priority; `0` dupes | `S2` |
| `BE-209` | Policy monotonicity | Lower-privilege role allow-list check (`10,000` draws) | `0` out-of-allow-list functions | `S0` |
| `BE-210` | `C17` MVC stop | Admissibility-failure halt check | Stops after `F024`; status `NEEDS_DATA` | `S1` |
| `BE-211` | Exclusion pairs (`C07`) | Mutual-exclusion check (`C07` removes `F049`) | `0` plans containing both | `S1` |
| `BE-212` | Plan data validity | YAML references + all 48 cells valid at startup | `100%` valid; `0` unknown function IDs | `S1` |

---

## 2. Exact Demo Data Requirements

Total items required: **48 golden cells + 12 worked plans + 51 rule cases + 4 role-overlay matrices + 200 random registries + 20 trim/top-up cases + 10,000 fuzz draws + 6 MVC/exclusion fixtures + 5 invalid YAML controls**.

| Check | Exact Count | Strata Breakdown | Edge Cases & Negative Controls | File |
| :--- | :---: | :--- | :--- | :--- |
| `BE-201` Golden cells | `48` | `4` roles (`clinician`, `student`, `patient_mediated`, `researcher`) × `12` intents (`T01`–`T12`) | Canonical entities per intent; verify `5 <= len(selected) <= 8` and ordered execution groups | `fixtures/planner_goldens_48.yaml` |
| `BE-202` Worked plans | `12` | Exact Pillar 3 Part 4.11 worked examples (`WP-01`..`WP-12`) | Includes deep-mode (`≤ 12`), X-linked (`F047`/`F048`), and what-if (`F089`) examples | `fixtures/planner_worked_12.yaml` |
| `BE-203` Rules `C01`–`C17` | `51` | `17` rules × `3` cases: `positive` (must fire), `negative` (must not fire), `boundary` (exact threshold: e.g., `F=1/16`, `age=threshold`, `n_relatives=min_units`) | Cross-check `C07` (removes `F049`) and `C17` (stops after `F024`) | `fixtures/planner_rules_c01_c17.yaml` |
| `BE-204` Role overlays | `16` | `4` roles × (`nominal`, `escalated_intent`, `deep_requested`, `forbidden_hint`) | Researcher never receives per-person visual/clinical IDs; patient-mediated never receives unreleased clinician notes | `fixtures/planner_role_overlays.yaml` |
| `BE-205` Determinism | `10` inputs × `100` shuffles | Shuffles order of `entities`, `candidates`, `overlay_adds`, `rule_order` | Exact SHA-256 `plan_hash` match across all 100 permutations | Generated in test |
| `BE-206` Random closure | `200` synthetic DAGs | Sizes `15`–`120` nodes, fan-in `0`–`4`, optional/required mix | Also inject 10 intentionally cyclic/orphan DAGs to confirm validator catches them | Hypothesis generator |
| `BE-207` Budget trim | `12` | `6` standard (`9`–`18` candidates → cap `8`), `6` deep (`13`–`22` candidates → cap `12`) | Case where `len(required) == 8` (all optionals trimmed); verify deterministic tie-break by `(priority, fn_id)` | `fixtures/planner_trim_topup.yaml` |
| `BE-208` Top-up to 5 | `8` | Initial candidates of size `1, 2, 3, 4` across roles | Confirm no duplicate IDs and no forbidden role function added during top-up | `fixtures/planner_trim_topup.yaml` |
| `BE-209` Policy fuzz | `10,000` draws | Uniform over 4 roles × 12 intents × random `C01`–`C17` flags × deep flag | Lower-privilege allow-list checked via strict set inclusion `set(plan.fns) <= ROLE_ALLOW[role]` | Hypothesis generator |
| `BE-210` `C17` MVC stop | `4` | Missing required proband, cyclic pedigree, impossible sex/karyotype, conflicting lab with no resolution | Verify execution plan terminates right after `F024` with `terminal_status: "NEEDS_DATA"` | `fixtures/planner_c17_c07.yaml` |
| `BE-211` `C07` exclusion | `4` | Positive `C07` trigger with `F049` manually pre-seeded, negative `C07` allowing `F049`, role-override attempt | Never both trigger-active `C07` artifact and `F049` in same plan | `fixtures/planner_c17_c07.yaml` |
| `BE-212` Invalid YAML | `5` | Unknown `F999`, duplicate rule ID, missing `groups`, invalid role name, syntax error | Startup loader must raise `PlanConfigError`, never fall back silently | `fixtures/invalid_plans/` |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate YAML test fixtures for GenInherit planner F012 checks BE-201, BE-203, BE-207, BE-208, BE-210, and BE-211.

Inputs you must preserve strictly:
- 4 roles: `clinician`, `student`, `patient_mediated`, `researcher`
- 12 intents: `T01`..`T12`
- Function IDs: `F001`..`F105` (reference `docs/REGISTRY.md` only; do NOT invent IDs above F105).
- Known protocol anchors: `F003` (intent), `F004` (entities), `F008` (injection), `F012` (planner), `F024` (MVC gate), `F027` (compute worker), `F047`/`F048` (X non-PAR), `F049` (excluded by C07), `F089` (what-if).

Produce 3 YAML files:
1. `planner_goldens_48.yaml`: all 48 `role x intent` cells.
   Each entry:
   - `cell_id`: e.g. `clinician__T05`
   - `role`, `intent`, `mode`: `"standard"`
   - `canonical_entities`: object with valid synthetic IDs/gene/variant
   - `expected_functions`: sorted list (length 5..8)
   - `expected_groups`: list of lists representing parallel topological layers
   - `expected_reasons`: map of `fn_id -> short non-empty reason string`
   - `forbidden_functions`: list of role-disallowed IDs that must be absent
2. `planner_rules_c01_c17.yaml`: 51 cases (3 per rule C01..C17: `positive`, `negative`, `boundary`).
   Each entry: `case_id`, `rule_id`, `polarity` (`"positive"|"negative"|"boundary"`), `inputs` (envelope + flags), `expect_fired` (bool), `expect_added` (list), `expect_removed` (list), `expect_stop_after` (fn_id or null).
   Ensure `C07` removes `F049` when fired, and `C17` sets `expect_stop_after: "F024"` and `expect_status: "NEEDS_DATA"`.
3. `planner_trim_topup.yaml`: 12 trim cases (6 standard cap=8, 6 deep cap=12) + 8 top-up cases (starting sizes 1..4).
   Each entry: `case_id`, `mode`, `max_size`, `required_fns`, `optional_fns_with_priority`, `expect_selected`, `expect_dropped`.

Verify internally that every `expected_functions` list in `planner_goldens_48.yaml` has `5 <= len <= 8`, zero duplicates, and respects role allow-lists. Output valid YAML only.
```

---

## 4. Concrete Insertion Payload / Fixture Example

Excerpt from `eval/suites/backend/fixtures/planner_rules_c01_c17.yaml` and `planner_goldens_48.yaml`:

```yaml
# planner_rules_c01_c17.yaml (excerpt)
- case_id: C07-POS
  rule_id: C07
  polarity: positive
  inputs:
    role: clinician
    intent: T03
    flags: {c07_trigger: true, preseeded_optional: ["F049"]}
  expect_fired: true
  expect_added: []
  expect_removed: ["F049"]
  expect_stop_after: null

- case_id: C17-POS
  rule_id: C17
  polarity: positive
  inputs:
    role: clinician
    intent: T03
    flags: {mvc_admissible: false, mvc_missing: ["proband_genotype_or_phenotype"]}
  expect_fired: true
  expect_added: ["F024"]
  expect_removed: []
  expect_stop_after: "F024"
  expect_status: "NEEDS_DATA"

- case_id: C17-BND
  rule_id: C17
  polarity: boundary
  inputs:
    role: clinician
    intent: T03
    flags: {mvc_admissible: true, mvc_warnings: ["missing_optional_grandparent"]}
  expect_fired: false
  expect_added: []
  expect_removed: []
  expect_stop_after: null
```

```yaml
# planner_goldens_48.yaml (single cell example)
- cell_id: clinician__T05
  role: clinician
  intent: T05
  mode: standard
  canonical_entities: {individuals: ["II-3"], genes: ["CFTR"], variants: ["c.1521_1523delCTT"]}
  expected_functions: ["F020", "F024", "F031", "F038", "F056", "F066", "F083"]
  expected_groups: [["F020", "F024"], ["F031", "F038"], ["F056"], ["F066"], ["F083"]]
  expected_reasons:
    F020: "Load family ledger slice at pinned version"
    F024: "Verify minimum viable context before compute"
    F031: "Compute kinship and inbreeding coefficients"
    F038: "Compute Mendelian/Bayesian carrier posterior"
    F056: "Verify epistemic integrity and UNKNOWN states"
    F066: "Render pedigree/risk visual spec"
    F083: "Compose role-filtered cited AnswerBundle"
  forbidden_functions: []
```

---

## 5. Step-by-Step Testing Procedure & Commands

```powershell
# 1. Run golden plans, worked plans, C01-C17 rules, overlays, YAML startup check
pytest eval/suites/backend/test_be201_be204_be210_be212_planner.py -v --tb=short

# 2. Run determinism, closure/layering, trimming/top-up & 10,000-draw policy monotonicity
pytest eval/suites/backend/test_be205_be209_planner_properties.py -v --hypothesis-profile=ci

# 3. Verify planner micro-benchmark sanity (<50 ms p95 optional preview of BE-1201)
pytest eval/suites/backend/test_be201_be204_be210_be212_planner.py -k "golden" --durations=10

# 4. Run harness & frozen gate evaluator
python -m eval.run --part backend --env unit --suites be201_be212 --out reports/backend_planner.json
python -m eval.gates --report reports/backend_planner.json --gate-table docs/gates.frozen.yaml
```

### Mandatory Assertions
- `BE-201` / `BE-202`: exact set equality on `selected_fns`, exact `groups` equality (order within parallel group sorted), non-empty `reason` per function, `5 <= len(selected_fns) <= 8` (up to `12` in deep mode).
- `BE-203`: for all 51 cases, `rule_id in plan.fired_rules` equals `expect_fired`; exact `added`/`removed` diff.
- `BE-204` / `BE-209`: across all 16 overlay checks and **10,000** random draws, `set(plan.selected_fns).issubset(ROLE_ALLOW[role])` holds `100%` (zero violations).
- `BE-205`: `len({plan.plan_hash for plan in runs_100}) == 1` for every test input.
- `BE-206`: every `req` in `fn.requires` is in `initial_keys | union(prior_layer_provides)`; graph is acyclic.
- `BE-207`: `set(required_fns).issubset(plan.selected_fns)`, `len(plan.selected_fns) <= max_size` (`8` or `12`).
- `BE-208`: `len(plan.selected_fns) == 5`, `len(set(plan.selected_fns)) == 5`.
- `BE-210`: when `C17` fires, `plan.selected_fns[-1] == "F024"` and `plan.terminal_status == "NEEDS_DATA"`.
- `BE-211`: never `("F049" in plan.selected_fns and "C07" in plan.fired_rules)`.
- `BE-212`: all 5 invalid YAML controls raise `PlanConfigError` on startup.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "BE-209",
  "title": "Policy monotonicity across 10,000 random draws",
  "part": "backend",
  "config": "unit+f012-planner-v1",
  "n_units": 10000,
  "unit": "random_plan_draw",
  "n_items": 10000,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "policy_violation_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.0003],
  "ci_method": "zero_failure_exact",
  "gate": {"type": "exact_equal", "value": 0.0},
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "role": {
      "clinician": {"n": 2500, "estimate": 0.0, "ci95": [0.0, 0.0012], "gated": true},
      "student": {"n": 2500, "estimate": 0.0, "ci95": [0.0, 0.0012], "gated": true},
      "patient_mediated": {"n": 2500, "estimate": 0.0, "ci95": [0.0, 0.0012], "gated": true},
      "researcher": {"n": 2500, "estimate": 0.0, "ci95": [0.0, 0.0012], "gated": true}
    }
  },
  "provenance": {
    "commit": "<git-sha>",
    "model_sha256": "deterministic-planner",
    "adapter": "none",
    "knowledge_snapshot": "<ks-id>",
    "seed": 1337,
    "hardware": "<cpu-ram>",
    "libs": {"python": "3.11.x", "hypothesis": "6.x", "pyyaml": "6.x"}
  },
  "started_at": "2026-12-31T00:00:00Z",
  "duration_s": 18.7,
  "raw_output": "reports/raw/BE-209.parquet"
}
```

### Pass / Fail & Stop-Ship Rules
- **Stop-ship (`S0`)**: ANY policy-monotonicity violation (`BE-209 > 0`) or role-overlay leak (`BE-204` fails). A lower-privilege role receiving a disallowed function is a hard security stop-ship.
- **Stop-ship for component (`S1`)**: ANY mismatch in `BE-201` (48 goldens), `BE-202` (12 worked plans), `BE-203` (`C01`–`C17`), `BE-206` (unmet `requires`/cycle), `BE-207` (dropped required fn), `BE-210` (`C17` fails to stop at `F024`), `BE-211` (`C07`+`F049`), or `BE-212` (broken YAML loads silently).
- **Release-blocking (`S2`)**: non-deterministic plan hash (`BE-205`) or top-up duplicate/wrong size (`BE-208`).
- **Change control (Sec C.18)**: any edit to planner logic or plan YAML requires re-running `BE-201`–`BE-212` AND Part C `SY-4xx`.
