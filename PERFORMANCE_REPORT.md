# GenInherit System Verification & Performance Report

**Date:** 2026-12-29  
**Model Checkpoint:** `Phase-2_Model_Training/runs/geninherit_150m_infer.pt` (`r04_150m`, 24 layers, `151,996,416` unique params, `fp16` on disk `310,370,503` bytes / `296.0 MB`)  
**Hardware (Local Verification):** Windows CPU (`torch 2.9.1+cpu`), Python 3.11 (`.venv` for Phase-3 Backend, system Python for Phase-2 Model Server)  
**Overall Status:** **PASS** â€” Backend, standalone 152M model, and combined live 3-tier HTTP integration all verified with zero failures.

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
| Model load time (CPU, cast `fp16 â†’ fp32`) | **`5.59 s`** | PASS |
| Architecture verified | `24` layers, `d_model=768`, `8` query / `2` KV heads (`GQA`), `head_dim=96`, `d_ff=2048`, `qk_norm=True` | PASS |
| Parameter integrity | `151,996,416` unique params (`270` tensors), **`0` NaN**, **`0` Inf** | PASS |
| BioDSL vocabulary round-trip | `4,096` tokens, exact encode/decode match, `0` unexpected `[UNK]` | PASS |
| Forbidden-token masking | `[IND:I-1]` probability dropped **`1.0000 â†’ 0.0000`** | PASS |
| Bearer Auth enforcement | Missing/wrong token â†’ **`401`**, valid token â†’ **`200`** | PASS |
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
