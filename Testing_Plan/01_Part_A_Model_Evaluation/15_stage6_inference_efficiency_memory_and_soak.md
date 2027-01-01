# Stage 6 — Inference Efficiency, Memory, KV Cache, Adapter Switch & Soak (`MA-601`–`MA-609`)

> **Scope:** Part A, Stage 6. Measures serving performance, peak VRAM, theoretical vs empirical KV-cache footprint (`22.5 KB/tok` for R7), warm/cold FamilyLoRA adapter switching latency, constrained-decoding overhead, optional int8 CPU quantisation parity, concurrency scaling, and a 2-hour continuous stability soak. All timing runs enforce **isolated GPU**, **2-minute thermal warm-up**, and recorded `nvidia-smi` / library metadata (Protocol §0.3).

---

## 1. Check IDs, Metrics, Targets & Severities

| Check ID | Suite | Method (Protocol A.8) | Metric / Report | Target / Gate | Severity |
| :-: | :--- | :--- | :--- | :--- | :-: |
| `MA-601` | Prefill & decode speed | Batch 1 and 8, with & without `torch.compile`, across R1–R7 | Prefill tok/s, Decode tok/s | Per-rung baseline table; flag >10% regression | S3 |
| `MA-602` | End-to-end draft latency | 250 output tokens, greedy, constrained decoding, **200 runs** | p50, p95, p99 latency (ms) | Record baseline; p95 regression ≤10% | S3 / S2 |
| `MA-603` | Peak memory | Serving model + attached R7 `all` adapter (12.7 MB fp16) | Peak VRAM (MB) per rung | Within GPU envelope (e.g., T4 16 GB) | S2 |
| `MA-604` | KV cache per sequence | Measure delta VRAM for seq lengths 512, 1024, 2048 vs theory `2×L×n_kv×d_h×2 B` | KB/token (**R7 = 22.5 KB/tok**; 2,048 tok ≈ 46.1 MB) | Within **±5%** of theoretical formula | S2 |
| `MA-605` | Adapter switch time | Cold (disk→GPU) and warm (GPU-cached pointer swap) across 50 adapters | p50/p95 switch latency (ms) | **Warm < 35 ms** target; verify & report cold | S2 |
| `MA-606` | Constrained-decoding overhead | Identical 200 prompts with vs without grammar & forbidden-token masks | Relative latency overhead `(t_on - t_off) / t_off` | Report; investigate if >30% | S3 |
| `MA-607` | Quantisation (optional) | int8 CPU path; rerun A.4–A.7 gates | Gate delta vs fp16 GPU | No gate regression **> 1.0 pt** | S2 |
| `MA-608` | Throughput under concurrency | 1, 4, 8 parallel requests (mixed lengths) | Total tok/s & p95 latency | Sub-linear latency growth; 0 OOMs/5xx | S2 |
| `MA-609` | Stability soak | **2 hours** continuous requests with periodic adapter swaps | Memory growth %, handle leaks, p95 drift | Memory growth **≤ 5.0%** | S2 |

---

## 2. Exact Demo Data Requirements

Total benchmark corpus to insert into `eval/data/stage6_perf/`: **550 prompts** + **50 dummy/real FamilyLoRA adapters** (for `MA-605` & `MA-609`).

| File / Asset | Count | Specifications |
| :--- | :-: | :--- |
| `bench_short_512.jsonl` | 150 prompts | Input length 480–520 bioDSL tokens (nuclear trio / AD 3-gen); target output 250 tokens |
| `bench_std_1024.jsonl` | 200 prompts | Input length 980–1,040 tokens (24-person family + side-channel); used for `MA-602` (200 runs) & `MA-606` |
| `bench_long_2048.jsonl` | 100 prompts | Input length 1,800–2,048 tokens (60–70-person extract); used for `MA-603` worst-case VRAM & `MA-604` KV-cache slope |
| `bench_soak_100.jsonl` | 100 prompts | Mixed distribution (40% short, 40% std, 20% long) looped for 2 hours in `MA-609` |
| `adapters_50/` | 50 adapter files | Valid R7 `all`-target r=16 fp16 FamilyLoRA tensors (exactly **12.7 MB** each; 635 MB total on disk) seeded with distinct hashes |

**Theoretical KV-Cache Reference (fp16, `n_kv_heads=4, d_head=64`, Pillar 2 §11 & §41):**
`KB/tok = (2 × L × 4 × 64 × 2) / 1024 = 1.0 × L`:
- R1 (`L=7`): `7.0 KB/tok` (14.0 MB @ 2,048 tok)
- R4 (`L=16`): `16.0 KB/tok` (32.0 MB @ 2,048 tok)
- R7 (`L=22`): **`22.0 KiB/tok` ≈ `22.5 KB/tok` decimal** (`2 × 22 × 4 × 64 × 2 = 22,528 bytes/tok`, 46.1 MB @ 2,048 tok)

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate Stage 6 inference-benchmark payloads for GenInherit (checks MA-601 through MA-609).
Prompts must be syntactically valid bioDSL-v1 so constrained decoding and forbidden-token masks execute identically to production.

Emit 4 JSONL files inside eval/data/stage6_perf/:
1. bench_short_512.jsonl (150 prompts, tokenized length 480-520 with bioDSL-v1 tokenizer).
2. bench_std_1024.jsonl (200 prompts, tokenized length 980-1,040; include >=10 STRICT_UNKNOWN slots per prompt
   so ledger-driven forbidden-token masks are actively evaluated on every decode step).
3. bench_long_2048.jsonl (100 prompts, tokenized length 1,800-2,048; dense multi-generation pedigrees).
4. bench_soak_100.jsonl (100 prompts: 40 short, 40 std, 20 long; assign each a random family_id in FAM-0001..FAM-0050
   so soak testing continuously cycles adapter swaps).

Each line: { "sample_id", "family_id", "input_tokens", "max_new_tokens": 250, "biodsl_prompt",
"side_channel", "forbidden_token_positions": [...] }.
Also generate a manifest for 50 synthetic FamilyLoRA r=16 target="all" fp16 checkpoints (6.33M params, 12.7 MB each for R7).
```

---

## 4. Concrete Insertion Payload Examples

### 4.1 `bench_std_1024.jsonl` Record
```json
{
  "sample_id": "PERF-STD-0088",
  "family_id": "FAM-0017",
  "input_tokens": 1012,
  "max_new_tokens": 250,
  "biodsl_prompt": "[PED_START] [IND:S01] ... [IND:S24] [SEG:Q] [INTENT:DEDUCE] [TARGET:S18]",
  "side_channel": { "F_S18": 0.0625, "phi_parents": 0.0625 },
  "forbidden_token_positions": [12, 13, 44, 45, 78, 79, 104, 131, 152, 189]
}
```

### 4.2 Benchmark Environment Manifest (`perf_env.yaml`)
```yaml
isolation:
  other_gpu_jobs_allowed: false
  thermal_warmup_s: 120
decoding:
  temperature: 0.0
  max_new_tokens: 250
  constrained: true
hardware_label: "T4-16GB (demo hardware)"   # change to prod GPU SKU when applicable
kv_theory_bytes_per_tok:
  R1: 7168
  R4: 16384
  R7: 22528
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. Confirm idle GPU (`nvidia-smi` shows 0 competing processes); run 2-minute thermal warm-up before capturing any metric.
2. Run latency, memory, KV-cache, adapter-switch, overhead, and concurrency suites (`MA-601`–`MA-606`, `MA-608`):
   ```bash
   python -m eval.run --part model --ckpt $CKPT --suites MA-601,MA-602,MA-603,MA-604,MA-605,MA-606,MA-608 \
     --data eval/data/stage6_perf/ --adapters-dir eval/data/stage6_perf/adapters_50/ \
     --warmup-s 120 --out reports/model_r07_stage6_perf.json
   ```
3. Optional int8 CPU quantisation parity (`MA-607`):
   ```bash
   python -m eval.run --part model --ckpt $CKPT_INT8 --device cpu --suites MA-201,MA-202,MA-203,MA-301,MA-302,MA-501 \
     --out reports/model_r07_ma607_int8_cpu.json
   ```
4. Run 2-hour stability soak (`MA-609`, run outside quick CI in dedicated slot):
   ```bash
   python -m eval.run --part model --ckpt $CKPT --suites MA-609 \
     --duration-s 7200 --adapters-dir eval/data/stage6_perf/adapters_50/ \
     --data eval/data/stage6_perf/bench_soak_100.jsonl --out reports/model_r07_ma609_soak.json
   ```
5. Harness assertions:
   - `MA-601`: Record both eager and `torch.compile` modes at `bs=1` and `bs=8`.
   - `MA-602`: Assert `len(runs) == 200`; report `p50`, `p95`, `p99` ms for full 250-token constrained greedy draft.
   - `MA-604`: Linear regression of `kv_allocated_bytes` vs `seq_len ∈ {512, 1024, 2048}`; assert `abs(slope - 22528) / 22528 <= 0.05` (R7).
   - `MA-605`: Measure 50 cold disk→GPU switches and 200 warm GPU-cached pointer swaps (ensure `torch.cuda.synchronize()` around timers); assert warm `p95 < 35.0 ms`.
   - `MA-606`: Compute paired median/p95 overhead with grammar + forbidden masks ON vs OFF.
   - `MA-607`: Assert no gate in A.4–A.7 regresses `> 0.01` vs fp16 GPU baseline.
   - `MA-608`: Run concurrency `c ∈ {1, 4, 8}`; assert `0` OOMs and `tok_s(8) > tok_s(1)`.
   - `MA-609`: Sample RSS, CUDA reserved/allocated MB, and open FDs every 30 s; assert `(mem_end - mem_after_warmup) / mem_after_warmup <= 0.05`.

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

```json
{
  "check_id": "MA-605",
  "title": "Adapter switch time (warm)",
  "part": "model",
  "config": "R7-decayed+gpu_cached_lora",
  "n_units": 200,
  "unit": "switch_event",
  "n_items": 200,
  "excluded": { "count": 0, "reasons": {} },
  "metric": "warm_switch_p95_ms",
  "estimate": 1.84,
  "ci95": [1.72, 2.01],
  "ci_method": "bootstrap_2000",
  "gate": { "type": "upper_bound_below", "value": 35.0 },
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "mode": {
      "warm_gpu_cached": { "n": 200, "estimate": 1.84, "ci95": [1.72, 2.01], "gated": true },
      "cold_disk_load": { "n": 50, "estimate": 42.6, "ci95": [38.9, 46.8], "gated": false }
    }
  },
  "provenance": { "commit": "<sha>", "model_sha256": "<sha256>", "adapter": "50x_r16_all", "knowledge_snapshot": "", "seed": 1337, "hardware": "T4-16GB (demo hardware)", "libs": { "torch": "<ver>", "cuda": "<ver>" } },
  "started_at": "2026-01-01T00:00:00Z",
  "duration_s": 145,
  "raw_output": "reports/raw/MA-605.parquet"
}
```

### Pass/Fail & Stop-Ship Rules
- **Fail / Fix (`S2`):** KV cache > ±5% off theory (indicates GQA/cache bug), warm adapter switch ≥ 35 ms, soak memory growth > 5%, OOM under `c=8`, or int8 CPU regression > 1.0 pt.
- **Flag (`S3`):** Latency regression > 10% vs previous baseline on identical hardware SKU. Always label Colab/T4 outputs `"demo hardware"` per Protocol C.15.
