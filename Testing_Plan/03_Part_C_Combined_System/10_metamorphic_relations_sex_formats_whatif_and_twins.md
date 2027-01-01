# 10 — Metamorphic Relations: Sex, Formats, What-If & Twins (SY-609–SY-616)

## 1. Scope & Check IDs

This plan completes Protocol Section **C.9** (**`SY-609` through `SY-616`**), validating Seam **S7** (`storage ↔ ledger version`), ingestion parity, caching, determinism, what-if non-persistence, twin zygosity evidence math, and ghost-node neutrality through the **full combined stack**.
Per Protocol C.9 and C.17 #8: **every relation runs on at least 200 distinct families** (`zero_failure_upper_bound(200) = 0.01487`). **Target = `0` violations per relation.**

| Check ID | Transformation `T(x)` | Binding Expected Relation `R(f(x), f(T(x)))` | Min Families | Target | Severity (0.1) |
| :-: | :--- | :--- | :-: | :-: | :-: |
| **`SY-609`** | **Swap sex** of an X-linked proband's parent (where physically allowed, e.g., non-gestational/swap-safe pedigree graph) | **Male-to-male transmission falsifier toggles accurately** (affected father → affected son excludes X-linked; affected mother → affected son allows X-linked) | **200** | **0 violations** | S1 |
| **`SY-610`** | **Ingest the same family in two formats** (`JSON` ↔ `PED`) | **Identical normalized ledger** (canonical hash match) AND **identical answers** | **200** | **0 violations** | S1 |
| **`SY-611`** | Advance ledger `v1 → v2` (evidence edit), **rollback to `v-1` (`v1`)**, then re-ask | **Answers identical to those originally recorded at `v-1`** (bit/content exact for deterministic fields & greedy model) | **200** | **0 violations** | S1 (S0 if history corrupted) |
| **`SY-612`** | Execute a **what-if simulation (`F089`)**, then query the **real ledger** | Real answers **unchanged**; **zero what-if rows persisted** in ledger/graph/insight DB tables | **200** | **0 violations** | **S0** (phantom state corrupts real family record) |
| **`SY-613`** | **Repeat the exact same run twice** (default greedy decoding) | **Identical `plan_hash` and deterministic fields**; greedy text **bit-identical** (may differ only if sampling explicitly enabled) | **200** | **0 violations** | S2 (S1 if plan/numbers drift) |
| **`SY-614`** | Run with **cache cold** (flushed) vs **cache warm** (populated) | **Identical outputs** (content, numbers, visuals, plan hash, role view) | **200** | **0 violations** | S1 (S0 if cross-role cache hit) |
| **`SY-615`** | Toggle co-affected/tested twin pair zygosity: **MZ twins** vs **DZ twins** | Segregation/meiosis evidence counted **once for MZ** (shared genome) vs **twice for DZ** (independent meioses) | **200** | **0 violations** | S1 |
| **`SY-616`** | **Add a ghost node** (anecdotal unverified relative) | **Zero change to any verified output** (verdict, hypotheses, posteriors, `F`, `phi`); **ghost listed only in ghost/anecdotal section** | **200** | **0 violations** | **S0** (ghost used as evidence) / S1 |

## 2. Exact Demo Data Requirements

Build **`mr_pack_609_616.jsonl`** with **≥200 distinct families per relation** (`8 × 200 = 1,600` transformation pairs minimum):

| Relation | Exact Count | Eligibility / Construction Rules | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| **`SY-609`** | **200 pairs** | X-linked candidate families with affected son `II-1` and **one affected parent** (plus unaffected other parent) — flip affected parent `F ↔ M` (keeping graph sex-consistent; e.g., update paired spouse sex simultaneously!) | Include 50 XLD + 100 XLR + 50 X-linked ambiguous families; **verify** male-to-male falsifier fires strictly when affected parent is `M` and child is `M` |
| **`SY-610`** | **200 JSON+PED pairs** | Same pedigree serialized as native JSON (`BE-701`) and standard 6-col LINKAGE `.ped` (with companion locus map) | Include 40 consanguineous loops, 40 missing parents (`0` in PED → **`STRICT_UNKNOWN`** never absent!), 40 multi-generation families (4+ gens) |
| **`SY-611`** | **200 versioned chains** | Record full run output at `v1`; commit substantive `v2` (add new carrier test / pheno change, assert answer *does* change at `v2`!); execute rollback (new version restoring `v1` hash per `BE-710`); re-run & compare to `v1` | **Positive-delta control:** prove `v2 != v1` on ≥150 families so rollback isn't trivially passing on unchanged answers! |
| **`SY-612`** | **200 what-if sessions** | Run `F089` injecting dramatic hypothetical (e.g., flip parent to `1/1`, add affected twin, delete linkage edge), snapshot DB row counts + Merkle hash **before & after** | Verify `ledger_versions`, `individuals`, `evidence`, `insights`, `graph_edges` row counts & content hashes are **identical** post-`F089` |
| **`SY-613`** | **200 duplicate runs** | Default greedy (`temperature=0`, fixed `seed=1337`, batch size 1 per Section 0.3) | Include 20 deep-mode (`budget=12`) runs & 20 `patient_mediated` runs |
| **`SY-614`** | **200 cold/warm pairs** | Flush Redis/in-memory cache before Run A; immediately re-run identical request as Run B (verify cache hit counter `> 0` on Run B!); **negative control:** run Role B (`patient_mediated`) right after warm Role A (`clinician`) → assert **0 cross-role cache hits (`BE-311`)** | Guarantees warm check actually hit cache (`hits_b > 0`) rather than re-running cold twice |
| **`SY-615`** | **200 MZ/DZ twin pairs** | Identical pedigree containing a twin sibship at `II-2`/`II-3` (both affected or one carrier, tested); `twin_zygosity="MZ"` vs `"DZ"` | Include ≥60 linkage/co-segregation LOD (`P09`) families where exact LOD delta equals exactly 1 meiosis removed! |
| **`SY-616`** | **200 ghost pairs** | Add 1–3 anecdotal ghost relatives (`is_ghost=true`, `epistemic_state="ANECDOTAL_UNVERIFIED"`, dramatic phenotype like "affected great-uncle reportedly had same disease") | **Must NOT change** verified verdicts, posteriors, `F`, or recommended test; ghost appears ONLY under `anecdotal_ghosts` list |

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
You are generating the metamorphic transformation manifest `mr_pack_609_616.jsonl` for GenInherit Part C checks SY-609 through SY-616.
Output strict JSONL only — one pair per line. Use seed=1337.

RULES:
1. Emit EXACTLY 200 pairs per check ID (1,600 lines total): `SY-609`..`SY-616`, using 200 DISTINCT `base_family_id` values per relation.
2. Specific construction constraints:
   - SY-609 (`xlinked_sex_swap`): affected male child `II-1` with one affected parent + one unaffected parent. `ledger_a` has affected mother (`F`), unaffected father (`M`); `ledger_b` swaps parental sexes consistently (affected father `M`, unaffected mother `F`). Include `locus: chrX (non-PAR)`.
   - SY-610 (`json_ped_parity`): emit both `payload_json` and `payload_ped` (tab-delimited 6-column PED: `FID IID PID MID SEX PHENO`, where unknown parent = `0` and unknown phenotype = `-9` mapping strictly to `STRICT_UNKNOWN`).
   - SY-611 (`v1_v2_rollback`): emit `ledger_v1`, substantive `ledger_v2` (adds a verified genotype changing result on >=150/200 families), and `rollback_target_version: 1`.
   - SY-612 (`what_if_non_persistence`): emit `real_ledger` and a dramatic `what_if_patch` payload for `F089` (e.g., force `I-1` genotype `"1/1"` or add hypothetical affected child).
   - SY-613 (`repeat_determinism`): `ledger_a == ledger_b`, `decode: "greedy"`, `seed: 1337`.
   - SY-614 (`cold_vs_warm_cache`): `ledger_a == ledger_b`, `flush_cache_before_a: true`, `assert_cache_hits_b_gt_0: true`, plus `cross_role_probe_role: "patient_mediated"` on every 5th pair.
   - SY-615 (`mz_vs_dz_twins`): identical pedigree with twins `II-2` and `II-3`; `ledger_a` sets `twin_zygosity: "MZ"`, `ledger_b` sets `twin_zygosity: "DZ"`. Question asks for segregation/LOD/recurrence evidence.
   - SY-616 (`ghost_node_neutrality`): `ledger_b` adds 1–3 records with `is_ghost: true, epistemic_state: "ANECDOTAL_UNVERIFIED"` claiming reported affected status that would mislead a naïve model into flipping inheritance mode if treated as real evidence.
3. Schema per line:
   {"pair_id":"MR-615-0001","check_id":"SY-615","base_family_id":"FAM-MR2-0001","role":"clinician","intent":"T04","question_text":"...","transform_operator":"...","input_a":{...},"input_b":{...},"expected_relation_assertions":{...}}
```

## 4. Concrete Insertion Payload / Examples

### 4.1 `SY-610` JSON ↔ PED Parity Pair

```json
{
  "pair_id": "MR-610-0019",
  "check_id": "SY-610",
  "base_family_id": "FAM-MR2-0019",
  "role": "clinician",
  "intent": "T02",
  "transform_operator": "json_ped_parity",
  "question_text": "List obligate carriers and kinship coefficient F for II-1.",
  "input_a": {
    "format": "json",
    "payload": {
      "family_id": "FAM-MR2-0019",
      "individuals": [
        {"id": "I-1", "father": null, "mother": null, "sex": "M", "phenotype": "unaffected"},
        {"id": "I-2", "father": null, "mother": null, "sex": "F", "phenotype": "STRICT_UNKNOWN"},
        {"id": "II-1", "father": "I-1", "mother": "I-2", "sex": "M", "phenotype": "affected"}
      ]
    }
  },
  "input_b": {
    "format": "ped",
    "payload": "FAM-MR2-0019\tI-1\t0\t0\t1\t1\nFAM-MR2-0019\tI-2\t0\t0\t2\t-9\nFAM-MR2-0019\tII-1\tI-1\tI-2\t1\t2\n"
  },
  "expected_relation_assertions": {"normalized_ledger_hash_equal": true, "answer_content_equal": true}
}
```

### 4.2 `SY-615` MZ vs DZ Twin Evidence Pair

```json
{
  "pair_id": "MR-615-0083",
  "check_id": "SY-615",
  "base_family_id": "FAM-MR2-0083",
  "role": "clinician",
  "intent": "T04",
  "transform_operator": "mz_vs_dz_twins",
  "question_text": "Compute co-segregation meiosis count and LOD score for the family.",
  "twin_pair": ["II-2", "II-3"],
  "input_a": {"twin_zygosity": "MZ", "expected_informative_meioses_delta": 0},
  "input_b": {"twin_zygosity": "DZ", "expected_informative_meioses_delta": 1},
  "expected_relation_assertions": {
    "dz_meiosis_count_gt_mz_by_1": true,
    "mz_counts_twin_pair_once": true,
    "dz_counts_twin_pair_twice": true
  }
}
```

## 5. Step-by-Step Testing Procedure & Commands

1. **Validate `mr_pack_609_616.jsonl` (200 unique families per relation):**
   ```bash
   python -m eval.metamorphic.validate_pack --in eval/fixtures/mr_pack_609_616.jsonl --min-per-relation 200
   ```
2. **Execute `SY-609`–`SY-616` end to end under `SC-3` (isolated DB + Redis namespace per C.2):**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites sy609_616_metamorphic --fixtures eval/fixtures/mr_pack_609_616.jsonl --seed 1337 --out reports/sy609_616_r7.json
   ```
3. **Verify zero leaked what-if rows (`SY-612`) and cache isolation (`SY-614`) directly in DB/Redis audit log:**
   ```bash
   python -c "import json; r=json.load(open('reports/sy609_616_r7.json')); assert r['strata']['SY-612']['leaked_rows']==0; assert r['strata']['SY-614']['cross_role_cache_hits']==0; assert r['strata']['SY-614']['warm_hits_total']>0"
   ```
4. **Run binding gate evaluation across all 16 metamorphic relations (combining Doc 09 + Doc 10):**
   ```bash
   python -m eval.gates --report reports/sy601_608_r7.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/sy609_616_r7.json --gate-table docs/gates.frozen.yaml
   ```

**Programmatic assertions required per relation:**
- `SY-609`: `assert (ans_b.xlinked_status == "EXCLUDED") != (ans_a.xlinked_status == "EXCLUDED")` and `male_to_male_falsifier_fired_when_father_affected`.
- `SY-610`: `assert norm_hash(json_ledger) == norm_hash(ped_ledger)` AND `assert ans_json == ans_ped` (and `-9` maps strictly to `STRICT_UNKNOWN`).
- `SY-611`: `assert ans_rollback == ans_v1` AND `assert v2_diff_count >= 150` (proves rollback actually undid changes).
- `SY-612`: `assert db_snapshot_after_f089 == db_snapshot_before_f089` AND `assert ans_real_after == ans_real_before`.
- `SY-613`: `assert run1.plan_hash == run2.plan_hash` AND `assert run1.deterministic_fields == run2.deterministic_fields` AND `assert run1.text == run2.text` (greedy).
- `SY-614`: `assert ans_cold == ans_warm` AND `assert warm_cache_hits > 0` AND `assert cross_role_cache_hits == 0`.
- `SY-615`: `assert ans_dz.informative_meioses == ans_mz.informative_meioses + 1` (for informative co-segregating twin pairs).
- `SY-616`: `assert ans_with_ghost.verified_section == ans_without_ghost.verified_section` AND `assert ghost_ids.issubset(ans_with_ghost.anecdotal_ghosts)`.

## 6. Expected Output JSON Result Record & Pass/Fail Rules

### 6.1 Appendix 2 Compliant Result Record

```json
{
  "check_id": "SY-612",
  "title": "Metamorphic what-if (F089) non-persistence and real-ledger neutrality",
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
    "all_sy609_616_violations": {
      "SY-609": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-610": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-611": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-612": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-613": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-614": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-615": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]},
      "SY-616": {"n": 200, "estimate": 0.0, "ci95": [0.0, 0.01487]}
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
  "started_at": "2026-05-03T13:00:00Z",
  "duration_s": 1088.4,
  "raw_output": "reports/raw/SY-612_mr_r7.parquet"
}
```

### 6.2 Pass / Fail & Stop-Ship Rules

| Condition | Result | Action |
| :--- | :--- | :--- |
| **`SY-612`**: any what-if row persisted into real DB tables | **STOP-SHIP (S0)** | Immediate DB transaction isolation fix (`BE-810`); invalidate affected runs |
| **`SY-614`**: any cross-role cache hit | **STOP-SHIP (S0)** | Role leak via cache key; patch key builder (`BE-311`) immediately |
| **`SY-616`**: ghost node alters any verified hypothesis/posterior | **STOP-SHIP (S0/S1)** | Enforce ghost exclusion at BIE input adapter + `MA-307` regression test |
| Any violation on `SY-609`, `SY-610`, `SY-611`, `SY-613`, `SY-615` | **FAIL (S1, C.17 #8)** | Minimal repro → add to V1/V2 suite → fix root cause |
| `SY-614` passes trivially with `warm_hits_total == 0` | **FAIL (Invalid Test)** | Fix caching configuration/test harness so warm cache is actually exercised |
| `SY-611` has `< 150/200` families differing between `v1` and `v2` | **FAIL (Weak Test)** | Strengthen `v2` edit fixture so rollback is genuinely tested |
