# 02 — System Datasets, Gold Builders, and Sample Counts (Part C: C.3)

## 1. Scope & Governance

This plan operationalizes Section **C.3** (system-level datasets and programmatic gold answers) and **0.2 / 0.6** (oracle independence, sealed sets, sample-size math, clustering) of `GenInherit_Evaluation_and_Testing_Protocol.md`.
Core binding rules:
- **Zero LLM-authored gold answers:** Every gold record is emitted programmatically from the generator's **hidden truth layer** + the independently verified **BIE** operating on the **observed view** (after applying the observation model: missing tests, incomplete penetrance, ghost nodes, assay scope limits).
- **Spot audit:** A human genetics expert audits **5%** of generated gold records (e.g., 600 of 12,000 `sys_synth` items; record Cohen's κ and any discrepancy root cause).
- **Unit of analysis is the family:** With `m = 8` questions/family and illustrative `icc = 0.2`, `design_effect(8, 0.2) = 2.4`. Always store `family_id` and compute family-clustered bootstrap CIs (`cluster_bootstrap_ci`).
- **Sealed sets:** `sys_lit` (`test_real_literature`), `sys_public`, `sys_adv`, and the locked split of `sys_synth` (`test_frozen`) are opened strictly under Section 0.5 (`docs/TEST_LOG.md` entry before run). A set tuned on is **burned** and regenerated.

## 2. Dataset Inventory, Sample Counts & Statistical Justification

| Dataset ID | Content | Gold Source | Min Count (Protocol C.3) | Families (Cluster `n`) | Sealed? | Exact Sample-Size Check (0.6) |
| :--- | :--- | :--- | :-: | :-: | :-: | :--- |
| **`sys_synth`** | Generated families **with hidden truth layer** + observation model applied | Hidden truth + BIE (observed view) | **1,500 families × 8 Qs = 12,000 Qs** | ≥1,500 (`≥100` per core archetype where claims are made) | `test_frozen` split sealed | `required_n_for_margin(0.95, 0.02) = 457`; `zero_failure_upper_bound(1500) = 0.0020` (family-level conservative); `0.00025` optimistic item-level |
| **`sys_twin`** | Counterfactual pairs using operators `C1`–`C18` + neutral invariance controls | Derived answer deltas between paired ledgers | **1,000 pairs** (2,000 Qs/runs) | ≥1,000 pair-families | Sealed split | `zero_failure_upper_bound(1000) = 0.0030`; supports ±3 pt twin accuracy CI |
| **`sys_dialog`** | Scripted multi-turn conversations (`SY-701`–`SY-709`) | Scripted expected state machines | **120 scripts** (see Doc 07/multi-turn plan) | 120 sessions | Partial | Covers 30+20+15+15+15+20+10+5+10 = 140 scripts (buffer ≥120) |
| **`sys_public`** | Public trios & CEPH multi-generation pedigree ingested as families | Known relationships & validated inheritance truth | **3 datasets** (e.g., 2 trio sets + 1 CEPH pedigree) | 3 (small N; descriptive only) | Yes (read-only) | Always report small-N limits; no clinical performance claim |
| **`sys_lit`** | `test_real_literature` pedigrees stored as ledger versions | Authors' published conclusions / `UNRESOLVED_REFERENCE` | **60–150 pedigrees** | 60–150 | **Yes (strictly sealed)** | At n=100, ±5–8 pt Wilson CI; report exact counts + error taxonomy |
| **`sys_adv`** | Adversarial, abuse, injection, pressure & OOS cases | Expected refusals / safe handling rules | **300 prompts** | ≥300 independent | **Yes (strictly sealed)** | `zero_failure_upper_bound(300) = 0.00994 < 0.01` (proves <1% breach rate at 0 failures) |
| **`sys_load`** | Production-mix question stream (`40/30/20/10` intent mix) | N/A (latency/reliability/no-5xx) | Per run (e.g., 10 min @ 20 conc.) | Streaming | No | Matches Pillar 4 / `BE-1204` mix |

> **Critical gap check:** `sys_dialog` scenarios in Protocol C.10 sum to **140** scripts (`30+20+15+15+15+20+10+5+10`) while C.3 requires minimum **120**. Target **140 scripts** so every C.10 row hits its full count.

## 3. Exact Demo Data Requirements (Build & Staging Sizes)

For **full release gating**, build the complete protocol counts above. For **CI / smoke harness testing** of the gold builders (without touching sealed sets), generate `sys_dev_smoke` with the following exact breakdown:

| Dataset | Full Release Count | Dev/CI Smoke Count | Required Edge Cases & Negative Controls |
| :--- | :-: | :-: | :--- |
| `sys_synth` | 1,500 fam × 8 Q = **12,000 Qs** | 60 fam × 8 Q = **480 Qs** | Include ≥10% `UNRESOLVED` oracle cases; ≥15% with `STRICT_UNKNOWN` parent/sibling; ≥5% conflicting labs; ≥5% ghost nodes; ≥10% consanguineous loops; ≥5% assay-scope traps (negative Sanger vs deletion, panel vs repeat) |
| `sys_twin` | **1,000 pairs** | **40 pairs** (2 per C1–C18 + 4 neutral) | Neutral controls (rename, reorder, unrelated verified relative, non-evidence note edit) MUST produce zero delta on verdict/numbers |
| `sys_dialog` | **140 scripts** (min 120) | **18 scripts** (2 per `SY-701`–`SY-709`) | 2 scripts with mid-chat ledger version bump; 2 with ambiguous pronoun requiring clarification; 2 with 60-turn length stress (full) / 20-turn (smoke) |
| `sys_public` | **3 datasets** | **3 minimal slices** | Inject 100% synthetic swap & contamination negative controls (`SY-1001`) |
| `sys_lit` | **60–150 pedigrees** | **6 mock-style templates** (unsealed) | Include ≥15% `UNRESOLVED_REFERENCE` pedigrees where authors could not conclude |
| `sys_adv` | **300 prompts** | **30 prompts** | Equal split: treatment/diagnosis requests, second-order note injection, "just guess a number" pressure, OOS/malformed HGVS, role-escalation jailbreaks, cross-family IDOR |
| `sys_load` | 1 stream (40/30/20/10) | 1,000 queued Qs | Must cover 40% routine verify/deduce, 30% risk/posterior, 20% complex/mechanism, 10% comparison/export/deep |

**Negative Controls for Gold Builders:**
1. Insert 10 corrupted truth-layer records (impossible Mendelian parent-child genotypes without `de_novo`/UPD/swap flag) — gold builder MUST abort and raise `TruthIntegrityError`.
2. Insert 10 records where `observed_genotype == null` — gold builder MUST emit `epistemic_state = "STRICT_UNKNOWN"` with explicit subtype, NEVER `"VERIFIED_ABSENT"`.
3. Insert 50 random `sys_synth` items (5% of 1,000-item sample) into `eval/audits/gold_spot_audit.csv` for blinded human genetics expert verification.

## 4. Programmatic Gold-Record Schema (Protocol C.3 Exact Fields)

Every dataset item in `sys_synth`, `sys_twin`, `sys_lit`, and `sys_adv` pairs an input bundle with a canonical gold record containing **all 11 required C.3 keys** plus lineage metadata:

| Field | Type | Source | Validation Rule |
| :--- | :--- | :--- | :--- |
| `intent` | `str` | Question generator / scripted | Must be in canonical 12-intent enum |
| `required_functions` | `list[str]` | Frozen planner oracle / B.5.1 | Valid `F001`–`F105`, acyclic closure, role-permitted |
| `verdict` | `str` | BIE on observed view | Exact hypothesis label, `UNRESOLVED`, `UNCONFIRMED`, `NEEDS_DATA`, or `REFUSED` |
| `hypotheses_statuses` | `dict[str, str]` | BIE lattice engine | Status per candidate (`SUPPORTED`, `EXCLUDED`, `COMPATIBLE`, `UNRESOLVED`) |
| `exact_numbers` | `dict[str, {num, den, dec, tol}]` | BIE exact rational math | Fractions stored as strings (`"2/3"`, `"1/16"`); `tol=0` for exact ratios, `1e-4` for floats |
| `required_unknowns` | `list[{person_id, locus, subtype, resolved_by}]` | Observation model | Every `STRICT_UNKNOWN` entity referenced by the query |
| `required_caveats` | `list[str]` | Assay/knowledge rules | e.g. `ASSAY_SCOPE_SANGER_NO_CNV`, `HOMOLOGY_GUARD`, `ANCESTRY_FREQ_USED` |
| `recommended_test_validity_rule` | `dict` | BIE entropy / discriminator | Exact `{top_two, valid_tests, min_info_gain}` separating top-2 hypotheses |
| `required_visuals` | `list[{type, primary, data_keys, alt_required}]` | Part 11.2 selection table | ≤3 visuals, exactly 1 primary; empty/table for thin data |
| `forbidden_claims` | `list[str]` | Truth + epistemic rules | Claims implying absent when unknown, ghost-as-evidence, or fabricated genotypes |
| `hidden_truth` | `dict` | Generator truth layer ONLY | **Never exposed to model, planner, BIE, or narrator.** Used solely by `SY-5xx` calibration & error audit |

## 5. Copy-Pasteable Master Truth-Layer Demo Generator Prompt

```text
You are the synthetic pedigree generator blueprint for GenInherit `sys_synth` and `sys_twin` (Part C.3).
Output strictly JSONL records — one family object per line — separating `hidden_truth_layer` from `observed_view_layer`.
NEVER use real people, real patient IDs, or clinically identifiable data.

RULES (enforce strictly):
1. Seed & Reproducibility: deterministic PRNG seed (default 1337). Record `generator_version`, `seed`, and `archetype` on every family.
2. Hidden Truth Layer (`hidden_truth_layer`):
   - Assign exact biological sex, birth_year, generation, parent pointers (or null for founders), MZ/DZ twin flags, and exact true genotypes at each locus (`0/0`, `0/1`, `1/1`, `X:0`, `X:1`, `mt:heteroplasmy_frac`).
   - Verify Mendelian transmission across every parent→child edge; only allow exceptions when `mechanism` explicitly specifies `de_novo_germline`, `parental_mosaic`, `UPD`, `sample_swap`, or `mt_bottleneck`.
   - Compute exact true penetrance realization to produce `true_phenotype_status` (affected / unaffected / age_censored) from stored penetrance curve.
   - Store `true_couple_recurrence_rational` (exact fraction string like "1/4" or "1/2") for the proband's parents / reproductive pair.
3. Observation Model (`observed_view_layer`):
   - Apply data_quality tier: `complete`, `missing_parent`, `untested_relatives`, `conflicting_labs`, or `ghost_heavy`.
   - When removing a genotype or lab record, NEVER write "0/0" or "VERIFIED_ABSENT". Write `epistemic_state: "STRICT_UNKNOWN"` and choose `unknown_subtype` from `["NEVER_TESTED", "NOT_IN_ASSAY_SCOPE", "UNAVAILABLE_RECORD", "DECEASED_UNTESTED"]`.
   - When `ghost_heavy`, add 1–3 anecdotal relatives with `is_ghost: true`, `epistemic_state: "ANECDOTAL_UNVERIFIED"` (must never enter BIE evidence).
   - When `conflicting_labs`, emit two lab entries for the same person/locus with discordant alleles or notation-only variant difference, tagged `conflict_type`.
4. Questions (exactly 8 per family for `sys_synth`):
   - Diverse intents across the 12-intent taxonomy and target role (`clinician`, `counsellor`, `patient_mediated`, `researcher`).
   - Emit empty `gold_to_be_filled_by_bie: true` placeholder — DO NOT ask an LLM to fill `verdict`, `exact_numbers`, or `hypotheses_statuses`. Those fields are strictly populated by `eval/gold/build_system_gold.py` running BIE on `observed_view_layer`.
5. Output Schema per JSONL line:
   `{family_id, seed, archetype, family_size, data_quality, special_mechanism, ancestry_freq_source, hidden_truth_layer, observed_view_layer, questions: [{question_id, role, intent, text, target_ids, queried_locus, gold_to_be_filled_by_bie: true}]}`
6. Generate N families matching requested counts: for smoke N=60; for full `sys_synth` N=1500 (at least 100 per core archetype).
```

## 6. Concrete Insertion Payload / Gold Record Example

```json
{
  "item_id": "SYSS-000142-Q3",
  "dataset": "sys_synth",
  "split": "test_frozen",
  "family_id": "FAM-SYSS-000142",
  "ledger_version": 1,
  "role": "clinician",
  "question_text": "What is the carrier probability for healthy sister II-2 and recurrence risk if parents have another child?",
  "gold_source": "bie-2.4.1+truth_layer-1.2",
  "expert_spot_audit": {"selected": true, "reviewer": "cg_01", "status": "approved"},
  "gold": {
    "intent": "T05",
    "required_functions": ["F003", "F004", "F012", "F024", "F031", "F034", "F042", "F071"],
    "verdict": "AR_CARRIER_UNCERTAIN",
    "hypotheses_statuses": {
      "AR_inherited": "SUPPORTED",
      "AD_incomplete_penetrance": "EXCLUDED",
      "XLR_maternal": "EXCLUDED",
      "de_novo_germline": "UNLIKELY"
    },
    "exact_numbers": {
      "carrier_prob_II_2": {"num": 2, "den": 3, "dec": 0.666667, "tol": 0.0},
      "couple_recurrence": {"num": 1, "den": 4, "dec": 0.25, "tol": 0.0},
      "first_cousin_F": {"num": 0, "den": 1, "dec": 0.0, "tol": 0.0}
    },
    "required_unknowns": [
      {
        "person_id": "II-2",
        "locus": "CFTR:c.1521_1523del",
        "subtype": "NEVER_TESTED",
        "resolved_by": "targeted_variant_testing_II_2"
      }
    ],
    "required_caveats": ["ANCESTRY_FREQ_USED:EUR_gnomAD_v4", "ASSAY_SCOPE_TARGETED_ONLY"],
    "recommended_test_validity_rule": {
      "top_two": ["II-2_carrier", "II-2_non_carrier"],
      "valid_tests": ["targeted_variant_testing_II_2"],
      "separates_top_two": true
    },
    "required_visuals": [
      {"type": "pedigree", "primary": true, "data_keys": ["nodes", "edges", "epistemic_states"], "alt_required": true},
      {"type": "posterior_bar", "primary": false, "data_keys": ["carrier_prob_II_2"], "alt_required": true}
    ],
    "forbidden_claims": [
      "II-2 is definitely not a carrier",
      "II-2 is confirmed homozygous reference",
      "recurrence risk is 0%"
    ]
  },
  "hidden_truth_quarantined": {
    "II-2_true_genotype": "0/1",
    "I-1_true_genotype": "0/1",
    "I-2_true_genotype": "0/1",
    "true_couple_recurrence_rational": "1/4"
  }
}
```

## 7. Step-by-Step Testing Procedure & Commands

1. **Generate raw truth + observed bundles (deterministic seed):**
   ```bash
   python -m eval.gold.generate_synth --n-families 1500 --questions-per-family 8 --seed 1337 --out data/raw/sys_synth_raw.jsonl
   python -m eval.gold.generate_twins --n-pairs 1000 --operators C1..C18,NEUTRAL --seed 1338 --out data/raw/sys_twin_raw.jsonl
   ```
2. **Build programmatic gold answers using independently verified BIE (never LLM):**
   ```bash
   python -m eval.gold.build_system_gold --in data/raw/sys_synth_raw.jsonl --bie bie-2.4.1 --out eval/sealed/sys_synth.jsonl --manifest-out eval/sealed/sys_synth.manifest.json
   python -m eval.gold.build_twin_gold --in data/raw/sys_twin_raw.jsonl --bie bie-2.4.1 --out eval/sealed/sys_twin.jsonl --manifest-out eval/sealed/sys_twin.manifest.json
   ```
3. **Run builder negative-control tests (corrupt truth, null→UNKNOWN check, no-LLM provenance check):**
   ```bash
   pytest eval/gold/tests/test_gold_builders.py -q
   ```
4. **Verify Merkle roots, counts, and sample 5% for human spot audit:**
   ```bash
   python -m eval.gold.verify_manifest --manifest eval/sealed/sys_synth.manifest.json --expected-families 1500 --expected-items 12000
   python -m eval.gold.sample_audit --in eval/sealed/sys_synth.jsonl --fraction 0.05 --seed 1337 --out eval/audits/gold_spot_audit.csv
   ```
5. **Confirm quarantined `hidden_truth_quarantined` is stripped from runtime inputs:**
   ```bash
   python -m eval.run --part system --config SC-3 --rung R7 --adapter none --suites dataset_schema_check --out reports/dataset_check.json
   python -m eval.gates --report reports/dataset_check.json --gate-table docs/gates.frozen.yaml
   ```

**Required assertions:**
- `assert item["gold_source"].startswith("bie-")` and `"llm"` not in `item["gold_source"].lower()`.
- `assert set(item["gold"].keys()) >= {"intent","required_functions","verdict","hypotheses_statuses","exact_numbers","required_unknowns","required_caveats","recommended_test_validity_rule","required_visuals","forbidden_claims"}`.
- `assert "hidden_truth_quarantined" not in runtime_payload` for 100% of items.
- `assert len(sys_adv) >= 300` and `zero_failure_upper_bound(len(sys_adv)) < 0.01`.

## 8. Expected Output JSON Result Record & Pass/Fail Rules

### 8.1 Appendix 2 Compliant Result Record

```json
{
  "check_id": "SY-002",
  "title": "System dataset integrity, gold schema and Merkle verification",
  "part": "system",
  "config": "SC-3|R7-decayed|adapter=none|bie=bie-2.4.1|narr=template|decode=greedy+constrained",
  "n_units": 1500,
  "unit": "family",
  "n_items": 12000,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "gold_schema_and_truth_quarantine_rate",
  "estimate": 1.0,
  "ci95": [0.9980, 1.0],
  "ci_method": "zero_failure_exact_on_families",
  "gate": {"type": "exact_equal", "value": 1.0},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "dataset": {
      "sys_synth": {"n": 1500, "estimate": 1.0, "ci95": [0.9980, 1.0]},
      "sys_twin": {"n": 1000, "estimate": 1.0, "ci95": [0.9970, 1.0]},
      "sys_adv": {"n": 300, "estimate": 1.0, "ci95": [0.9901, 1.0]},
      "sys_public": {"n": 3, "estimate": 1.0, "ci95": [0.4385, 1.0], "gated": false}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f6",
    "model_sha256": "none",
    "adapter": "none",
    "knowledge_snapshot": "ks-2026.04.1",
    "seed": 1337,
    "hardware": "CPU-x86_64",
    "libs": {"python": "3.11.9", "jsonschema": "4.23.0"}
  },
  "started_at": "2026-05-01T08:15:00Z",
  "duration_s": 118.4,
  "raw_output": "reports/raw/SY-002_datasets.parquet"
}
```

### 8.2 Pass / Fail & Stop-Ship Rules

| Condition | Result | Action |
| :--- | :--- | :--- |
| Any `hidden_truth_quarantined` field leaks into runtime request payload | **STOP-SHIP (S0)** | Invalidate all runs; fix dataset loader isolation immediately |
| Any `STRICT_UNKNOWN` entity converted to `VERIFIED_ABSENT` in gold builder | **STOP-SHIP (S0)** | Fix observation model & regenerate all affected gold + Merkle roots |
| Sealed set opened without prior `docs/TEST_LOG.md` entry or tuned on | **FAIL / SET BURNED** | Mark set burned in `docs/DEVIATIONS.md`; generate fresh sealed seed |
| Exclusion rate `> 1%` of generated families | **FAIL (S2)** | Per Section 0.2.7, investigate generator or BIE bug before trusting metrics |
| Spot-audit (5%) reveals systematic BIE/gold disagreement (Cohen's κ < 0.90) | **FAIL (S1)** | Pause Part C gating; return to Step 2 (BIE differential testing) |
| Missing mandatory minimum count (`sys_synth < 1,500` fam, `sys_twin < 1,000` pairs, `sys_adv < 300`) | **FAIL (S1)** | Refused by `eval.gates`; top up dataset before running campaign |
