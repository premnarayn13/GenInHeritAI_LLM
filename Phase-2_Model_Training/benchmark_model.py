"""
GenInherit - Phase 2: Complete Model Verification & Performance Benchmark
Tests the trained GenInherit-152M checkpoint (geninherit_150m_infer.pt) and
serve_model.py HTTP contract end-to-end:
  1. Checkpoint integrity (tensor shapes, unique params, zero NaN/Inf)
  2. BioDSL 4,096-token vocabulary round-trip check
  3. Biological inheritance probes (AD, AR, XLR, XLD, MT, DENOVO)
  4. Latency percentiles (min, p50, mean, p95, max ms) by sequence length
  5. Forbidden-token masking enforcement
  6. Bearer auth, adapter caching, and /repair override contract

Usage:
    python Phase-2_Model_Training/benchmark_model.py \
        --checkpoint Phase-2_Model_Training/runs/geninherit_150m_infer.pt \
        --out Phase-2_Model_Training/runs/model_benchmark_report.json
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
import time
from pathlib import Path
from typing import Any

import torch
import torch.nn.functional as F
from fastapi.testclient import TestClient

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from serve_model import GenerateIn, ModelRuntime, create_app  # noqa: E402


def _percentile(values: list[float], pct: float) -> float:
    ordered = sorted(values)
    idx = min(len(ordered) - 1, max(0, int(math.ceil((pct / 100.0) * len(ordered))) - 1))
    return round(ordered[idx], 2)


def check_weight_integrity(runtime: ModelRuntime) -> dict[str, Any]:
    nan_tensors: list[str] = []
    inf_tensors: list[str] = []
    total_tensors = 0
    for name, param in runtime.model.named_parameters():
        total_tensors += 1
        if torch.isnan(param).any().item():
            nan_tensors.append(name)
        if torch.isinf(param).any().item():
            inf_tensors.append(name)
    assert not nan_tensors, f"NaN weights detected: {nan_tensors}"
    assert not inf_tensors, f"Inf weights detected: {inf_tensors}"
    return {
        "rung": runtime.rung_label,
        "layers": runtime.cfg.n_layers,
        "d_model": runtime.cfg.d_model,
        "n_heads": runtime.cfg.n_heads,
        "n_kv_heads": runtime.cfg.n_kv_heads,
        "unique_params": runtime.unique_params,
        "param_tensors": total_tensors,
        "device": str(runtime.device),
        "nan_tensors": len(nan_tensors),
        "inf_tensors": len(inf_tensors),
    }


def check_vocab_roundtrip(runtime: ModelRuntime) -> dict[str, Any]:
    assert len(runtime.vocab) == 4096, f"Expected 4096 tokens, got {len(runtime.vocab)}"
    sample = (
        "[PED_START] [FAM_DEF] [IND:I-1] [SEX:M] BRCA1 [EPI:VERIFIED_PRESENT] "
        "[IND:II-1] [SEX:F] [H:AD:COMPATIBLE] [PED_END]"
    )
    toks = sample.split()
    ids = [runtime.vocab.get(t, runtime.unk_id) for t in toks]
    decoded = [runtime.inv_vocab[i] for i in ids]
    assert toks == decoded, f"Round-trip mismatch: {toks} != {decoded}"
    assert runtime.unk_id not in ids, "Unexpected [UNK] in known BioDSL sample"
    return {"vocab_size": len(runtime.vocab), "roundtrip_passed": True, "sample_tokens": len(toks)}


def run_inheritance_probes(runtime: ModelRuntime) -> list[dict[str, Any]]:
    probes = [
        ("AD", "[PED_START] [IND:I-1] [SEX:M] [EPI:VERIFIED_PRESENT] [IND:II-1] [SEX:M] [EPI:VERIFIED_PRESENT] [H:AD:COMPATIBLE] [H:AR:IMPOSSIBLE] [H:XLR:IMPOSSIBLE]"),
        ("AR", "[PED_START] [CONSANGUINEOUS] [IND:I-1] [SEX:M] [EPI:VERIFIED_ABSENT] [IND:I-2] [SEX:F] [EPI:VERIFIED_ABSENT] [IND:II-1] [SEX:F] [EPI:VERIFIED_PRESENT] [H:AR:COMPATIBLE] [H:AD:IMPOSSIBLE]"),
        ("XLR", "[PED_START] [IND:I-1] [SEX:M] [EPI:VERIFIED_PRESENT] [IND:II-1] [SEX:F] [EPI:VERIFIED_ABSENT] [IND:III-1] [SEX:M] [EPI:VERIFIED_PRESENT] [H:XLR:COMPATIBLE] [H:AD:IMPOSSIBLE]"),
        ("XLD", "[PED_START] [IND:I-1] [SEX:M] [EPI:VERIFIED_PRESENT] [IND:II-1] [SEX:F] [EPI:VERIFIED_PRESENT] [IND:II-2] [SEX:M] [EPI:VERIFIED_ABSENT] [H:XLD:COMPATIBLE] [H:YL:IMPOSSIBLE]"),
        ("MT", "[PED_START] [CLASS:MITOCHONDRIAL] [IND:I-2] [SEX:F] [EPI:VERIFIED_PRESENT] [IND:II-1] [SEX:M] [EPI:VERIFIED_PRESENT] [H:MT:COMPATIBLE] [H:AD:IMPOSSIBLE]"),
        ("DENOVO", "[PED_START] [IND:I-1] [SEX:M] [EPI:VERIFIED_ABSENT] [IND:I-2] [SEX:F] [EPI:VERIFIED_ABSENT] [IND:II-1] [SEX:F] [EPI:VERIFIED_PRESENT] [H:DENOVO:COMPATIBLE]"),
    ]
    results: list[dict[str, Any]] = []
    for mode, prompt in probes:
        req = GenerateIn(prompt_tokens=prompt, side_channels={"top_hypothesis": mode, "margin": 0.55})
        out = runtime.infer(req)
        conc = out["deduction"]["conclusion"]
        assert not out["forbidden_token_violations"], f"Violations on {mode}: {out['forbidden_token_violations']}"
        assert not math.isnan(conc["neural_confidence"]), f"NaN confidence on {mode}"
        results.append(
            {
                "mode": mode,
                "prompt_len_tokens": len(prompt.split()) + 1,
                "neural_top_token": conc["neural_top_token"],
                "neural_confidence": conc["neural_confidence"],
                "inference_ms": conc["inference_ms"],
                "raw_text": out["raw_text"],
            }
        )
    return results


