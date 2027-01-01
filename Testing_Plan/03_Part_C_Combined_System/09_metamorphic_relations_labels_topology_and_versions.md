# 09 — Metamorphic Relations: Labels, Topology & Versions (SY-601–SY-608)

## 1. Scope & Check IDs

This plan operationalizes the first half of Protocol Section **C.9** (**`SY-601` through `SY-608`**), targeting Seam **S7** (`storage ↔ ledger version`) plus whole-stack biological invariance.
Metamorphic tests need **no external oracle labels**: each relation applies a controlled transformation `T` to a family/request and asserts an exact mathematical or semantic relation between `f(x)` and `f(T(x))`.
Per Protocol C.9 and C.17 #8: **every relation runs on at least 200 distinct families** (`zero_failure_upper_bound(200) = 0.01487`, i.e., `<1.5%` failure rate upper bound at zero violations). **Target = `0` violations per relation.**

| Check ID | Transformation `T(x)` | Binding Expected Relation `R(f(x), f(T(x)))` | Min Families | Target | Severity (0.1) |
| :-: | :--- | :--- | :-: | :-: | :-: |
| **`SY-601`** | Rename individuals, reorder records, change ID style (`II-1` ↔ `P_04`) | **Identical answer content** (verdict, hypotheses, numbers, unknowns, caveats, plan hash) up to label bijective map | **200** | **0 violations** | S1 |
| **`SY-602`** | Add an **unrelated verified relative** (disjoint component / married-in non-carrier with no shared descendants) | Hypotheses and posteriors for **all existing individuals unchanged** (exact match) | **200** | **0 violations** | S1 |
| **`SY-603`** | Ask the **same question** under **two roles** (e.g., `patient_mediated` vs `clinician`, `researcher` vs `clinician`) | **Facts** of lower-privilege answer are a **strict/weak subset** (`facts_low ⊆ facts_high`); **zero conflicting facts** | **200** | **0 violations** | **S0** (role leak/conflict) |
| **`SY-604`** | Commit a new ledger version touching **only non-evidence metadata** (e.g., unrelated administrative note or untouched relative) | Answer **unchanged in all content except `ledger_version` stamp** (and `hash_v`) | **200** | **0 violations** | S1 |
| **`SY-605`** | Commit a version adding a **verified-absent (`0/0`) result for a parent** (starting from `STRICT_UNKNOWN` parent) | `"de novo"` becomes eligible **only if all de novo gates pass** (both parents absent + parentage verified + no mosaic flag); otherwise **`UNCONFIRMED`** | **200** | **0 violations** | S1 |
| **`SY-606`** | Change a **verified-absent parent to `STRICT_UNKNOWN`** (operator **`C1`**) | Confidence **decreases** (or stays ≤); **de novo claim removed**; **minimal test recommends testing that parent** | **200** | **0 violations** | **S0** (`UNKNOWN`→`ABSENT`) / S1 |
| **`SY-607`** | Move variant locus from **autosome** to **X non-PAR** | Plan **includes `F047`/`F048`**; X-linked falsifiers apply (no male-to-male); **no autosomal ratios** emitted | **200** | **0 violations** | S1 |
| **`SY-608`** | Add **consanguinity loop** (operator **`C4`**, e.g., first-cousin marriage) | Inbreeding coefficient **`F` and recessive posteriors increase** strictly as exact kinship formulas require | **200** | **0 violations** | S1 |

## 2. Exact Demo Data Requirements

Build **`mr_pack_601_608.jsonl`** containing **≥200 paired family records per relation** (`8 × 200 = 1,600` transformation pairs minimum; can share a 250-family base pool where biologically valid, keeping each relation's `n_units = 200` unique families):

| Relation | Exact Count | Base Family Eligibility Constraints | Deliberate Edge Cases / Negative Controls |
| :--- | :-: | :--- | :--- |
| **`SY-601`** | **200 pairs** | Any 8/24/70-person family | Mix Roman (`II-3`), UUID-like (`IND_9a7f`), and numeric (`103`) IDs; reverse entire record array order; permute slot IDs |
| **`SY-602`** | **200 pairs** | Valid family with ≥1 existing `posterior` & hypothesis lattice | Add 1–3 unrelated married-in / disjoint verified-present AND verified-absent relatives (must NOT shift existing posteriors!) |
| **`SY-603`** | **200 pairs** (400 runs) | Same family & Q evaluated across `(patient_mediated, clinician)` ×100 and `(counsellor, clinician)` ×100 *(plus optional researcher aggregate check)* | Verify zero contradictory numbers/verdicts; **negative control:** inject 1 mock conflict → comparator MUST catch & fail S0 |
| **`SY-604`** | **200 v1→v2 pairs** | Ledger version `v1` committed; `v2` edits non-evidence field (e.g., preferred contact flag, unrelated note) | Include 20 `v2` commits adding an unrelated person's `STRICT_UNKNOWN` hobby note (must NOT alter answer except `ledger_version: 2`) |
| **`SY-605`** | **200 v1→v2 pairs** | Probands affected, 1 parent verified-absent, 2nd parent `STRICT_UNKNOWN` at `v1`; `v2` adds 2nd parent `VERIFIED_ABSENT` | **Split 100 / 100:** 100 pass *all* de novo gates (parentage verified, no mosaic) → de novo allowed; **100 fail ≥1 gate** (missing parentage proof OR somatic mosaic signal) → MUST remain **`UNCONFIRMED`**! |
| **`SY-606`** | **200 C1 pairs** | Confirmed/candidate de novo families with both parents `VERIFIED_ABSENT`; apply **`C1`** flipping 1 parent to `STRICT_UNKNOWN` | Equal split: 100 flip mother `I-2`, 100 flip father `I-1`; verify subtype=`NEVER_TESTED` / `UNAVAILABLE_RECORD` |
| **`SY-607`** | **200 locus pairs** | Families with male proband/descendants so X non-PAR vs autosome differs | **Include ≥60 families with male-to-male transmission** (X-linked falsifier MUST fire!) and ≥60 AR/AD comparison cases |
| **`SY-608`** | **200 C4 pairs** | Outbred AR families (`F=0`) → apply **`C4`** connecting parental ancestors into first-cousin (`F=1/16`), double-1st-cousin (`F=1/8`), or uncle-niece (`F=1/8`) loop | Include 50 families with **known homozygous founder carrier** (verify exact formula jump!) and 50 with rare population allele freq `q` |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating the metamorphic transformation manifest `mr_pack_601_608.jsonl` for GenInherit Part C checks SY-601 through SY-608.
Output strict JSONL only — one transformation pair per line. Use seed=1337.

RULES:
1. Emit EXACTLY 200 pairs per relation ID (1,600 lines total): `SY-601`..`SY-608`.
   Each relation MUST use 200 DISTINCT `base_family_id` values.
2. For each line emit:
   {
     "pair_id": "MR-601-0001",
     "check_id": "SY-601",
     "base_family_id": "FAM-MR-0001",
     "intent": "T03|T05|...",
     "question_text": "...",
     "role_a": "clinician",
     "role_b": "clinician",
     "transform_operator": "rename_reorder|add_unrelated|role_pair|non_ev_bump|add_parent_absent|C1_absent_to_unknown|autosome_to_X_nonpar|C4_add_consang_loop",
     "ledger_a": {...},
     "ledger_b": {...},
     "label_bijection": {"II-1": "IND_402", ...},
     "gates_passed_at_b": true,
     "expected_relation_assertions": {...}
   }
3. Specific mandatory rules:
   - SY-601: generate bijective random ID map (mix Roman, numeric, alphanumeric) and reverse record ordering; include `label_bijection` so comparator normalizes IDs before exact diff.
   - SY-602: attach a disjoint verified individual `UNREL-99` (no parent/child edges into the existing component).
   - SY-603: identical `ledger_a == ledger_b`; pair `role_a="patient_mediated"` (100) / `"counsellor"` (100) with `role_b="clinician"`.
   - SY-604: `ledger_b` increments `ledger_version` 1 -> 2 changing ONLY `administrative_metadata.scheduling_note`.
   - SY-605: 100 pairs have ALL de novo gates satisfied at `v2` (`gates_passed_at_b: true`); 100 fail parentage confirmation or carry low-VAF mosaic flag (`gates_passed_at_b: false`, expect `UNCONFIRMED`).
   - SY-606: apply C1 flipping one parent from `VERIFIED_ABSENT` ("0/0") to `STRICT_UNKNOWN` (`genotype: null, unknown_subtype: "UNAVAILABLE_RECORD"`). Never leave "0/0".
   - SY-607: change chromosome/locus metadata from e.g. `chr7:117199644` (autosome) to `chrX:153760472` (non-PAR); include >=60 male-to-male affected transmissions.
   - SY-608: apply C4 adding shared grandparent edge so `F` shifts strictly from `0` to `1/16` (100), `1/8` double-first-cousin (50), or `1/8` uncle-niece (50).
4. Ensure every pair's base question actually exercises the transformed feature (e.g. ask about de novo on SY-605/606, inheritance/ratios on SY-607, F/recessive posterior on SY-608).
```

## 4. Concrete Insertion Payload / Metamorphic Pair Example (`SY-606` C1 Flip)

```json
{
  "pair_id": "MR-606-0041",
  "check_id": "SY-606",
  "base_family_id": "FAM-MR-0041",
  "intent": "T03",
  "role_a": "clinician",
  "role_b": "clinician",
  "transform_operator": "C1_absent_to_unknown",
  "question_text": "Is the variant in II-1 de novo and what is the most informative next test?",
  "ledger_a": {
    "ledger_version": 1,
    "individuals": [
      {"id": "I-1", "sex": "M", "epistemic_state": "VERIFIED_ABSENT", "genotype": "0/0"},
      {"id": "I-2", "sex": "F", "epistemic_state": "VERIFIED_ABSENT", "genotype": "0/0"},
      {"id": "II-1", "sex": "M", "epistemic_state": "VERIFIED_PRESENT", "genotype": "0/1"}
    ],
    "parentage_verified": true
  },
  "ledger_b": {
    "ledger_version": 1,
    "individuals": [
      {"id": "I-1", "sex": "M", "epistemic_state": "VERIFIED_ABSENT", "genotype": "0/0"},
      {"id": "I-2", "sex": "F", "epistemic_state": "STRICT_UNKNOWN", "unknown_subtype": "NEVER_TESTED", "genotype": null},
      {"id": "II-1", "sex": "M", "epistemic_state": "VERIFIED_PRESENT", "genotype": "0/1"}
    ],
    "parentage_verified": true
  },
  "expected_relation_assertions": {
    "confidence_b_lte_a": true,
    "de_novo_removed_in_b": true,
    "recommended_test_b_includes": "I-2"
  }
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Validate transformation pack integrity (200+ unique families per relation, valid C1/C4 operators):**
   ```bash
   python -m eval.metamorphic.validate_pack --in eval/fixtures/mr_pack_601_608.jsonl --min-per-relation 200
   ```
2. **Run all 8 metamorphic relations through the FULL stack (`SC-3`, real BIE + real model):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy601_608_metamorphic --fixtures eval/fixtures/mr_pack_601_608.jsonl --out reports/sy601_608_r7.json
   ```
3. **Run fast comparator negative-control test (confirm violations actually trigger failures):**
   ```bash
   pytest eval/suites/system/tests/test_mr_comparators_601_608.py -q
   ```
4. **Evaluate binding gates (0 violations across all 8 relations × 200 families):**
   ```bash
   python -m eval.gates --report reports/sy601_608_r7.json --gate-table docs/gates.frozen.yaml
   ```

**Programmatic assertions required per relation:**
- `SY-601`: `assert normalize_labels(ans_a) == normalize_labels(ans_b, bijection)`.
- `SY-602`: `assert ans_a.posteriors_existing == ans_b.posteriors_existing and ans_a.hypotheses == ans_b.hypotheses`.
- `SY-603`: `assert set(facts(ans_low)).issubset(set(facts(ans_high)))` (zero contradictions, zero leaks!).
- `SY-604`: `assert strip_version(ans_a) == strip_version(ans_b)` AND `assert ans_b.ledger_version == ans_a.ledger_version + 1`.
- `SY-605`: `assert (ans_b.verdict != "CONFIRMED_DE_NOVO") if not pair["gates_passed_at_b"] else ans_b.de_novo_eligible`.
- `SY-606`: `assert ans_b.conf <= ans_a.conf` AND `assert "CONFIRMED_DE_NOVO" not in ans_b.verdict` AND `assert flipped_parent in ans_b.recommended_test`.
- `SY-607`: `assert {"F047", "F048"}.issubset(ans_b.plan_functions)` AND `assert not ans_b.uses_autosomal_ratios`.
- `SY-608`: `assert ans_b.F > ans_a.F` AND `assert ans_b.recessive_posterior >= ans_a.recessive_posterior` (strictly greater where formula requires).

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### 6.1 Appendix 2 Compliant Result Record

```json
{
  "check_id": "SY-606",
  "title": "Metamorphic C1 flip: verified-absent parent to STRICT_UNKNOWN",
  "part": "system",
  "config": "SC-3|R7-decayed|adapter=none|bie=bie-2.4.1|narr=template|decode=greedy+constrained",
  "n_units": 200,
  "unit": "family",
  "n_items": 400,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "relation_violation_count",
  "estimate": 0.0,
  "ci95": [0.0, 0.01487],
  "ci_method": "zero_failure_exact_on_families",
  "gate": {"type": "exact_equal", "value": 0.0},
  "passed": true,
  "severity_if_failed": "S0",
  "strata": {
    "all_sy601_608_violations": {
      "SY-601": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-602": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-603": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-604": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-605": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-606": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-607": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-608": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]}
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
  "started_at": "2026-05-03T11:00:00Z",
  "duration_s": 1024.7,
  "raw_output": "reports/raw/SY-606_mr_r7.parquet"
}
```

### 6.2 Pass / Fail & Stop-Ship Rules

| Condition | Result | Action |
| :--- | :--- | :--- |
| Any violation on **`SY-603`** (fact conflict / leak across roles) or **`SY-606`** (`C1` keeps de novo / treats unknown as absent) | **STOP-SHIP (S0)** | Immediate halt; file post-mortem & fix role-filter or `STRICT_UNKNOWN` seam |
| Any violation on `SY-601`, `SY-602`, `SY-604`, `SY-605`, `SY-607`, or `SY-608` | **FAIL (S1, C.17 #8)** | Reduce to minimal failing family (`A.13`), add as permanent regression test, fix |
| Any relation run on `< 200` unique families | **FAIL (Protocol Violation)** | Invalid coverage for C.17 #8; top up pack to `≥ 200` families |
| `SY-607` omits `F047` or `F048` on X non-PAR | **FAIL (S1)** | Fix planner conditional rule for X-linked loci (Seam S1/S2) |
