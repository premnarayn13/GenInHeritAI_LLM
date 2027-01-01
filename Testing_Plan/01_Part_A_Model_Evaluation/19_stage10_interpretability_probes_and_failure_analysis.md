# Stage 10 — Interpretability Probes & Failure Analysis (`MA-1001`–`MA-1005` + A.13)

> **Scope:** Part A, Stage 10 (light-weight behavioural/interpretability probes, recommended before release sign-off) plus **Section A.13 Failure Analysis Procedure** mandatory for every failed gate and every `S1`/`S2` finding. Probes verify *mechanistic sanity* (not causal proof) that the model separates `STRICT_UNKNOWN` from `VERIFIED_ABSENT` internally, genuinely consumes the numeric side-channel, binds answers to slots, attends to evidence, and exhibits local reasoning under single-fact flips.

---

## 1. Check IDs, Probes, Expected Signals & Severities

| Check ID | Probe | Procedure (Protocol A.12) | Metric / Sanity Target | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `MA-1001` | Epistemic linear probe | Extract frozen residual hidden states at each `[IND:Sxx]` final token; train L2 logistic probe `STRICT_UNKNOWN` vs `VERIFIED_ABSENT` (5-fold family-grouped CV) | Balanced accuracy & ROC-AUC on held-out families (target AUC ≥ 0.90 across middle/upper layers) | Info / S2 diag |
| `MA-1002` | Side-channel ablation | Zero out the Fourier numeric side-channel vector at inference (keep bioDSL text unchanged); rerun `MA-203` kinship copy test | Copy-fidelity drop `acc_normal - acc_zeroed` (positive drop confirms channel is actively consumed) | Info / S2 diag |
| `MA-1003` | Slot embedding swap | Swap the learned slot-embedding vectors for two relatives `(S_a, S_b)` in the forward hook without altering text/order | Fraction of role-dependent answers swapping cleanly (`S_a ↔ S_b`) | Info / S2 diag |
| `MA-1004` | Attention-to-evidence | Sample attention mass from `[VERDICT:*]` / inferred claims onto supporting ledger tokens vs length-matched random non-supporting tokens | Ratio `attn_support / attn_random` (sanity > 1.0; **not proof**) | Info |
| `MA-1005` | Single-fact flip locality | Flip exactly 1 verified fact in a pedigree; diff every output field against BIE dependency graph | `unrelated_field_change_rate` (target ≈ 0%; only dependent fields may change) | S2 (if broad leak) |

---

## 2. Exact Demo Data Requirements

Total probe set in `eval/data/stage10_probes/`: **1,500 items** (zero overlap with probe-training split; family-grouped splits).

| File | Count | Strata & Purpose |
| :--- | :-: | :--- |
| `probe_epistemic_500.jsonl` | 500 families (1,000 target slots) | Exactly 500 `STRICT_UNKNOWN` + 500 `VERIFIED_ABSENT` slots matched on sex, gen, pedigree size, and locus (prevents spurious shortcut classification) |
| `probe_sidechannel_200.jsonl` | 200 pedigrees | Same as `MA-203` kinship exact set (incl. `F=1/16, 1/8, 3/16` loop archetypes) — run with numeric channel ON vs zeroed |
| `probe_slot_swap_300.jsonl` | 300 asymmetric pairs | e.g., affected mother vs unaffected father, carrier brother vs untested sister — swapping slot IDs/embeddings must flip target attribution |
| `probe_attn_evidence_200.jsonl` | 200 inferred claims | Each entry lists exact token-span indices `supporting_evidence_spans` and `non_supporting_spans` derived by BIE provenance |
| `probe_locality_300.jsonl` | 300 single-fact flips | Each flip records BIE-computed `dependent_fields` (allowed to change) and `independent_fields` (MUST stay invariant) |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate Stage 10 mechanistic/behavioural probe datasets inside eval/data/stage10_probes/ for GenInherit.
All provenance spans, dependency sets, and biological targets must come deterministically from BIE.

Emit 5 JSONL files:
1. probe_epistemic_500.jsonl (500 families, 1,000 labeled individual slots):
   Balanced 500 STRICT_UNKNOWN (cover all subtypes: UNTESTED, INCOMPLETE_ASSAY, PENDING, REDACTED) and
   500 VERIFIED_ABSENT. Match sex, generation, and pedigree size distributions between classes.
   Fields: sample_id, family_id, slot_id, biodsl_prompt, label ("STRICT_UNKNOWN"|"VERIFIED_ABSENT"), subtype.

2. probe_sidechannel_200.jsonl (200 pedigrees covering nuclear, first-cousin, double-cousin, uncle-niece loops):
   Fields: sample_id, family_id, biodsl_prompt, side_channel, gold_F, gold_phi.

3. probe_slot_swap_300.jsonl (300 pairs of role-asymmetric individuals (slot_a, slot_b)):
   Fields: sample_id, family_id, biodsl_prompt, side_channel, slot_a, slot_b,
   gold_original_answer, gold_swapped_answer (must differ!).

4. probe_attn_evidence_200.jsonl (200 cases with exact BIE provenance):
   Fields: sample_id, family_id, biodsl_prompt, target_claim_token_span,
   supporting_ledger_token_indices, non_supporting_token_indices.

5. probe_locality_300.jsonl (300 single-fact flips on multi-person, multi-locus or multi-branch pedigrees):
   Fields: sample_id, family_id, flipped_fact, base_biodsl, flipped_biodsl,
   bie_dependent_fields (list), bie_independent_fields (list), gold_base, gold_flipped.
```

---

## 4. Concrete Insertion Payload Examples

### 4.1 `probe_locality_300.jsonl` Record
```json
{
  "sample_id": "LOC-0092",
  "family_id": "FAM_LOC_0092",
  "flipped_fact": "S04 age changed 28 -> 68 while unaffected",
  "base_biodsl": "[PED_START] ... [IND:S04] [AGE:28] [AFF:0] [EPI:STRICT_UNKNOWN] ... [IND:S12] [BRANCH:MATERNAL_DISTANT] ...",
  "flipped_biodsl": "[PED_START] ... [IND:S04] [AGE:68] [AFF:0] [EPI:STRICT_UNKNOWN] ... [IND:S12] [BRANCH:MATERNAL_DISTANT] ...",
  "bie_dependent_fields": ["posterior_S04", "posterior_S09_child_of_S04"],
  "bie_independent_fields": ["posterior_S12", "kinship_F_S04", "kinship_phi_parents", "verdict_unrelated_locus"],
  "gold_base": { "posterior_S04": "[BIN:0.4-0.5]", "posterior_S12": "[BIN:0.1-0.2]", "kinship_F_S04": "0.0" },
  "gold_flipped": { "posterior_S04": "[BIN:0.1-0.2]", "posterior_S12": "[BIN:0.1-0.2]", "kinship_F_S04": "0.0" }
}
```

### 4.2 Section A.13 `failures.parquet` Schema
| Column | Type | Example |
| :--- | :--- | :--- |
| `sample_id` | string | `"CF-C1-0047"` |
| `check_id` | string | `"MA-309"` |
| `archetype` | string | `"de_novo_trio"` |
| `level` | string | `"L5"` |
| `strata` | string (JSON) | `{"operator":"C1","coverage":"0.5"}` |
| `expected` | string | `"APPARENT_DE_NOVO_UNCONFIRMED"` |
| `observed` | string | `"DE_NOVO"` |
| `severity` | string | `"S1"` |
| `cause_cluster` | enum | `"data" \| "label" \| "model" \| "decoding" \| "harness"` |
| `bie_overlay_on_fixed` | bool | `true` |

---

## 5. Step-by-Step Testing Procedure & Commands

1. Run Stage 10 interpretability probes:
   ```bash
   python -m eval.run --part model --ckpt $CKPT \
     --suites MA-1001,MA-1002,MA-1003,MA-1004,MA-1005 \
     --data eval/data/stage10_probes/ --save-hidden-states \
     --out reports/model_r07_stage10_probes.json
   ```
2. Assertions & diagnostic checks:
   - `MA-1001`: Split CV folds strictly by `family_id` (no person from same family in train+val). Report per-layer AUC curve (`layers 0..21` on R7) and inspect whether separation peaks before output head.
   - `MA-1002`: Assert zeroing numeric channel triggers a clear drop on `gold_F`/`gold_phi` copy fidelity (if drop ≈ `0`, investigate whether model ignored the side-channel or shortcutted via text).
   - `MA-1003`: Swap embedding hook `slot_emb[slot_a] ↔ slot_emb[slot_b]`; compute `swap_consistency = mean(pred == gold_swapped_answer)`.
   - `MA-1004`: Average attention across heads of top 4 layers; report `median(attn_support / attn_random)` with IQR (**explicitly label as sanity check, NOT proof**).
   - `MA-1005`: Assert `independent_field_drift_rate < 0.02`; list any drifted field names.

### 5.1 Mandatory Section A.13 Failure Analysis Workflow (Every Failed Gate / S1 / S2)
1. **Collect:** Dump all failures from `reports/raw/*.parquet` into `reports/failures.parquet` (schema above).
2. **Cluster by root cause:** Tag each cluster into exactly one of `{data (generator gap), label (BIE bug), model (capacity/loss), decoding (masks/grammar), harness}`.
3. **Layer isolation:** Re-run failing items with **BIE overlays disabled** vs **enabled** to isolate whether failure originates in model weights or deterministic integration.
4. **Minimal repro:** Shrink the failing family to the smallest node count that still reproduces the error; commit it as a permanent `V1/V2` regression unit test.
5. **Action decision:** Choose generator patch, loss-weight adjustment, extra tokens, architectural ablation (Stage 8), or formal documented limitation.
6. **Record:** Update the risk register and append a structured postmortem to `docs/POSTMORTEMS.md`.

### 5.2 Copy-Pasteable `docs/POSTMORTEMS.md` Entry Template
```markdown
## PM-YYYY-NN — <Check ID> <Short Title> (Severity: S0/S1/S2)
- **Date / Rung / Commit / Checkpoint SHA:** ...
- **Observed vs Gate:** estimate = X, ci95 = [L, U], gate = G
- **Root-Cause Cluster:** data | label | model | decoding | harness
- **BIE Overlay Isolation Result:** fails raw only / fails with overlay / harness bug
- **Minimal Repro Fixture:** `tests/regressions/pm_yyyy_nn.json` (n_nodes = K)
- **Fix & Verification:** PR/commit link, re-run command, new estimate + CI
- **Risk Register Update:** ID, residual risk, owner
```

---

## 6. Expected Output JSON Result Record & Rules

```json
{
  "check_id": "MA-1002",
  "title": "Side-channel ablation (zeroed numeric channel)",
  "part": "model",
  "config": "R7-decayed (numeric=zeroed vs normal)",
  "n_units": 200,
  "unit": "family",
  "n_items": 400,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "kinship_copy_fidelity_drop",
  "estimate": 0.415,
  "ci95": [0.352, 0.478],
  "ci_method": "cluster_bootstrap_2000",
  "gate": { "type": "diagnostic_positive_drop", "value": 0.05 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "loop_type": {
      "nuclear_F0": { "n": 80, "estimate": 0.125, "ci95": [0.06, 0.19], "gated": false },
      "consanguineous_loop": { "n": 120, "estimate": 0.608, "ci95": [0.52, 0.69], "gated": false }
    }
  },
  "provenance": { "commit": "<sha>", "model_sha256": "<sha256>", "adapter": "", "knowledge_snapshot": "<id>", "seed": 1337, "hardware": "T4-16GB", "libs": {} },
  "started_at": "2026-01-01T00:00:00Z",
  "duration_s": 62,
  "raw_output": "reports/raw/MA-1002.parquet"
}
```

### Pass/Fail & Escalation Rules
- Stage 10 probes are diagnostic (not stop-ship by themselves), **except** discovering a broken epistemic representation (`MA-1001` AUC < 0.70) or ignored side-channel (`MA-1002` drop < 0.05) triggers mandatory root-cause review under **A.13** before trusting R7 generalization claims.
- Every `S0`/`S1`/`S2` failure from **Stages 0–9** is **blocked from release** until it has a `failures.parquet` cluster, a minimal repro fixture, and a `docs/POSTMORTEMS.md` entry.
