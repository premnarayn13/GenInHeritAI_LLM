# GenInherit AI — Implementation Workspace

End-to-end clinical genomic reasoning platform organized in three phases:

| Folder | Role | Key Entrypoints |
| :--- | :--- | :--- |
| `Phase-1_Data_Preparation/` | Raw dataset download, synthetic pedigree generation (24 genes, AD/AR/XLR/XLD/MT/de novo), BioDSL 4,096-token vocabulary builder, binary shard packer | `run_phase1_pipeline.py`, `03_build_biodsl_tokenizer.py` |
| `Phase-2_Model_Training/` | Progressive depth growth (`30M → 55M → 84M → 115M → 152M`), Colab-resilient trainer, quality gates, `fp16` exporter, **Tier 2 FastAPI model server**, and benchmark suite | `train_base.py`, `grow_and_train.py`, `serve_model.py`, `benchmark_model.py` |
| `Phase-3_Backend/` | Production three-tier FastAPI backend (105 registered functions, 48 role×intent plans, P01–P16 detectors, NSGC pedigree layout, FHIR R4 export, encrypted SQLAlchemy store, SSE streaming, JWT/RBAC, OpenTelemetry hooks) | `app/main.py`, `scripts/start_backend.ps1`, `scripts/combined_e2e_test.py` |

## Run the Full Stack Locally

**Terminal 1 — Tier 2 152M Model Server (system Python with PyTorch):**
```powershell
.\Phase-2_Model_Training\scripts\start_model_server.ps1
```

**Terminal 2 — Phase-3 Backend (`.venv`, wired to `http://127.0.0.1:9000`):**
```powershell
.\Phase-3_Backend\scripts\start_backend.ps1
```

See [PERFORMANCE_REPORT.md](./PERFORMANCE_REPORT.md) for verified backend, standalone 152M model, and combined live end-to-end test results.
