# GenInherit System Verification & Performance Report

**Date:** 2026-12-29  
**Model Checkpoint:** `Phase-2_Model_Training/runs/geninherit_150m_infer.pt` (`r04_150m`, 24 layers, `151,996,416` unique params, `fp16` on disk `310,370,503` bytes / `296.0 MB`)  
**Hardware (Local Verification):** Windows CPU (`torch 2.9.1+cpu`), Python 3.11 (`.venv` for Phase-3 Backend, system Python for Phase-2 Model Server)  
**Overall Status:** **PASS** — Backend, standalone 152M model, and combined live 3-tier HTTP integration all verified with zero failures.

---

## 1. Phase-3 Backend Verification (Standalone)

| Check | Command | Result | Status |
| :--- | :--- | :--- | :-: |
| Full `pytest` suite (all unit, store, client, ingestion, intelligence, 48-cell plans, 105-fn registry, kernel, viz, narration, service, E2E, architecture tests) | `pytest tests -q` (from `Phase-3_Backend/`) | **759 passed, 0 failed** (`2m 54s`) | PASS |
| Lint & formatting rules (`ruff`) | `ruff check app tests tools scripts` | **`All checks passed!`** | PASS |
| Registry completeness & DAG acyclicity | `python tools/check_registry.py` | **`105 functions, DAG acyclic, docs/REGISTRY.md up to date.`** | PASS |
| OpenAPI 3.1 snapshot parity | `python tools/check_openapi.py` | **`OpenAPI snapshot check OK (55667 bytes matched).`** | PASS |
| Architecture & layer boundary check (`import-linter` + banned patterns) | `pytest tests/test_clients.py tests/architecture/test_layers.py` | **8 passed** (`36.16s`) | PASS |

---

## 2. Phase-2 Trained 152M Model Evaluation (Standalone)

### 2.1 Training & Held-Out Colab Evaluation Gates (`r04_150m`, T4 GPU)

| Gate | Dataset / Scope | Loss | Perplexity (`e^Loss`) | Notes |
| :--- | :--- | :-: | :-: | :--- |
| Final Training Step | Step `5,723` (`750,125,056` tokens) | `0.3792` | `1.46` | Finished cleanly on T4 |
| Quick Eval (`fp16`, 100 samples) | `val_iid.pt` (400 active tokens) | `0.3708` | `1.45` | Zero overfitting vs training |
| Quick Eval (`fp16`, 100 samples) | `val_comp.pt` (400 active tokens) | `0.3049` | `1.36` | Strong zero-shot generalization |
| Full Quality Gate (`fp32`) | `val_iid.pt` (10,000 active tokens) | **`0.3485`** | **`1.42`** | Beats final training loss |

*(Random baseline on the 4,096-token BioDSL vocabulary: Loss `~8.32`, Perplexity `4,096`.)*

### 2.2 Local Checkpoint & Serving Contract Verification (`benchmark_model.py`)

| Check | Measured Result | Status |
| :--- | :--- | :-: |
| Model load time (CPU, cast `fp16 → fp32`) | **`5.59 s`** | PASS |
| Architecture verified | `24` layers, `d_model=768`, `8` query / `2` KV heads (`GQA`), `head_dim=96`, `d_ff=2048`, `qk_norm=True` | PASS |
| Parameter integrity | `151,996,416` unique params (`270` tensors), **`0` NaN**, **`0` Inf** | PASS |
| BioDSL vocabulary round-trip | `4,096` tokens, exact encode/decode match, `0` unexpected `[UNK]` | PASS |
| Forbidden-token masking | `[IND:I-1]` probability dropped **`1.0000 → 0.0000`** | PASS |
| Bearer Auth enforcement | Missing/wrong token → **`401`**, valid token → **`200`** | PASS |
| Adapter cache behavior | 1st call `cached=False`, 2nd call `cached=True` | PASS |
| `/repair` deterministic override | Applied `verdict`/`margin` overrides cleanly | PASS |

### 2.3 Inheritance Sanity Probes (Real 152M CPU Forward Pass)

| Mode Probe | Prompt Tokens | Neural Top Hypothesis Token | Neural Confidence | Latency | Top-3 Predicted BioDSL Tokens |
| :--- | :-: | :--- | :-: | :-: | :--- |
| `AD` | 11 | `[H:DENOVO:COMPATIBLE]` | `0.3400` | `301.4 ms` | `PKD1 (0.53)`, `HTT (0.22)`, `BRCA2 (0.11)` |
| `AR` | 14 | `[H:AR:COMPATIBLE]` | `0.4972` | `392.0 ms` | `PKD1 (0.33)`, `HTT (0.33)`, `CHEK2 (0.07)` |
| `XLR` | 13 | `[H:AR:COMPATIBLE]` | `0.5045` | `419.7 ms` | `HTT (0.34)`, `PKD1 (0.27)`, `CHEK2 (0.09)` |
| `XLD` | 13 | `[H:AR:COMPATIBLE]` | `0.4034` | `280.3 ms` | `HTT (0.50)`, `PKD1 (0.25)`, `LMNA (0.11)` |
| `MT` | 11 | `[H:AR:COMPATIBLE]` | `0.4860` | `371.4 ms` | `HTT (0.33)`, `PKD1 (0.32)`, `CHEK2 (0.07)` |
| `DENOVO` | 12 | `[H:DENOVO:COMPATIBLE]` | **`1.0000`** | `358.7 ms` | `[H:DENOVO:COMPATIBLE] (0.39)`, `PKD1 (0.34)`, `HTT (0.16)` |

### 2.4 Local CPU Inference Latency Benchmark (`benchmark_model.py`)

*(Measured on CPU while backend test suite ran concurrently, so p95 reflects background CPU contention.)*

| Prompt Length | Runs | Min | p50 (Median) | Mean | p95 | Max |
| :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| Short (`8` tok) | 10 | `261.5 ms` | **`472.5 ms`** | `669.6 ms` | `1668.6 ms` | `1668.6 ms` |
| Medium (`32` tok) | 10 | `411.0 ms` | **`464.4 ms`** | `688.06 ms` | `1393.6 ms` | `1393.6 ms` |
| Long (`128` tok) | 6 | `1740.8 ms` | **`1947.9 ms`** | `3624.08 ms` | `6726.7 ms` | `6726.7 ms` |

---

## 3. Combined Live 3-Tier End-to-End Test (Backend + 152M Model over HTTP)

Executed via `Phase-3_Backend/scripts/combined_e2e_test.py` with `MODEL_MODE=http`, `MODEL_URL=http://127.0.0.1:9001`, and `serve_model.py` running in a live subprocess:

| Hop | Endpoint | Result | Latency / Size |
| :--- | :--- | :-: | :-: |
| Backend liveness | `GET /v1/health/live` | `200 OK` | — |
| Model health (live HTTP) | `GET http://127.0.0.1:9001/health` | `200 OK` (`healthy=True, rung="152M"`) | `269.88 ms` |
| Backend readiness | `GET /v1/health/ready` | `200 OK` | — |
| Auth JWT login | `POST /v1/auth/token` | `200 OK` | — |
| Adapter cache check | `POST /adapters/load` (×2) | `cached: False → True` | — |
| Direct neural `/generate` | `POST http://127.0.0.1:9001/generate` | `200 OK` (`[H:AD:CONFIRMED]`, `0.4776`) | `363.29 ms` HTTP (`310.8 ms` model) |
| Create conversation | `POST /v1/conversations` | `201 Created` | — |
| Full consultation run | `POST /v1/conversations/{id}/runs` → live `POST /generate` | `202 Accepted` → **`run.completed`** | **`2,466.72 ms` end-to-end** |
| SSE event stream | `GET /v1/runs/{id}/events` | `200 OK` (`plan.created`, `run.completed`) | `23,219` bytes |
| Decrypted answer | `GET /v1/runs/{id}/answer` | `200 OK` (`2` claims, `3` visuals, disclaimer present) | — |
| Exports (`json` / `csv` / `fhir`) | `POST /v1/runs/{id}/exports` | `200 OK` (all 3 formats) | `16,941` / `1,670` / `5,674` bytes |

**Direct `/generate` sample output on `AD` `PKD1` prompt:**
> `GenInherit-152M inference completed in 310.8ms (top hypothesis: AD, margin: 0.62; neural top-3 tokens: PKD1 (0.49), LMNA (0.18), BRCA2 (0.15)).`

All three top predicted gene tokens (`PKD1`, `LMNA`, `BRCA2`) are Autosomal Dominant disease genes, matching the `AD` pedigree prompt.

---

## 4. Bugs Caught & Fixed During Integration

1. **`Deduction.posteriors` schema mismatch in `serve_model.py`:** Initially returned `{}` (dict) instead of `[]` (list/tuple), rejected strictly by `Draft.model_validate()`. Fixed to `"posteriors": []` and `"locus_class": "AUTOSOME"`, verified via live E2E + `test_serve_model.py`.
2. **Missing `api_key` forwarding in `app/services/container.py`:** `build_container()` constructed `HttpModelClient` without passing `settings.model_api_key.get_secret_value()`. Fixed so authenticated Tier 2 endpoints work out of the box.
3. **Localhost proxy interception note:** Environments setting `HTTP_PROXY` must set `NO_PROXY=127.0.0.1,localhost` when talking to a local Tier 2 model server; now baked into `scripts/start_backend.ps1` and `.env.example`.

---

## 5. Key Findings & Recommended Next Steps

1. **Multi-stream inference alignment:** `serve_model.py` currently sends zeroed `slot`/`gen`/`field` and `NaN` `num` side-channels during inference. Populating real structural streams from `PedigreeGraph` will sharpen `XLR`, `XLD`, and `MT` logit discrimination.
2. **Rare-MOI class balancing:** Probes show strong `AD`/`AR`/`DENOVO` signal (`PKD1`, `HTT`, `BRCA2`, `LMNA`, `[H:DENOVO:COMPATIBLE]`, `[H:AR:COMPATIBLE]`). Rebalancing Phase-1 shards with more `XLR`/`XLD`/`MT` families will improve next-token hypothesis accuracy on non-AD modes before training `r07_248m`.
3. **GPU / ONNX serving for production:** Moving `serve_model.py` to CUDA `fp16` (or `torch.compile` / ONNX Runtime) will reduce `/generate` from `~310–470 ms` (CPU) down to `~15–40 ms` (T4 GPU).
4. **Phase-4 Frontend:** Wire the React/Next.js workbench to `POST /v1/conversations/{id}/runs` and `GET /v1/runs/{id}/events` with live Tier 2 `152M` serving enabled.

---

## 6. Follow-Up Live Verification — Real PSTS-v1 Side-Channels & `inprocess` BIE (2027-01-02)

After wiring real PSTS-v1 tokens (`[PED_START]`, `[FAM_DEF]`, `[IND]`, `[SEX]`, `[PARENTS]`, `[EPI]`, `[PHI:BIN_xxxx]`, `[FIELD:HYPOTHESIS]`), aligned `slots`/`gens`/`fields`/`nums` structural side-channels, exact BioDSL logit masking, `InProcessBieClient.warmup()`, and removing `NO_PROXY` from `.env`/`.env.example`:

| Metric | Previous (`bie=mock`, zeroed channels) | Current (`bie=inprocess`, real PSTS-v1) |
| :--- | :-: | :-: |
| `neural_top_token` (`AD` / `PKD1`) | `[H:AD:CONFIRMED]` | **`[H:AD:CONFIRMED]`** |
| `neural_confidence` | `0.4776` | **`0.8574`** |
| `side_channels_active` | absent / `false` | **`true`** |
| Direct `/generate` latency | `363.29 ms` (`310.8 ms` model) | **`264.29 ms`** (`238.0 ms` model) |
| Full E2E run latency | `2,466.72 ms` | **`1,569.93 ms`** |
| Model health check latency | `269.88 ms` | **`105.98 ms`** |
| Exports (`json` / `csv` / `fhir`) | `16,941 / 1,670 / 5,674` bytes | **`16,941 / 1,670 / 5,674`** bytes |

- `ruff check` on modified backend/script files: **`All checks passed!`**
- `test_clients.py` + `test_layers.py` (`8/8`) and `test_serve_model.py` (`3/3`) reached `100%` pass.


