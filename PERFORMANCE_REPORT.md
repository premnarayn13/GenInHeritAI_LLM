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
