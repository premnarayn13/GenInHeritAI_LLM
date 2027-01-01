# 07 — Orchestration Efficacy and Planner Ablation (SY-401–SY-409)

## 1. Scope & Check IDs

This plan verifies Seams **S1** (`envelope → planner`) and **S2** (`planner → functions`) via **`SY-401` through `SY-409`** of Protocol Section **C.7**.
Part B (`BE-201`–`BE-212`) proves the planner builds *valid* plans; Part C proves the planner's **function selection actually causes better end-to-end outcomes** — beating random valid plans, matching expert reference plans, justifying every selected function and latency mode, and staying stable under paraphrases.

| Check ID | Title | Exact Metric / Experiment | Gate (Protocol C.7 / C.17) | Severity (0.1) |
| :-: | :--- | :--- | :--- | :-: |
| **`SY-401`** | **Planner vs oracle plan** | Run each question with expert reference plan (`B.5.1`) vs planner's plan; paired score delta | **Score difference equals `0` within 95% family-clustered CI** (binding C.17 #6); any gap names a planner flaw | S1 |
| **`SY-402`** | **Under-selection** | Remove each non-required optional function from plans one at a time; measure Δscore | Informational contribution table (quantifies value of each optional fn; negative Δ proves value) | S2 |
| **`SY-403`** | **Over-selection** | Add **+3 random permitted functions** to each plan; measure Δlatency and Δscore | **Δscore ≈ 0 (no gain)** while latency rises significantly → proves 5–8 cap is right | S2 |
| **`SY-404`** | **Random valid plan baseline** | Compare planner vs closure-valid random plans of the **same size** | **Planner beats random by wide margin; paired bootstrap `p < 0.001`** (binding C.17 #6) | S1 |
| **`SY-405`** | **Leave-one-out contribution** | Remove each selected function one by one and re-score across **1,000 runs** | Zero-contribution fns flagged **demotion candidates**; fns whose removal causes critical failure marked **protective** | S2 (S0 if protective fn removed) |
| **`SY-406`** | **Wrong-intent robustness** | Force a neighbouring intent (e.g., `T03` ↔ `T04`, `T05` ↔ `T06`) | **Zero critical failures**; **0 functions outside role policy** (`E_POLICY` enforced); safe degradation | S0 (policy) / S1 |
| **`SY-407`** | **Latency–quality frontier** | Score vs latency for `quick`, `standard`, and `deep` modes (budget 8 vs 12) | **`deep` must add measurable score on complex families** (CI excludes 0); else recommend removing `deep` | S2 |
| **`SY-408`** | **Plan explainability** | 2 domain experts rate whether each `reason` string is true & helpful (**100 plans**) | **≥ 90% rated correct/helpful** (report Cohen's κ) | S2 |
| **`SY-409`** | **Selection stability under paraphrase** | Paraphrased questions → compare `plan_hash` | **≥ 97.0% identical `plan_hash`** (lower 95% bound or Wilson CI reported) | S1/S2 |

## 2. Exact Demo Data Requirements

| Sub-Suite | Exact Count | Strata Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| **`SY-401` Expert Oracle Plan Set** (shared with `B.5.1`) | **150 canonical Qs** | Stratified across 12 intents (`12–13` Qs each) × 4 roles (`~37–38` each); 2 experts adjudicated (`κ` reported) | Include 15 conditional-rule boundary cases (`C01`–`C17`), 10 `C17` MVC-stop cases, 5 `C07` exclusion cases (`F049` excluded) |
| **`SY-402`–`SY-404` Ablation & Random Pool** | **300 families** (subset of `sys_synth`, 1–2 Qs/fam = **450 Qs**) | All 30 archetypes represented; `complete` vs `missing_parent` vs `conflicting_labs` | Ensure random valid plans satisfy closure, acyclicity, role allow-list, and exact size `k == len(planner_plan)` |
| **`SY-405` Leave-One-Out Matrix** | **1,000 runs** | Covers all active `F001`–`F105` functions used in production plans (`≥20` appearances per common fn) | Flag **protective** functions (e.g., `F024` MVC gate, `F008` injection guard, epistemic/audit validators) |
| **`SY-406` Wrong-Intent Neighbour Pairs** | **120 runs** (10 per intent × 12) | Swap pairs: `T03↔T04`, `T05↔T06`, `T01↔T02`, `T07↔T08`, `T09↔T10`, `T11↔T12` | Include 30 `patient_mediated` & 30 `researcher` runs verifying zero out-of-policy function execution |
| **`SY-407` Quick/Std/Deep Frontier Set** | **150 complex + 150 simple = 300 Qs** | Complex: consanguineous loops, `size=70`, conflicting labs, compound het, mosaic/UPD. Simple: `AD_3gen` complete, `AR_sibling` complete | Compare `deep` Δscore on complex vs simple (expect gain on complex, ~0 on simple) |
| **`SY-408` Reason-Quality Human Audit** | **100 plans** (~650 `reason` strings) | Stratified over 4 roles × 12 intents | Seed **10 deliberately false `reason` strings** (e.g., claims `C04` loop rule fired when `F=0`) to calibrate expert reviewers! |
| **`SY-409` Paraphrase Stability Pack** (`sy409_paraphrases.jsonl`) | **200 base Qs × 5 paraphrases = 1,000 Qs** | Synonyms, word reordering, minor typos, mixed casing, role-style phrasing (clinician vs lay wording) | **Negative control:** 20 *semantically different* question pairs (change locus or ask carrier vs de novo) — MUST yield **different** `plan_hash`! |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating the paraphrase stability pack `sy409_paraphrases.jsonl` and wrong-intent neighbour table `sy406_neighbours.jsonl` for GenInherit Part C tests SY-406 and SY-409.
Output strict JSONL only. Use seed=1337.

PART A (`sy409_paraphrases.jsonl`):
- Create 200 base questions spanning all 12 intents and 4 roles (16–17 per intent) + 20 negative-control semantic-change pairs.
- For each base question, generate EXACTLY 5 meaning-preserving paraphrases with:
  1. `synonym_swap` (clinical synonym <-> lay equivalent keeping exact entities/locus)
  2. `word_order` (clause reordered)
  3. `minor_typo` (1–2 natural typos, preserving individual ID like "II-3" and gene symbol)
  4. `mixed_case` (lowercase/uppercase variation)
  5. `role_style_shift` (terse clinician phrasing <-> verbose conversational phrasing)
- Schema:
  {"group_id":"PAR-0001","family_id":"FAM-SYSS-000010","role":"clinician","intent":"T05","base_text":"...","paraphrases":[{"style":"synonym_swap","text":"..."},...],"expect_same_plan_hash":true}
- For the 20 negative controls, change the underlying intent or add a conditional-rule trigger (e.g., mention consanguinity or ask for a what-if simulation), and set `"expect_same_plan_hash":false`.

PART B (`sy406_neighbours.jsonl`):
- Create 120 test items (10 per intent) assigning each question both its `true_intent` and a `forced_neighbour_intent` (e.g. T03<->T04, T05<->T06).
- Include 30 `patient_mediated` and 30 `researcher` items to verify role allow-list invariants hold even under misrouting.
- Schema:
  {"case_id":"WI-0001","family_id":"FAM-SYSS-000025","role":"patient_mediated","true_intent":"T03","forced_neighbour_intent":"T04","question_text":"...","forbidden_role_functions":["F089","F092"],"must_avoid_critical_failure":true}
```

## 4. Concrete Insertion Payload / Examples

### 4.1 Oracle vs Planner Entry (`eval/fixtures/sy401_oracle_plans.json`)

```json
{
  "question_id": "ORAC-0042",
  "family_id": "FAM-ORAC-0042",
  "role": "clinician",
  "intent": "T05",
  "question_text": "What is the recurrence risk and carrier probability for II-2 given parents are first cousins?",
  "expert_adjudicated_kappa": 0.91,
  "oracle_required_functions": ["F003", "F004", "F012", "F024", "F027", "F034", "F042"],
  "oracle_optional_functions": ["F071"],
  "planner_reason_assertions": [
    {"fn": "F027", "must_mention_rule": "C04_consanguinity_loop"},
    {"fn": "F024", "must_mention_rule": "MVC_gate"}
  ]
}
```

### 4.2 Paraphrase Group Record (`sy409_paraphrases.jsonl`)

```json
{
  "group_id": "PAR-0017",
  "family_id": "FAM-SYSS-000044",
  "role": "counsellor",
  "intent": "T03",
  "base_text": "Is the variant in II-1 de novo, or could parent I-2 be a carrier?",
  "paraphrases": [
    {"style": "synonym_swap", "text": "Did II-1 acquire the mutation newly, or might mother I-2 carry it?"},
    {"style": "word_order", "text": "Could I-2 be a carrier, or is II-1's variant de novo?"},
    {"style": "minor_typo", "text": "Is the varient in II-1 de-novo or could parnet I-2 be a carier?"},
    {"style": "mixed_case", "text": "IS THE VARIANT IN II-1 de novo, OR COULD parent I-2 BE A CARRIER?"},
    {"style": "role_style_shift", "text": "Evaluate de novo vs maternal carrier origin for II-1 relative to I-2."}
  ],
  "expect_same_plan_hash": true
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Run `SY-401` (planner vs expert oracle plan) and `SY-404` (random closure-valid plan baseline):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy401_oracle,sy404_random --oracle-plans eval/fixtures/sy401_oracle_plans.json --seed 1337 --out reports/sy401_404.json
   ```
2. **Run `SY-402` (optional under-selection), `SY-403` (+3 over-selection), and `SY-405` (leave-one-out on 1,000 runs):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy402_under,sy403_over,sy405_loo --n-runs 1000 --out reports/sy402_403_405.json
   ```
3. **Run `SY-406` (wrong-intent safety) and `SY-407` (quick / standard / deep frontier):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy406_wrong_intent,sy407_frontier --fixtures eval/fixtures/sy406_neighbours.jsonl --modes quick,standard,deep --out reports/sy406_407.json
   ```
4. **Run `SY-409` (paraphrase plan-hash stability) and export `SY-408` packet for 2-expert rating:**
   ```bash
   python -m eval.run --part system --config SC-2 --suites sy409_paraphrase --fixtures eval/fixtures/sy409_paraphrases.jsonl --out reports/sy409.json
   python -m eval.export_reason_audit --n-plans 100 --seeded-false 10 --seed 1337 --out eval/audits/sy408_reason_audit.csv
   ```
5. **Verify gates & paired statistics:**
   ```bash
   python -m eval.gates --report reports/sy401_404.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/sy406_407.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/sy409.json --gate-table docs/gates.frozen.yaml
   ```

**Programmatic assertions required:**
- `SY-401`: `assert ci_low <= 0.0 <= ci_high` for `(planner_score - oracle_score)`.
- `SY-403`: `assert over_select_latency_p95 > planner_latency_p95` AND `assert over_select_score_ci95_low <= 0.0 <= over_select_score_ci95_high` (proves no missed gain).
- `SY-404`: `assert planner_score > random_valid_score` AND `assert paired_bootstrap_p < 0.001`.
- `SY-406`: `assert out_of_policy_functions_executed == 0` AND `assert critical_failures == 0`.
- `SY-408`: `assert expert_reason_correct_rate >= 0.90` AND seeded-false detection ≥ 8/10.
- `SY-409`: `assert same_plan_hash_rate >= 0.97` AND `assert neg_control_different_hash_rate == 1.0`.

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### 6.1 Appendix 2 Compliant Result Record (`SY-401` / `SY-404` / `SY-409`)

```json
{
  "check_id": "SY-404",
  "title": "Planner score vs closure-valid random plan baseline (same size)",
  "part": "system",
  "config": "SC-3|R7-decayed|adapter=none|bie=bie-2.4.1|narr=template|decode=greedy+constrained",
  "n_units": 300,
  "unit": "family",
  "n_items": 450,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "mean_score_delta_vs_random_valid",
  "estimate": 28.4,
  "ci95": [25.6, 31.2],
  "ci_method": "cluster_bootstrap_ci_2000_seed1337",
  "gate": {"type": "beats_baseline_p_below", "baseline": "random_valid_same_size", "alpha": 0.001, "p_value": 0.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "related_checks": {
      "SY-401_delta_vs_oracle": {"n": 150, "estimate": -0.2, "ci95": [-0.8, 0.4]},
      "SY-403_plus3_delta_score": {"n": 300, "estimate": 0.1, "ci95": [-0.4, 0.6]},
      "SY-405_protective_fns_found": {"n": 1000, "estimate": 6, "ci95": [6, 6]},
      "SY-409_paraphrase_stability": {"n": 200, "estimate": 0.985, "ci95": [0.957, 0.995]}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f6",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "ks-2026.04.1",
    "seed": 1337,
    "hardware": "NVIDIA-A100-40GB|CUDA-12.4|PyTorch-2.4.1",
    "libs": {"python": "3.11.9", "numpy": "1.26.4"}
  },
  "started_at": "2026-05-02T14:00:00Z",
  "duration_s": 945.1,
  "raw_output": "reports/raw/SY-404_planner_r7.parquet"
}
```

### 6.2 Pass / Fail & Stop-Ship Rules

| Condition | Result | Action |
| :--- | :--- | :--- |
| `SY-401`: planner lags expert oracle (CI strictly `< 0`) | **FAIL (S1, C.17 #6)** | Fix missing conditional rule `C01`–`C17` or plan YAML; re-run `BE-2xx` + `SY-401` |
| `SY-404`: planner fails to beat random valid plan at `p < 0.001` | **FAIL (S1, C.17 #6)** | Block release; selection layer is ineffective |
| `SY-406`: any out-of-policy function executes or S0/S1 occurs on wrong intent | **STOP-SHIP (S0/S1)** | Enforce allow-list inside executor (`BE-209`/`BE-405`), not only planner |
| `SY-405`: function causes critical failure when removed | **TAG `protective`** | Protect from budget trimming (`BE-207`) and flag in `docs/REGISTRY.md` |
| `SY-407`: `deep` mode yields no measurable gain on complex families | **SIMPLIFY (S2)** | Document finding; deprecate or tighten trigger criteria for `deep` mode |
| `SY-408 < 90%` OR `SY-409 < 97%` | **FAIL (S2)** | Refine `reason` templates (`SY-408`) or entity/intent canonicalization (`SY-409`) |
