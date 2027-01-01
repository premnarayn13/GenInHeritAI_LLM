# 16 — E2E Performance, Concurrency & Rung Trade-Offs (`SY-1101`–`SY-1107`)

> **Binding protocol reference:** `GenInherit_Evaluation_and_Testing_Protocol.md` §0.3 (isolation, 2-min thermal warm-up, hardware manifest), §A.8 (`MA-601`–`MA-609`), §A.9 (`MA-706`), §B.15 (`BE-1201`–`BE-1210`), §C.2 (`SC-6`), §C.7 (`SY-407`), §C.15 (`SY-1101`–`SY-1107`), Appendix 2.
> **Configuration:** `SC-6` (**real BIE + real model rung + template narrator under load**; external narrator excluded from headline latency budget).
> **Hardware labelling rule:** Record exact GPU/CPU/RAM/`nvidia-smi`/driver/CUDA in every table; **Colab-class results MUST be labelled `"demo hardware"`**.

---

## 1. Scope & Check IDs

Measures end-to-end real-model latency breakdown, concurrency scaling up to 20 simultaneous users, 50-family alternating FamilyLoRA adapter switching, R1/R3/R5/R7 cost-quality trade-offs, quick/standard/deep mode delta, resource profiles, and a 4-hour soak with live ledger ingestion & commits.

| Check ID | Scenario (`SC-6`) | Key Metrics | Target (baseline-replaced after 1st run) | Sev |
| :-: | :--- | :--- | :--- | :-: |
| `SY-1101` | Single-user latency per intent & role | p50/p95 time-to-first-SSE-event, time-to-answer; share in model / BIE / DB / narrator | First event **≤ 300 ms**; answer p95 **≤ 10 s** (no ext. narrator) | S2 |
| `SY-1102` | Concurrency ladder (`1, 5, 10, 20` users) | Throughput (req/s), p95 latency, GPU util %, queue wait time | Sub-linear latency growth until saturation; **0 errors** before admission bound | S2 |
| `SY-1103` | Adapter behaviour (cold, warm, 50 alternating) | Cold load ms, warm GPU-cache switch ms, RSS/VRAM drift over 50 families | Warm switch **< 35 ms** (verify); **0% memory growth** | S2 |
| `SY-1104` | Rung comparison (`R1, R3, R5, R7`) | Same workload across 4 rungs: answer score, ECE, p95 latency, VRAM | Complete latency-quality table to pick deployment rung | S2 |
| `SY-1105` | Deep-mode cost (`quick / standard / deep`) | Δ latency vs Δ answer score on simple vs complex families (`SY-407`) | Deep mode adds measurable score on complex families (else remove/gate) | S2 |
| `SY-1106` | Resource profile | Peak GPU VRAM, CPU %, host RAM, DB conns per concurrent run | Within declared capacity plan; KV cache within 5% of theory (22.5 KB/tok @ R7) | S2 |
| `SY-1107` | 4-hour soak + periodic ingestion/commits | RSS/VRAM growth, open FD/DB handles, p95 latency drift, cache hit rate | **No metric drifts > 5%** across 4 hours; 0 leaked handles | S2 |

> Note: Minor latency regression `< 10%` vs stored baseline is **S3** (`§0.1`); regression `> 10%` fails the build (`§B.15`). Never mix timings across different hardware or configurations in one table (`§C.2`).

---

## 2. Exact Demo Data Requirements

| Slice | Check ID(s) | Exact Records to Insert | Workload & Distribution | Controls / Warm-Up |
| :--- | :-: | :--- | :--- | :--- |
| `sys_load_single` | `SY-1101` | **480 timed requests** = **10 reps × 48 (role × intent) cells** across **96 families** (8/24/70 members) | Includes 32 small (8 ppl), 32 medium (24 ppl), 32 large (70 ppl) families | 2-minute thermal warm-up excluded from stats (`§0.3`); 10 warm-up calls discarded |
| `sys_load_ladder` | `SY-1102`, `SY-1106` | **200 families** + **stream of 1,200 requests** matching production **40 / 30 / 20 / 10 intent mix** | 5 min steady state per step (`1, 5, 10, 20` virtual users) + 2 min warm-up | Verify zero concurrent GPU jobs on host via `nvidia-smi` before start |
| `sys_load_adapters` | `SY-1103` | **50 distinct families** × **1 trained FamilyLoRA adapter each** (`ADPT-001:v1`..`ADPT-050:v1`) + **500 alternating queries** | Round-robin + Zipf alternating access; measure 50 cold loads (cleared cache) + 450 warm switches | Positive check: assert each switched response uses the target family's adapter hash (`X-Adapter-Id`) |
| `sys_load_rungs` | `SY-1104` | **Fixed 400-question benchmark slice** (200 families × 2 Qs) replayed identically on **R1, R3, R5, R7** | Stratified across L1–L6, complete + incomplete data, 8/24/70 family sizes | Identical seed, prompt set, temperature=0, batch=1 (plus serving-batch check) |
| `sys_load_modes` | `SY-1105` | **240 questions** (`120` simple single-locus + `120` complex loops/special-mech/conflicting labs) × **3 modes** = **720 runs** | `quick` (5-fn cap), `standard` (5–8 cap), `deep` (up to 12 cap) | Measure both score delta (`C.5.1`) and wall-clock delta per stratum |
| `sys_load_soak_4h` | `SY-1107` | **4-hour continuous stream** (~8–12 concurrent users, ~14,400 runs) + **1 ingestion & commit every 10 min** (24 commits) | 40/30/20/10 intent mix across 200 rotating families + periodic cache invalidations | Sample GPU VRAM, RSS, open FDs, DB pool count, p95 latency every **60 s** (240 points) |
| **TOTAL** | **`SY-1101`–`1107`** | **~250 families, 50 FamilyLoRA adapters, ~17,500 timed executions** | **Production 40/30/20/10 intent mix, 8/24/70 sizes, all 4 roles** | **Zero external narrator in headline SC-6 budget** |

---

## 3. Copy-Pasteable Demo Data Generation Prompt

```text
Generate the deterministic load-test dataset `sys_load_v1` for GenInherit Part C performance checks SY-1101 through SY-1107.

Output files into `eval/fixtures/sys_load/`:
1. `single_48cell_480.jsonl` — 10 distinct questions per (role x intent) cell (4 x 12 x 10 = 480 requests) balanced across 8-, 24-, and 70-member families.
2. `ladder_mix_1200.jsonl` — 1,200 requests following the exact intent mix: 40% primary reasoning (T03/T05), 30% lookups/reads (T01/T02), 20% verification/analysis (T06-T08), 10% visuals/exports/what-if (T09-T12).
3. `adapter_50fam_500q.jsonl` — 500 alternating queries across 50 adapter-enabled families (`FAM-ADPT-001`..`FAM-ADPT-050`), specifying both `cold_phase` (first 50) and `warm_phase` (next 450 in alternating non-repeating order so LRU eviction pressure is tested).
4. `rung_compare_400.jsonl` — 400 scored questions with BIE gold answers for apples-to-apples R1/R3/R5/R7 evaluation.
5. `mode_compare_240.jsonl` — 120 simple + 120 complex (consanguinity/mosaic/UPD/conflict) questions with gold answers, intended to run under `mode in ["quick", "standard", "deep"]`.
6. `soak_ingest_patches_24.json` — 24 valid incremental ledger commits (1 every 10 minutes for 4h) plus `k6` / `locust` scenario config `soak_4h.yaml`.

Rules:
- Every request MUST carry `family_size_bucket` (`8`, `24`, `70`), `role`, `intent`, `mode`, `adapter_id`, and `expected_plan_size_range`.
- Include exact `max_tokens` budget hints so decode-latency comparisons across rungs R1/R3/R5/R7 measure equivalent output lengths.
- Zero external narrator calls in `SC-6` configs; set `narrator_mode: "template"`.
```

---

## 4. Concrete Insertion Payload / Script Example

**k6 / runner profile (`eval/fixtures/sys_load/sc6_profiles.yaml`):**

```yaml
campaign: sys_load_v1
config: SC-6
hardware_label: "A100-40GB-PCIe"   # Change to "demo hardware" on Colab-class GPUs
warm_up_s: 120
isolate_gpu_check: true
narrator_mode: template

profiles:
  SY-1101:
    dataset: eval/fixtures/sys_load/single_48cell_480.jsonl
    concurrency: 1
    targets: {ttfe_p95_ms: 300, answer_p95_ms: 10000}
  SY-1102:
    dataset: eval/fixtures/sys_load/ladder_mix_1200.jsonl
    stages:
      - {users: 1, duration_s: 300}
      - {users: 5, duration_s: 300}
      - {users: 10, duration_s: 300}
      - {users: 20, duration_s: 300}
    admission_bound: {running: 32, queued: 256}
  SY-1103:
    dataset: eval/fixtures/sys_load/adapter_50fam_500q.jsonl
    adapter_count: 50
    warm_cache_slots: 50
    target_warm_switch_ms: 35
  SY-1107:
    duration_s: 14400
    users: 10
    ingest_interval_s: 600
    max_drift_pct: 5.0
```

**Adapter-switch query entry (`eval/fixtures/sys_load/adapter_50fam_500q.jsonl`):**

```json
{"seq": 51, "phase": "warm_phase", "family_id": "FAM-ADPT-017", "adapter_id": "ADPT-017:v1", "role": "clinician", "intent": "T03", "question": "Summarize variant evidence for proband II-1."}
```

### `SY-1104` Rung Trade-Off & `SY-1106` Resource Profile Recording Templates

| Rung | Params | Answer Score (`C.5.1`) | ECE (`SY-503`) | TTFE p95 (ms) | Answer p95 (s) | VRAM (GB) | KV / tok (KB) | Recommended? |
| :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| `R1` | 82M | `[ __._ ]` | `[ _.__ ]` | `[ ___ ]` | `[ _.__ ]` | `[ _._ ]` | `[ _._ ]` | `[ ]` |
| `R3` | 148M | `[ __._ ]` | `[ _.__ ]` | `[ ___ ]` | `[ _.__ ]` | `[ _._ ]` | `[ _._ ]` | `[ ]` |
| `R5` | 204M | `[ __._ ]` | `[ _.__ ]` | `[ ___ ]` | `[ _.__ ]` | `[ _._ ]` | `[ _._ ]` | `[ ]` |
| `R7` | 248M | `[ __._ ]` | `[ _.__ ]` | `[ ___ ]` | `[ _.__ ]` | `[ _._ ]` | `~22.5*` | `[ ]` |

\* Verify measured R7 KV cache per token within `±5%` of `22.5 KB/token` (`MA-604`).

| `SY-1105` Mode | Plan Cap | Simple Δ Score | Simple p95 (s) | Complex Δ Score | Complex p95 (s) | Keep Mode? |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| `quick` | `5` | baseline | `[ _._ ]` | `[ -_._ ]` | `[ _._ ]` | `[ ]` |
| `standard` | `5–8` | `[ +_._ ]` | `[ _._ ]` | baseline | `[ _._ ]` | `[ ]` |
| `deep` | `≤12` | `[ +_._ ]` | `[ _._ ]` | `[ +_._ ]` | `[ _._ ]` | `[ ]` |

**`SY-1107` 4-hour soak sampling record (1 line / 60 s = 240 rows):**
```json
{"minute": 180, "rss_mb": 4210, "vram_mb": 14820, "open_fds": 142, "db_pool_in_use": 7, "p95_ms": 3910, "cache_hit_rate": 0.78, "commits_completed": 18}
```

---

## 5. Step-by-Step Testing Procedure & Commands

1. **Capture environment manifest & confirm idle GPU** (`§0.3`):
   ```bash
   python -m eval.env.capture --check-gpu-idle --out reports/raw/sc6_env_manifest.json
   ```
2. **Run `SY-1101`, `SY-1102`, `SY-1103`, `SY-1105`, `SY-1106` on candidate rung (`R7`):**
   ```bash
   python -m eval.run --part system --config SC-6 --rung R7 \
     --suites SY-1101,SY-1102,SY-1103,SY-1105,SY-1106 \
     --profile eval/fixtures/sys_load/sc6_profiles.yaml \
     --out reports/system_r07_perf.json
   ```
3. **Run 4-rung trade-off matrix (`SY-1104`):**
   ```bash
   for RUNG in R1 R3 R5 R7; do
     python -m eval.run --part system --config SC-6 --rung "$RUNG" --suites SY-1104 \
       --dataset eval/fixtures/sys_load/rung_compare_400.jsonl \
       --out "reports/raw/SY-1104_${RUNG}.json"
   done
   python -m eval.tools.rung_tradeoff_table --inputs reports/raw/SY-1104_*.json --out reports/SY-1104_table.md
   ```
4. **Run 4-hour soak (`SY-1107`)** (run overnight/dedicated window — do not share GPU):
   ```bash
   python -m eval.run --part system --config SC-6 --rung R7 --suites SY-1107 \
     --profile eval/fixtures/sys_load/sc6_profiles.yaml \
     --out reports/system_r07_soak4h.json
   ```
5. **Assertions checked automatically:**
   - `SY-1101`: per-step trace breakdown sums `model + bie + db + cache + orchestrator + sse ≈ total` (unattributed `< 5%`); `ttfe_p95 <= 300 ms`, `answer_p95 <= 10,000 ms`.
   - `SY-1102`: zero HTTP `5xx` or timeouts across `1/5/10/20` users below admission bound; plot throughput vs p95 curve.
   - `SY-1103`: measure `cold_load_p50/p95`, `warm_switch_p50/p95` (`< 35 ms`), slope of RSS/VRAM over 500 switches `≈ 0`.
   - `SY-1105`: verify `deep_score_complex - standard_score_complex` > 0 (with paired CI); document if `quick` dominates simple intents.
   - `SY-1106`: compare measured KV cache per token against R7 theoretical `22.5 KB/token` (within `±5%`).
   - `SY-1107`: linear-trend check between first 30 min and last 30 min: `VRAM`, `RSS`, `open_fds`, `db_pool_in_use`, and `p95_latency` each drift `≤ 5%`.
6. **Evaluate gates:**
   ```bash
   python -m eval.gates --report reports/system_r07_perf.json --gate-table docs/gates.frozen.yaml
   ```

---

## 6. Expected Output JSON Result Record & Pass/Fail Rules

Matches Appendix 2 schema (with latency breakdown under `strata`):

```json
{
  "check_id": "SY-1101",
  "title": "Single-user end-to-end latency (SC-6)",
  "part": "system",
  "config": "SC-6+R7-decayed",
  "n_units": 96,
  "unit": "family",
  "n_items": 480,
  "excluded": {"count": 0, "reasons": {}},
  "metric": "answer_p95_ms",
  "estimate": 3840.0,
  "ci95": [3620.0, 4110.0],
  "ci_method": "cluster_bootstrap_2000_seed_1337",
  "gate": {"type": "estimate_at_most", "value": 10000.0},
  "passed": true,
  "severity_if_failed": "S2",
  "strata": {
    "ttfe_p95_ms": {"estimate": 168.0, "target": 300.0},
    "time_share_pct": {"model": 64.2, "bie": 21.5, "db": 6.1, "orchestrator": 5.4, "narrator_template": 2.8}
  },
  "provenance": {
    "commit": "<git_sha>",
    "model_sha256": "<sha256>",
    "adapter": "none",
    "knowledge_snapshot": "ks_2026_11",
    "seed": 1337,
    "hardware": "A100-40GB-PCIe",
    "libs": {"torch": "2.4.1", "cuda": "12.4"}
  },
  "started_at": "2026-12-05T02:00:00Z",
  "duration_s": 1920,
  "raw_output": "reports/raw/SY-1101.parquet"
}
```

**Pass / Fail & Stop-Ship Rules:**
- **STOP-SHIP (S0/S1):** Any adapter cross-contamination discovered in `SY-1103` (wrong `X-Adapter-Id` served), any OOM crash under normal load, or any unlabelled Colab/demo-hardware number presented as production capacity.
- **Performance Gate Miss (S2):** `ttfe_p95 > 300 ms`, `answer_p95 > 10 s` (without ext. narrator), `warm_adapter_switch_ms >= 35 ms`, any `SY-1107` soak drift `> 5%`, or `SY-1105` deep mode adding latency with zero score gain on complex families (requires tuning, removing deep mode, or written waiver).
- **Regression rule (`§B.15`):** Any metric regressing `> 10%` vs stored baseline fails CI; `< 10%` logs as `S3` backlog item.
- **Hardware disclosure:** Always publish `nvidia-smi` + `pip freeze` alongside `SY-1104` rung tables; do not compare R1 on GPU X with R7 on GPU Y.
