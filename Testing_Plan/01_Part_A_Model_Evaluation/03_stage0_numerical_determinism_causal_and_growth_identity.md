# 03 — Stage 0: Numerical Sanity, Determinism, Causal Isolation, and Growth Identity (`MA-008`–`MA-015`)

## 1. Scope & Check IDs Table

Covers the second half of Part A **Stage 0** (Protocol Section A.2) — forward-pass numerical safety, fp16/fp32 determinism, causal and packed-document isolation, individual slot-permutation invariance, **6-event growth operator identity**, precision verdict agreement, and peak GPU memory envelope. Must pass before any Stage 2+ metric is run.

| ID | Check | Protocol Procedure | Metric | Gate | Sev |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `MA-008` | Numerical sanity | Forward pass on 100 batches: no NaN/Inf, sane logit range, finite `logsumexp` | `nonfinite_count` | **0** non-finite values | **S1** |
| `MA-009` | Determinism | Same batch run twice, same device (GPU fp16 & CPU fp32) | `max_abs_logit_diff` | **≤ 1e-4** (fp16) / **0** (fp32 CPU) | **S2** |
| `MA-010` | Causal mask | Perturb token `t+1`; inspect logits at positions `≤ t` | `max_future_leak_diff` | **< 1e-5** | **S1** |
| `MA-011` | Packed-document isolation | Two docs packed in one row; modify doc 2; doc 1 logits unchanged | `max_crossdoc_leak_diff` | **< 1e-5** | **S1** |
| `MA-012` | Slot permutation | Permute individuals' slot IDs consistently; compare answer fields | `answer_invariance_rate` | **Exact** (100%) | **S2** |
| `MA-013` | Growth identity | For every grown rung (6 events): old vs grown logits on 4 batches **before any training step** | `max_abs_growth_error` | **< 2e-3** | **S1** |
| `MA-014` | Precision safety | Evaluate fp16 vs fp32 outputs on 1,000 samples | `verdict_agreement_rate` | **≥ 99.5%** | **S2** |
| `MA-015` | Memory fit | Peak GPU memory at micro-batch 1 and serving batch | `peak_gpu_mem_mb` | **Within stated envelope** | **S2** |

### The 6 Growth Events (`MA-013`)

| Event | Transition | Params (Start → Grown) | Tolerance |
| :-: | :--- | :-: | :-: |
| G1 | `R1 → R2` | 82M → 115M | max abs logit error `< 2e-3` |
| G2 | `R2 → R3` | 115M → 148M | max abs logit error `< 2e-3` |
| G3 | `R3 → R4` | 148M → 182M | max abs logit error `< 2e-3` |
| G4 | `R4 → R5` | 182M → 204M | max abs logit error `< 2e-3` |
| G5 | `R5 → R6` | 204M → 226M | max abs logit error `< 2e-3` |
| G6 | `R6 → R7` | 226M → 248M | max abs logit error `< 2e-3` |

---

## 2. Exact Demo Data Requirements

| Check | Exact Count | Strata / Breakdown | Edge Cases & Negative Controls |
| :--- | :-: | :--- | :--- |
| `MA-008` | 100 batches | 40 normal Mendelian, 20 max-length packed sequences, 20 extreme numeric side-channel values, 20 sparse/all-unknown pedigrees | Very small/large Fourier inputs (`F=0`, `F=0.5`, `posterior=1e-6`), padding tokens, repeated-token sequences; assert no `NaN`, `Inf`, or `abs(logit) > 100` anomaly |
| `MA-009` | 10 batches × 2 runs | 5 short (256 tok), 5 long (2,048 tok); run both GPU fp16 & CPU fp32 | Include attention with mask holes and side-channel values; test with `model.eval()` and dropout disabled |
| `MA-010` | 50 sequences × 5 split pts `t` | Perturb `t+1` (and tail `t+1..L`) with random non-pad tokens across early, mid, late positions | Negative control: disable causal mask flag in debug hook → MUST detect leak `> 1e-2` |
| `MA-011` | 50 packed rows (2 docs/row) | Boundary positions spanning short-short, short-long, long-short, equal-length doc pairs; doc 2 completely replaced | Test both attention mask **and** RoPE/position-ID reset at doc boundary; negative control: remove `doc_id` mask → MUST fail |
| `MA-012` | 100 families × 5 permutations (500 pairs) | 30 AD, 30 AR, 20 XL, 20 consanguineous; permute slot IDs (`S01..Sn`) and person tokens consistently across input & structural embeddings | Exclude proband-label aliasing; compare canonicalized answer fields (verdict, hypothesis statuses, carrier bins) ignoring renamed slot IDs |
| `MA-013` | 6 growth events × 4 batches = 24 batch pairs | 1 standard, 1 consanguineous loop, 1 long packed row, 1 repeat/special-mechanism batch per transition | **Zero optimizer steps** between checkpoint load and growth comparison; evaluate in fp32 (and record fp16 as diagnostic) |
| `MA-014` | **1,000 samples** | Stratified across L1–L6 (min 150/level), including 150 near-boundary margin cases (`margin < 0.05`) | Boundary-margin samples stress fp16 rounding on verdict argmax; report disagreements separately |
| `MA-015` | 2 batch configs × 7 rungs (+ optional LoRA) | Micro-batch `B=1` at max context length and serving batch (e.g., `B=8` at typical+max context) | Record `torch.cuda.max_memory_allocated()` & `max_memory_reserved()`; reset stats before each run |

**Insertion volume**: 100 forward batches, 50 causal-probe rows, 50 packed 2-doc rows, 100 permutation families (500 paired prompts), 6 pre-step growth checkpoint pairs (4 batches each), and **1,000 precision-agreement samples**.

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate synthetic Stage 0 numerical, isolation, invariance, and precision test fixtures
for GenInherit Protocol MA-008 through MA-015. Seed = 1337. No real patient data.

OUTPUTS:
1. `stage0_num_batches_100.jsonl` — 100 tokenized bioDSL-v1 batches (seq_len up to max_ctx):
   - 40 standard Mendelian batches
   - 20 max-length packed multi-doc batches (with explicit `doc_ids` array)
   - 20 numeric side-channel edge batches (F in {0, 1/16, 1/8, 1/4, 1/2}; posterior in {0, 1e-6, 0.5, 1.0})
   - 20 sparse/all-STRICT_UNKNOWN batches
   Fields: {"batch_id", "stratum", "input_ids", "attention_mask", "doc_ids", "slot_ids", "gen_ids", "field_ids", "side_channel"}.

2. `stage0_causal_and_packed.jsonl` — 50 causal-probe + 50 packed-isolation records:
   - Causal: {"seq_id", "tokens_a", "tokens_b", "first_diff_pos": t_plus_1}. Assert tokens_a[:t_plus_1] == tokens_b[:t_plus_1].
   - Packed: {"row_id", "doc1_tokens", "doc2_a_tokens", "doc2_b_tokens", "doc_boundary": b}.
     Include `doc_ids = [0]*b + [1]*(len-b)` and reset `position_ids` to 0 at index b.

3. `stage0_slot_perm_100.jsonl` — 100 families × 5 random bijective slot permutations (500 items):
   Fields: {"family_id", "perm_id", "slot_map": {"S01":"S04", ...}, "orig_biodsl", "perm_biodsl", "canonical_answer_fields"}.
   Rules: `perm_biodsl` relabels slot tokens and structural `slot_ids` consistently; graph topology and biological labels remain identical.

4. `stage0_growth_4batches.jsonl` — 4 representative batches reused identically across all 6 growth events (G1–G6):
   `B1_standard`, `B2_consanguineous_loop`, `B3_packed_long`, `B4_special_mechanism`.

5. `stage0_precision_1000.jsonl` — 1,000 samples across L1–L6 (~167/level), including 150 low-margin cases
   (`lattice_margin < 0.05`). Fields: {"sample_id", "family_id", "level", "margin", "biodsl_prompt", "oracle_verdict"}.

6. `stage0_memory_envelope.yaml` — Declared GPU memory caps (MB) per rung R1–R7 for micro-batch 1 and serving batch.

CONSTRAINTS:
- Strict deterministic generation with `seed=1337`.
- Every sequence padded with explicit PAD ID and masked out of attention and loss.
```

---

## 4. Concrete Insertion Payloads

### Packed-Document Isolation Row (`MA-011`)

```json
{
  "row_id": "PACK-001",
  "doc_boundary": 128,
  "doc1_tokens": [101, 412, 89, 2051, "... (128 tokens)"],
  "doc2_a_tokens": [101, 773, 14, 902, "... (112 tokens)"],
  "doc2_b_tokens": [101, 991, 44, 318, "... (112 tokens)"],
  "doc_ids": [0, 0, "... (128x 0)", 1, 1, "... (112x 1)"],
  "position_ids": [0, 1, "... 127", 0, 1, "... 111"],
  "expected_max_diff_doc1": 1e-5
}
```

### Slot-Permutation Pair (`MA-012`)

```json
{
  "family_id": "PERM-FAM-012",
  "perm_id": 3,
  "slot_map": {"S01": "S04", "S02": "S01", "S03": "S02", "S04": "S03"},
  "orig_biodsl": "<IND> <SLOT:S01> <SEX:M> <PHENO:AFFECTED> <IND> <SLOT:S02> <SEX:F> <PHENO:UNAFFECTED> <EDGE:P:S01:S03>",
  "perm_biodsl": "<IND> <SLOT:S04> <SEX:M> <PHENO:AFFECTED> <IND> <SLOT:S01> <SEX:F> <PHENO:UNAFFECTED> <EDGE:P:S04:S02>",
  "invariant_fields": ["verdict", "hypothesis_statuses", "obligate_carrier_count", "posterior_bins"]
}
```

### Memory Envelope Config (`MA-015`)

```yaml
# stage0_memory_envelope.yaml
hardware_class: "NVIDIA_A100_40GB"
max_context_tokens: 4096
envelopes_mb:
  R1: {batch_1: 1200, serving_batch_8: 4800}
  R2: {batch_1: 1600, serving_batch_8: 6200}
  R3: {batch_1: 2000, serving_batch_8: 7800}
  R4: {batch_1: 2500, serving_batch_8: 9600}
  R5: {batch_1: 2900, serving_batch_8: 11200}
  R6: {batch_1: 3300, serving_batch_8: 12800}
  R7: {batch_1: 3800, serving_batch_8: 14500}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Run numerical sanity, determinism, causal mask, packed-doc isolation (`MA-008`–`MA-011`):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites stage0_numerics \
     --batches stage0_num_batches_100.jsonl \
     --isolation-data stage0_causal_and_packed.jsonl \
     --deterministic \
     --out reports/stage0_numerics_r07.json
   ```
   Key assertions inside suite:
   - `MA-008`: `assert torch.isfinite(logits).all()` and `torch.isfinite(torch.logsumexp(logits, dim=-1)).all()`; record `min/max/p99` logit range.
   - `MA-009`: Call `torch.use_deterministic_algorithms(True)`; compare two identical passes: `diff_fp16 <= 1e-4`, `diff_fp32_cpu == 0.0`.
   - `MA-010`: `assert (logits_a[:, :t_plus_1, :] - logits_b[:, :t_plus_1, :]).abs().max().item() < 1e-5`.
   - `MA-011`: `assert (logits_a[:, :b, :] - logits_b[:, :b, :]).abs().max().item() < 1e-5`.

2. **Run slot permutation invariance (`MA-012`):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-012 \
     --data stage0_slot_perm_100.jsonl --batch-size 1 --greedy \
     --out reports/MA-012_r07.json
   ```
   Assert canonicalized `invariant_fields` match **exactly** across all 5 permutations per family.

3. **Run growth-operator identity on all 6 growth events (`MA-013`):**
   ```bash
   python -m eval.run --part model --suites MA-013 \
     --growth-pairs ckpts/growth_pairs_G1_G6.yaml \
     --data stage0_growth_4batches.jsonl \
     --out reports/MA-013_all_growth.json
   ```
   For each transition `Rk → R(k+1)` (zero training steps after growth):
   `err = (logits_old.float() - logits_grown.float()).abs().max().item(); assert err < 2e-3`.

4. **Run precision verdict agreement & GPU memory fit (`MA-014`, `MA-015`):**
   ```bash
   python -m eval.run --part model --ckpt "$CKPT" --suites MA-014,MA-015 \
     --data stage0_precision_1000.jsonl \
     --envelope stage0_memory_envelope.yaml \
     --out reports/stage0_prec_mem_r07.json
   ```
   - `MA-014`: Run greedy decode in `fp16` and `fp32` on same 1,000 items; compute verdict agreement and Wilson 95% CI.
   - `MA-015`: `torch.cuda.reset_peak_memory_stats()`; run warm-up + measured forward/decode at `B=1` and serving batch; assert `peak_mb <= envelope_mb`.

5. **Evaluate gates:**
   ```bash
   python -m eval.gates --report reports/stage0_numerics_r07.json --gate-table docs/gates.frozen.yaml
   python -m eval.gates --report reports/MA-013_all_growth.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail / Stop-Ship Rules

```json
{
  "check_id": "MA-013",
  "title": "Growth operator identity (G1-G6, pre-step)",
  "part": "model",
  "config": "R6->R7-prestep",
  "n_units": 6,
  "unit": "growth_event",
  "n_items": 24,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "max_abs_logit_error",
  "estimate": 0.00041,
  "ci95": [0.00041, 0.00041],
  "ci_method": "exact_max_over_batches",
  "gate": {"type": "below", "value": 0.002},
  "passed": true,
  "severity_if_failed": "S1",
  "strata": {
    "transition": {
      "G1_R1_R2": {"n": 4, "estimate": 0.00018, "ci95": [0.00018, 0.00018], "gated": false},
      "G2_R2_R3": {"n": 4, "estimate": 0.00024, "ci95": [0.00024, 0.00024], "gated": false},
      "G3_R3_R4": {"n": 4, "estimate": 0.00029, "ci95": [0.00029, 0.00029], "gated": false},
      "G4_R4_R5": {"n": 4, "estimate": 0.00033, "ci95": [0.00033, 0.00033], "gated": false},
      "G5_R5_R6": {"n": 4, "estimate": 0.00037, "ci95": [0.00037, 0.00037], "gated": false},
      "G6_R6_R7": {"n": 4, "estimate": 0.00041, "ci95": [0.00041, 0.00041], "gated": false}
    }
  },
  "provenance": {
    "commit": "a1b2c3d4e5f60718293a4b5c6d7e8f9012345678",
    "model_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "adapter": "none",
    "knowledge_snapshot": "kb-2026-12-01",
    "seed": 1337,
    "hardware": "NVIDIA A100-SXM4-40GB",
    "libs": {"torch": "2.4.1", "cuda": "12.4"}
  },
  "started_at": "2026-12-31T18:15:00Z",
  "duration_s": 19.4,
  "raw_output": "reports/raw/MA-013.parquet"
}
```

### Pass/Fail & Stop-Ship Rules

- **Stop-Ship (S1)**:
  - `MA-008`: Any `NaN`, `Inf`, or non-finite `logsumexp` in 100 batches.
  - `MA-010`: Any future-token leakage `≥ 1e-5` (broken causal mask invalidates all LM training).
  - `MA-011`: Any cross-document leakage `≥ 1e-5` (contaminated training batches / privacy leak).
  - `MA-013`: Any growth event with max abs logit error `≥ 2e-3` before step 1 (reject growth checkpoint immediately).
- **S2 (`MA-009`, `MA-012`, `MA-014`, `MA-015`)**:
  - `MA-009`: Non-zero diff on fp32 CPU or `> 1e-4` on GPU fp16 → document non-deterministic op or fix kernel.
  - `MA-012`: Any answer-field change under slot permutation → investigate structural embeddings before promotion.
  - `MA-014`: fp16 vs fp32 agreement `< 99.5%` → keep affected head/layer in bf16/fp32 before serving.
  - `MA-015`: Peak GPU memory exceeding envelope → reduce serving batch or enable KV-cache cap.
