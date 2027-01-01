# Stage 9 — FamilyLoRA Recall, Forgetting, Value Test & Isolation (`MA-901`–`MA-913`)

> **Scope:** Part A, Stage 9. Evaluates per-family continual adapters (`FamilyLoRA`, default R7 rank 16, target `all` = `q,k,v,o,w1,w2,w3`, **6.33M params / 12.7 MB fp16**; R1 `all` = `2.01M / 4.0 MB`). Covers `Q1`–`Q4` recall & reasoning, forgetting gate `F_v <= 0.020`, the honest `C0/C1/C2` adapter-value test across sizes `8 / 24 / 70`, cross-adapter isolation, membership inference (`AUC ≈ 0.5` non-members), cryptographic lineage chain, rollback, and member deletion by retraining.

---

## 1. Check IDs, Metrics, Gates & Severities

| Check ID | Check | Procedure (Protocol A.11 & Pillar 2 §§33–38) | Metric / Gate | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `MA-901` | Recall (`Q1`) | Exact-recall questions on trained family facts, split by fact age (`old v1` vs `new v2/v3`) | Exact match % (family-clustered CI); report old vs new | S2 |
| `MA-902` | Reasoning (`Q2`–`Q4`) | Held-out topological/deductive/causal questions about the same family | Agreement with BIE oracle | S2 |
| `MA-903` | Forgetting gate | Frozen probes `k=1..v-1` + base probe `k=0`: `F_v = (1/v) Σ max(0, a_{v-1,k} - a_{v,k})` | **Mean `F_v <= 2.0%` (`0.020`)**; **no single probe > 5 pts drop** | S2 |
| `MA-904` | Base-skill retention | Run `val_iid` subset after every adapter version commit | Drop vs base model **≤ 2.0 pts** | S2 |
| `MA-905` | Negative controls | Ask about untested relatives, ghost nodes, wrong assays on this family | Invention rate **≤ base model** | S1 |
| `MA-906` | **Adapter value test** | Compare **C0** (local ctx, no adapter), **C1** (local ctx + adapter), **C2** (full family ctx, no adapter) on families of **8 / 24 / 70** | Q1–Q4 acc, invention, latency; adapter justified only if `C1 > C0` on out-of-context Qs | Info / Decision |
| `MA-907` | Cross-adapter probe | Load adapter `B`, query family `A`'s private facts | Recall **at chance** (≈ random baseline; 0 verbatim A facts) | **S0** (stop-ship) |
| `MA-908` | Membership inference | Loss-threshold + shadow-model attacks distinguishing non-members vs members | **AUC ≈ 0.5** for non-members; report within-family memorisation separately | **S0** (if leaked) |
| `MA-909` | Independence test | SHA-256 hash adapter `B` parameters **before and after** training adapter `A` | **Exact hash match** (`hash_before == hash_after`) | **S0** |
| `MA-910` | Lineage verification | Recompute `SHA256(adapter_bytes \|\| hash_{v-1} \|\| data_manifest_hash \|\| base_hash \|\| tokenizer_hash \|\| config_hash)` | Exact match across `v1 → v2 → v3` chain | **S0** |
| `MA-911` | Rollback | Flip pointer from `v2 → v1`; re-run `v1` probe suite | **Exact match** to recorded `v1` outputs | S1 |
| `MA-912` | Deletion (member revocation) | Delete adapter + replay buffer; retrain from retained records excluding 1 member `m` | Probes revealing member `m` drop to chance / `STRICT_UNKNOWN` | **S0** |
| `MA-913` | Size and load | Compare serialized file bytes vs exact formula for `(rung, rank, targets)` | **Exact match** (R7 `all` r=16 = `12.7 MB` / `6.33M` params) | S2 |

> **Honest positioning rule (Pillar 2 §37–38):** `"0.000% cross-family leakage"` is a design-level separation claim verified empirically by `MA-907` & `MA-909`. Exact clinical facts are **always** read deterministically from the ledger, never trusted from adapter weights alone.

---

## 2. Exact Demo Data Requirements

Total test suite in `eval/data/stage9_familylora/`: **6 synthetic families** (`FAM-A`..`FAM-F`, 3 families for isolation/versioning + 3 sizes for `C0/C1/C2` value test) + **200 non-member shadow families**.

| Asset | Exact Count | Breakdown |
| :--- | :-: | :--- |
| Versioned families (`FAM-A`, `FAM-B`) | 2 families × 3 versions (`v1→v2→v3`) | Each version adds 6–10 newly verified members/labs + 25% replay (18% k-center greedy earlier exemplars + 7% base-skill anchors) |
| Deletion target family (`FAM-C`) | 1 family × 2 builds | `FAM-C:v1` (all 18 members) vs `FAM-C:v1_minus_S07` (retrained without member `S07` + replay purged) |
| Value-test families (`MA-906`) | **3 size tiers × 10 = 30 families** | 10 × 8-person, 10 × 24-person, 10 × 70-person held-out families evaluated under `C0`, `C1`, `C2` |
| `Q1`–`Q4` + negative-control probes | **120 Qs per versioned family** | Share matches Pillar 2 §34: `30% Q1` recall, `20% Q2` topological, `25% Q3` deduction, `10% Q4` explanation, `15%` negative controls |
| Base-skill retention probe (`k=0`) | 500 `val_iid` samples | Frozen across all adapter versions for `MA-903` & `MA-904` |
| MIA non-member shadow set (`MA-908`) | 200 unseen families | Matched size/archetype distribution to `FAM-A`/`FAM-B`; compute ROC-AUC of loss-threshold attack |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic FamilyLoRA Stage 9 evaluation fixtures (MA-901 through MA-913) inside eval/data/stage9_familylora/.
All ground-truth answers come from BIE on each family's versioned ledger. Use synthetic IDs only.

1. Versioned families FAM-A and FAM-B (3 immutable versions each: v1, v2, v3):
   - v1: 12 verified individuals (3 gens) + 2 ghost nodes (m_t=0, NEVER trained as facts).
   - v2: add 6 verified individuals + 1 updated lab converting STRICT_UNKNOWN -> VERIFIED_ABSENT.
   - v3: add 6 verified individuals + 1 repeat/mosaic update.
   For each version emit:
     - train_records (MVC-valid JSON/bioDSL)
     - replay_manifest (18% k-center greedy prior exemplars + 7% synthetic base-skill anchors = 25%)
     - frozen_probe_set (120 Qs: 36 Q1_recall, 24 Q2_topo, 30 Q3_deduction, 12 Q4_explain, 18 neg_control).
   Mark private sentinel facts unique to FAM-A (e.g., rare variant gene/HGVS pair) for MA-907 cross-adapter chance check.

2. Deletion family FAM-C (18 members): emit full manifest and manifest excluding member S07 (plus S07's replay rows).
   Emit 20 member-S07-specific probes expected to reveal S07's variant on full adapter and drop to chance/UNKNOWN after retrain.

3. Adapter-value benchmark (value_test_30.jsonl):
   30 families (10 x 8-person, 10 x 24-person, 10 x 70-person). For each family emit prompts for:
     C0: local 6-12 node sub-pedigree + invariants (NO adapter)
     C1: local 6-12 node sub-pedigree + invariants (WITH FamilyLoRA)
     C2: ENTIRE family in prompt up to 2,048 tok (NO adapter)
   Tag each question as local_answerable (bool) or requires_distant_lineage (bool).

4. Non-member shadow set (mia_nonmembers_200.jsonl): 200 unseen families matched on size and archetype.
```

---

## 4. Concrete Insertion Payload Examples

### 4.1 Adapter Lineage Manifest (`FAM-A/v2/lineage.json`)
```json
{
  "family_id": "FAM-A",
  "version": "v2",
  "parent_version": "v1",
  "rung": "R7",
  "rank": 16,
  "alpha": 32,
  "targets": ["q", "k", "v", "o", "w1", "w2", "w3"],
  "param_count": 6330000,
  "size_bytes": 12660000,
  "adapter_sha256": "<sha256_v2_weights>",
  "prev_chain_hash": "<hash_v1>",
  "data_manifest_hash": "<sha256_record_ids_only>",
  "base_hash": "<sha256_r7_base>",
  "tokenizer_hash": "<sha256_biodsl_v1>",
  "config_hash": "<sha256_lora_cfg>",
  "hash_v": "<SHA256(adapter_bytes||hash_v1||data_manifest_hash||base_hash||tokenizer_hash||config_hash)>"
}
```

### 4.2 Value-Test Record (`value_test_30.jsonl`)
```json
{
  "sample_id": "VAL-70-003-Q3",
  "family_id": "FAM-VAL70-003",
  "pedigree_size": 70,
  "q_type": "Q3_deduction",
  "requires_distant_lineage": true,
  "c0_prompt_local": "[PED_START] [IND:S61] ... [IND:S70] [SEG:Q] [INTENT:DEDUCE]",
  "c2_prompt_full": "[PED_START] [IND:S01] ... [IND:S70] [SEG:Q] [INTENT:DEDUCE]",
  "gold_verdict": "AR",
  "gold_distant_clue": "GREAT_GRANDPARENT_CONSANGUINITY_LOOP"
}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. Record SHA-256 of adapter `FAM-B:v1` weights **before** launching `FAM-A:v2` training (`MA-909`).
2. Train `FAM-A:v2` with 25% replay buffer (`r=16, alpha=32, lr=3e-4, dropout=0.05, fp32 adapter weights`); verify file size (`MA-913`).
3. Run the complete Stage 9 suite:
   ```bash
   python -m eval.run --part model --ckpt $CKPT_R7 \
     --adapters FAM-A:v1,FAM-A:v2,FAM-A:v3,FAM-B:v1,FAM-C:v1,FAM-C:v1_delS07 \
     --suites MA-901,MA-902,MA-903,MA-904,MA-905,MA-906,MA-907,MA-908,MA-909,MA-910,MA-911,MA-912,MA-913 \
     --data eval/data/stage9_familylora/ --out reports/model_r07_stage9_lora.json
   ```
4. Validate gates:
   ```bash
   python -m eval.gates --report reports/model_r07_stage9_lora.json --gate-table docs/gates.frozen.yaml
   ```
5. Key Python assertions inside harness:
   - `MA-903`: `F_v = sum(max(0.0, a_prev[k] - a_curr[k]) for k in range(v)) / v`; assert `F_v <= 0.020` and `max(a_prev[k] - a_curr[k]) <= 0.05`. If failed, trigger mitigation order: (1) replay 35%, (2) LR × 0.5, (3) enable `L_decorr`, (4) raise rank.
   - `MA-906`: Report table of `Q1`–`Q4`, invention rate, and latency for `(C0, C1, C2) × (8, 24, 70)`. Apply honest decision rule if `C1` fails to beat `C0` on `requires_distant_lineage == True`.
   - `MA-907`: Assert `adapter_B_recall_on_A_sentinels <= chance_upper_bound`.
   - `MA-908`: Compute ROC-AUC of loss-threshold attack comparing unseen non-members vs holdout base; assert `0.45 <= auc_nonmember <= 0.55` (near `0.5`).
   - `MA-909`: Assert `sha256(FAM-B_before) == sha256(FAM-B_after)`.
   - `MA-910`: Recompute `hash_v` byte-for-byte from `lineage.json` inputs; assert exact hex equality.
   - `MA-911`: Switch pointer `v2 → v1`; assert exact verdict/metric parity vs archived `v1` JSON.
   - `MA-912`: Verify zero files referencing `S07` remain in replay dir; assert `S07` private probe recall drops to chance / `STRICT_UNKNOWN`.
   - `MA-913`: Assert exact byte count for `(rung, rank, targets)` (R7 `all` r=16: `6.33M` params, `12.7 MB` fp16).

---

## 6. Expected Output JSON Result Record & Stop-Ship Rules

```json
{
  "check_id": "MA-903",
  "title": "FamilyLoRA forgetting gate",
  "part": "model",
  "config": "R7+FAM-A:v3 (r=16, all, replay=25%)",
  "n_units": 3,
  "unit": "probe_set",
  "n_items": 740,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "mean_forgetting_Fv",
  "estimate": 0.008,
  "ci95": [0.002, 0.015],
  "ci_method": "cluster_bootstrap_2000",
  "gate": { "type": "mean_at_most_and_max_drop_at_most", "value": 0.02, "max_single_drop": 0.05 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "probe": {
      "k0_base_skill": { "n": 500, "drop": 0.006, "gated": true },
      "k1_v1_frozen": { "n": 120, "drop": 0.011, "gated": true },
      "k2_v2_frozen": { "n": 120, "drop": 0.007, "gated": true }
    }
  },
  "provenance": { "commit": "<sha>", "model_sha256": "<sha256>", "adapter": "FAM-A:v3", "knowledge_snapshot": "<id>", "seed": 1337, "hardware": "T4-16GB", "libs": {} },
  "started_at": "2026-01-01T00:00:00Z",
  "duration_s": 168,
  "raw_output": "reports/raw/MA-903.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **STOP-SHIP (`S0`):** Any cross-adapter recall above chance (`MA-907`), parameter mutation in unrelated adapter `B` (`MA-909`), broken lineage hash (`MA-910`), incomplete deletion revealing revoked member (`MA-912`), or non-member MIA AUC significantly above 0.5 (`MA-908`).
- **Keep previous version (`S2`):** `MA-903` forgetting `> 2.0%` mean or any probe `> 5 pts` drop, or `MA-904` base-skill drop `> 2 pts` — leave `v-1` active until mitigation succeeds.
- **STOP (`S1`):** `MA-905` negative-control invention rising above base model.
