# Phase 2 — GenInherit Model Training & Serving

Progressive-growth decoder-only Transformer (`RMSNorm`, `RoPE`, `GQA`, `QK-norm`, `SwiGLU`, multi-stream structural embeddings, and Fourier numeric projection) trained on BioDSL 4,096-token clinical pedigree shards.

## Trained Model Ladder

| Config | Layers | Params | Checkpoint (`fp32 + AdamW`) | Inference (`fp16`) |
| :--- | :-: | :-: | :-: | :-: |
| `configs/r00_30m.yaml` | 4 | 28.1M | ~322 MB | ~54 MB |
| `configs/r01_55m.yaml` | 8 | 52.9M | ~605 MB | ~101 MB |
| `configs/r02_84m.yaml` | 12 | 84M | ~960 MB | ~160 MB |
| `configs/r03_115m.yaml` | 18 | 114.8M | ~1.28 GB | ~219 MB |
| `configs/r04_150m.yaml` | 24 | **152.0M** | ~1.70 GB | **~296 MB** |
| `configs/r07_248m.yaml` | 22 | 248.1M | ~2.8–3.0 GB | ~473 MB |

## Quick Commands

```powershell
# 1. Export inference-only weights (strips AdamW optimizer state)
python scripts/export_inference_weights.py --src runs/r04_150m/geninherit_r04_150m_end.pt --dst runs/geninherit_150m_infer.pt

# 2. Evaluate quality gates on held-out shards
python run_eval_gates.py --checkpoint runs/r04_150m/geninherit_r04_150m_end.pt --data_dir data/shards_v2

# 3. Run standalone model verification & latency benchmark
python benchmark_model.py --checkpoint runs/geninherit_150m_infer.pt

# 4. Serve the 152M model for Phase-3 Backend (Tier 2 HTTP API)
.\scripts\start_model_server.ps1
```

## HTTP Endpoints (`serve_model.py`)
- `GET /health` — returns `{"healthy": true, "rung": "152M", "loaded_adapters": N}`
- `POST /adapters/load` — loads/caches family adapter handle
- `POST /generate` — runs real `GenInheritBase` forward pass with forbidden-token masking
- `POST /repair` — applies deterministic Tier 1 BIE overrides

Checkpoints (`*.pt`) and `runs/` are gitignored.

