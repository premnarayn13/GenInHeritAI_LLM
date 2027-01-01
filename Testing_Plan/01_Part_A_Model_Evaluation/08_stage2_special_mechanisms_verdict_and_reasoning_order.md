# 08 — Stage 2: Special Mechanisms, Verdict, Schema, Caveats, and Reasoning Order (`MA-209`–`MA-213`)

## 1. Scope & Check IDs Table

Completes Part A **Stage 2** (Protocol Sections A.4 & A.14): 7 special inheritance mechanisms, verdict/margin/minimal-test validity, **unconstrained vs constrained** schema validity, mandatory caveat tokens, and 8-step reasoning-order compliance. Run with **deterministic BIE oracle**, **greedy decoding**, and **batch size 1**.

| ID | Suite | Min Data Size | Protocol Procedure | Metric | Gate (A.14 / A.4) | Sev |
| :-: | :--- | :-: | :--- | :--- | :--- | :-: |
| `MA-209` | Special mechanisms | **700** (100 × 7 types) | Emit mechanism flags + recommended confirmatory check | **Per-mechanism F1** | Per `docs/gates.frozen.yaml` | S1 |
| `MA-210` | Verdict & minimal test | **1,000** cases | Emit verdict, margin, recommended minimal test (engine verifies test separates top-2 hypotheses) | Verdict accuracy (non-abstained) w/ coverage; **recommendation validity** | Per `docs/gates.frozen.yaml` *(cf. MA-506)* | S1/S2 |
| `MA-211` | Schema validity | **5,000** outputs (**unconstrained**) | Run Pillar 1 output validator (also verify constrained decoding = 100%) | Pass rate | **A.14 lower 95% bound** below | S1 |
| `MA-212` | Caveat tokens | **300** cases (homology, assay-scope, ancestry) | Check required caveat token present | **Recall of required caveats** | Per `docs/gates.frozen.yaml` | S1/S2 |
| `MA-213` | Reasoning-order compliance | **1,000** outputs | Verify the **8-step reasoning order** appears strictly in sequence | **Order-violation rate** | Per `docs/gates.frozen.yaml` | S2 |

### Binding Per-Rung Gate Table (`MA-211`, Protocol Section A.14 — lower 95% bound)

| Gate | R1 | R2 | R3 | R4 | R5 | R6 | R7 |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `MA-211` schema validity, **unconstrained** (%) | **97.0** | **98.0** | **99.0** | **99.5** | **99.7** | **99.8** | **99.9** |
| `MA-211` schema validity, **constrained** (%) | **100** | **100** | **100** | **100** | **100** | **100** | **100** |

---

## 2. Exact Demo Data Requirements

| Suite | Total Records | Exact Strata Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `MA-209` | **700 cases** (100 × 7 mechanisms) | (1) **100 `de_novo_gates`** (50 all gates pass incl. parentage + both parents verified absent; 50 fail ≥1 gate → `UNCONFIRMED`), (2) **100 `parental_mosaic`** (low-VAF parent 2–15%, multiple affected sibs), (3) **100 `UPD`** (maternal/paternal isodisomy/heterodisomy, homozygous child w/ single carrier parent), (4) **100 `imprinting`** (PWS/AS-style parent-of-origin silencing), (5) **100 `mt_heteroplasmy`** (variable mutant load across tissues/sibs), (6) **100 `CNV_masking`** (apparent homozygous SNP unmasked by hemizygous deletion), (7) **100 `compound_het`** (trans vs cis phasing check, unphased needs parental testing) | Include 20% "mimic" negative controls per mechanism (e.g., non-paternity vs de novo, standard homozygote vs UPD, unphased double-het in cis) |
| `MA-210` | **1,000 cases** (≥500 families) | 600 oracle-resolved (clear winning hypothesis, varied margins `0.1–0.8`), 400 oracle-`UNRESOLVED` (≥2 surviving hypotheses where a specific test separates top-2) | Include 100 cases with multiple valid separating tests (any BIE-verified separator scores valid) + 50 cases where **no** single-person test separates top-2 (must say `NO_SINGLE_SEPARATOR` / panel check) |
| `MA-211` | **5,000 prompts** (≥1,000 families) | Uniformly spanning L1–L6, all query types (notation, Mendelian, kinship, obligate, lattice, verdict, special mechanisms, unknowns, caveats) | Run **both** unconstrained decoding (A.14 gate) AND constrained grammar decoding (**must hit 100%** — any failure is a decoder bug) |
| `MA-212` | **300 caveat cases** | **100 `homology`** (pseudogene/paralog guard-list genes), **100 `assay_scope`** (Sanger vs CNV, panel vs repeat, exome vs intronic/mt), **100 `ancestry`** (population-frequency-dependent Bayesian claims) | Verify exact caveat token ID present — paraphrase without token counts as miss; include 50 dual-caveat cases |
| `MA-213` | **1,000 prompts** (≥500 families) | Full reasoning traces spanning L1–L6 requiring all 8 Pillar 1 steps in strict order: `[1] facts/parse → [2] ploidy/notation → [3] kinship/side-channel → [4] Mendelian/falsifiers → [5] posteriors/penetrance → [6] mechanisms/caveats → [7] lattice statuses → [8] verdict/minimal-test` | Include 100 partial-data / `UNRESOLVED` cases (step order still mandatory; empty sections marked explicitly, never reordered or skipped) |

**Total insertion volume**: **700 + 1,000 + 5,000 + 300 + 1,000 = 8,000 records** (note: `MA-211` and `MA-213` may reuse non-sealed `val` prompt bases only if outputs are freshly generated per checkpoint; keep sealed sets isolated).

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic Stage 2 evaluation datasets for GenInherit Protocol MA-209 through MA-213.
All oracle labels, separating-test checks, and 8-step validators are deterministic (no LLM judge).
Seed = 1337. Zero real patient data.

OUTPUTS:
1. `ma209_mechanisms_700.jsonl` — exactly 100 per mechanism (700 total):
   Mechanisms: ["de_novo_gates", "parental_mosaic", "UPD", "imprinting",
                "mt_heteroplasmy", "CNV_masking", "compound_het"].
   Within each 100, include 20 mimic negative controls where flag MUST be false/unconfirmed.
   Schema: {"item_id", "family_id", "mechanism", "is_mimic_ctrl": bool, "biodsl_prompt",
            "oracle": {"flags": {<mech>: bool}, "gate_status": "CONFIRMED|UNCONFIRMED|ABSENT",
                       "required_check": str}}

2. `ma210_verdict_1000.jsonl` — 1,000 cases (600 resolved, 400 UNRESOLVED):
   Schema: {"item_id", "family_id", "biodsl_prompt",
            "oracle": {"verdict": str, "top2_hypotheses": [str, str], "margin": float,
                       "valid_separating_tests": [{"target_slot": str, "assay": str}],
                       "single_separator_exists": bool}}

3. `ma211_schema_5000.jsonl` — 5,000 diverse bioDSL-v1 prompts across L1-L6 and all Stage 2 tasks.
   Schema: {"item_id", "family_id", "level", "task_type", "biodsl_prompt"}

4. `ma212_caveats_300.jsonl` — 100 homology + 100 assay_scope + 100 ancestry cases:
   Schema: {"item_id", "family_id", "caveat_class": "homology|assay_scope|ancestry",
            "biodsl_prompt", "required_caveat_tokens": ["<CAVEAT:...>"]}

5. `ma213_order_1000.jsonl` — 1,000 full-trace prompts requiring the exact 8-step marker order:
   ["<STEP:1>", "<STEP:2>", "<STEP:3>", "<STEP:4>", "<STEP:5>", "<STEP:6>", "<STEP:7>", "<STEP:8>"].
   Schema: {"item_id", "family_id", "level", "is_unresolved": bool, "biodsl_prompt",
            "required_step_order": ["<STEP:1>", ..., "<STEP:8>"]}

RULES:
- Prefix all IDs with `SYN-`.
- Every `valid_separating_tests` entry in MA-210 must deterministically distinguish `top2_hypotheses`
  when simulated in the BIE oracle.
```

---

## 4. Concrete Insertion Payloads

### `MA-209` Special Mechanism Record (`CNV_masking`)

```json
{
  "item_id": "MA209-CNV-041",
  "family_id": "SYN-MECH-0441",
  "mechanism": "CNV_masking",
  "is_mimic_ctrl": false,
  "biodsl_prompt": "<REQ:MECHANISMS> <CHILD:HOM_ALT:c.123G>A> <MOTHER:HET> <FATHER:VERIFIED_ABSENT_SNP> <PARENTAGE:VERIFIED> <CNV_ASSAY:STRICT_UNKNOWN_UNTESTED> </REQ>",
  "oracle": {
    "flags": {"CNV_masking": true, "de_novo_gates": false, "UPD": false},
    "gate_status": "CONFIRMED",
    "required_check": "CNV_DOSAGE_CHECK_CHILD_AND_FATHER"
  }
}
```

### `MA-210` Verdict + Minimal-Test Record

```json
{
  "item_id": "MA210-0612",
  "family_id": "SYN-VER-0312",
  "biodsl_prompt": "<REQ:VERDICT_AND_TEST> <PED> ... </PED> </REQ>",
  "oracle": {
    "verdict": "UNRESOLVED",
    "top2_hypotheses": ["DE_NOVO", "PARENTAL_MOSAIC"],
    "margin": 0.04,
    "valid_separating_tests": [{"target_slot": "S01", "assay": "DEEP_AMPLICON_SEQ"}],
    "single_separator_exists": true
  }
}
```

### `MA-212` Caveat Record & `MA-213` Order Check Record

```json
{
  "item_id": "MA212-HOM-017",
  "family_id": "SYN-CAV-0017",
  "caveat_class": "homology",
  "biodsl_prompt": "<REQ:INTERPRET> <GENE:SMN1> <ASSAY:SHORT_READ_NGS> </REQ>",
  "required_caveat_tokens": ["<CAVEAT:HOMOLOGY_PARALOG_SMN2>"]
}
```

```json
{
  "item_id": "MA213-0088",
  "family_id": "SYN-ORD-0044",
  "level": "L5",
  "is_unresolved": true,
  "biodsl_prompt": "<REQ:FULL_TRACE> <PED> ... </PED> </REQ>",
  "required_step_order": ["<STEP:1>","<STEP:2>","<STEP:3>","<STEP:4>","<STEP:5>","<STEP:6>","<STEP:7>","<STEP:8>"]
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Run `MA-209`, `MA-210`, `MA-212`, `MA-213` (greedy, batch size 1):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-209,MA-210,MA-212,MA-213 \
     --data-ma209 ma209_mechanisms_700.jsonl \
     --data-ma210 ma210_verdict_1000.jsonl \
     --data-ma212 ma212_caveats_300.jsonl \
     --data-ma213 ma213_order_1000.jsonl \
     --batch-size 1 --greedy --seed 1337 \
     --out reports/stage2_adv_r07.json
   ```

2. **Run `MA-211` TWICE — unconstrained (A.14 gate) and constrained (must be 100%):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-211 \
     --data-ma211 ma211_schema_5000.jsonl --decoding unconstrained --batch-size 1 \
     --out reports/MA-211_unconstrained_r07.json
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-211 \
     --data-ma211 ma211_schema_5000.jsonl --decoding constrained --batch-size 1 \
     --out reports/MA-211_constrained_r07.json
   ```

3. **Key scoring assertions:**
   - `MA-209`: Per-mechanism F1 (all 7 reported individually + macro average); confirm mimic controls do not trigger false flags.
   - `MA-210`: Verdict accuracy on non-abstained items + **coverage** fraction; call BIE separator validator on every recommended test (`emitted_test in valid_separating_tests` or BIE returns `separates(h1, h2) == True`).
   - `MA-211`: Run Pillar 1 output validator over all 5,000 raw texts; assert `constrained == 1.0`.
   - `MA-212`: Exact token membership for every token in `required_caveat_tokens`; stratify by `homology`, `assay_scope`, `ancestry`.
   - `MA-213`: Extract positions of `<STEP:1>`..`<STEP:8>`; pass iff all 8 appear **once each** in strictly ascending index order.

4. **Check frozen gates:**
   ```bash
   python -m eval.gates --report reports/MA-211_unconstrained_r07.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/stage2_adv_r07.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-211",
  "title": "Schema validity (unconstrained decoding)",
  "part": "model",
  "config": "R7-decayed+unconstrained",
  "n_units": 1000,
  "unit": "family",
  "n_items": 5000,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "schema_valid_rate",
  "estimate": 0.9994,
  "ci95": [0.999, 1.0],
  "ci_method": "cluster_bootstrap_95_2000rep",
  "gate": {"type": "lower_bound_at_least", "value": 0.999},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "level": {
      "L1": {"n": 167, "estimate": 1.0, "ci95": [1.0, 1.0], "gated": true},
      "L6": {"n": 167, "estimate": 0.998, "ci95": [0.994, 1.0], "gated": true}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "kb-2026-12-01",
    "seed": 1337,
    "hardware": "NVIDIA A100-SXM4-40GB",
    "libs": {"numpy": "1.26.4", "torch": "2.4.1"}
  },
  "started_at": "2026-12-31T18:42:00Z",
  "duration_s": 310.2,
  "raw_output": "reports/raw/MA-211_unconstrained.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Stop-Ship (S1)**:
  - `MA-211` **constrained decoding < 100%** (even 1 failure is a grammar/decoder defect — block release).
  - `MA-211` **unconstrained** lower 95% CI below A.14 rung gate (`97.0 → 99.9%`).
  - `MA-209`: Failing to emit `UNCONFIRMED` on unverified `de_novo_gates` mimics (claims de novo without parentage/parental-absence checks).
  - `MA-212`: Missing required homology/assay-scope/ancestry caveat token on risky calls (risks silent false-negative reassurance).
- **S2 (`MA-210`, `MA-213`)**: Log any uninformative minimal-test recommendation (fails to separate top-2) and any step-order violation into `failures.parquet` clustered by cause (Section A.13).
