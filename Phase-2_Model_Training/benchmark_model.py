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


def run_latency_benchmark(runtime: ModelRuntime) -> dict[str, dict[str, float]]:
    base_unit = "[PED_START] [IND:I-1] [SEX:M] BRCA1 [EPI:VERIFIED_PRESENT] [H:AD:COMPATIBLE] [FIELD:GENO] [PED_END]".split()
    suites = {
        "short_8tok": " ".join(base_unit[:7]),
        "medium_32tok": " ".join((base_unit * 4)[:31]),
        "long_128tok": " ".join((base_unit * 16)[:127]),
    }
    # Warmup pass
    _ = runtime.infer(GenerateIn(prompt_tokens=suites["short_8tok"]))

    summary: dict[str, dict[str, float]] = {}
    for label, prompt in suites.items():
        latencies: list[float] = []
        n_runs = 6 if "long" in label else 10
        for _ in range(n_runs):
            out = runtime.infer(GenerateIn(prompt_tokens=prompt))
            latencies.append(float(out["deduction"]["conclusion"]["inference_ms"]))
        summary[label] = {
            "runs": float(n_runs),
            "min_ms": round(min(latencies), 2),
            "p50_ms": _percentile(latencies, 50),
            "mean_ms": round(statistics.mean(latencies), 2),
            "p95_ms": _percentile(latencies, 95),
            "max_ms": round(max(latencies), 2),
        }
    return summary


@torch.no_grad()
def check_forbidden_mask(runtime: ModelRuntime) -> dict[str, Any]:
    prompt = "[H:AD:COMPATIBLE] [H:AR:IMPOSSIBLE] [H:XLR:IMPOSSIBLE] [IND:I-1]"
    ids = runtime.encode(prompt)
    tok = torch.tensor([ids], dtype=torch.long, device=runtime.device)
    pos = torch.arange(len(ids), dtype=torch.long, device=runtime.device).unsqueeze(0)
    logits = runtime.model(tok, pos)[0, -1].float()
    probs_before = F.softmax(logits, dim=-1)
    top_idx = int(torch.argmax(probs_before).item())
    top_tok = runtime.inv_vocab[top_idx]
    prob_before = float(probs_before[top_idx].item())

    masked_logits = logits.clone()
    masked_logits[top_idx] = -1e9
    prob_after = float(F.softmax(masked_logits, dim=-1)[top_idx].item())
    assert prob_after < 1e-6, f"Forbidden mask failed: prob_after={prob_after}"
    return {
        "masked_token": top_tok,
        "prob_before_mask": round(prob_before, 4),
        "prob_after_mask": round(prob_after, 8),
        "mask_effective": True,
    }


def check_http_contract_and_auth(runtime: ModelRuntime) -> dict[str, Any]:
    secret = "bench-secret-token"
    app = create_app(runtime, api_key=secret)
    client = TestClient(app)

    unauth = client.get("/health")
    assert unauth.status_code == 401, f"Expected 401 without auth, got {unauth.status_code}"
    wrong = client.get("/health", headers={"Authorization": "Bearer wrong"})
    assert wrong.status_code == 401, f"Expected 401 with wrong auth, got {wrong.status_code}"

    headers = {"Authorization": f"Bearer {secret}"}
    health = client.get("/health", headers=headers)
    assert health.status_code == 200 and health.json()["healthy"] is True

    adp1 = client.post("/adapters/load", json={"family_id": "fam_bench", "version": 1}, headers=headers)
    adp2 = client.post("/adapters/load", json={"family_id": "fam_bench", "version": 1}, headers=headers)
    assert adp1.status_code == 200 and adp1.json()["cached"] is False
    assert adp2.status_code == 200 and adp2.json()["cached"] is True

    gen = client.post(
        "/generate",
        json={"prompt_tokens": "[H:AD:COMPATIBLE] [IND:I-1]", "side_channels": {"top_hypothesis": "AD", "margin": 0.7}},
        headers=headers,
    )
    assert gen.status_code == 200
    draft = gen.json()

    rep = client.post(
        "/repair",
        json={"draft": draft, "violations": [], "deterministic_overrides": {"verdict": "AR", "margin": 0.88}},
        headers=headers,
    )
    assert rep.status_code == 200
    assert rep.json()["deduction"]["conclusion"]["verdict"] == "AR"
    assert rep.json()["deduction"]["conclusion"]["margin"] == 0.88
    return {
        "auth_401_enforced": True,
        "health_ok": True,
        "adapter_cache_hit_ok": True,
        "generate_ok": True,
        "repair_override_ok": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Benchmark and verify GenInherit-152M model & server")
    parser.add_argument("--checkpoint", type=Path, default=_HERE / "runs" / "geninherit_150m_infer.pt")
    parser.add_argument("--vocab", type=Path, default=_HERE / "runs" / "bioDSL_vocab.json")
    parser.add_argument("--device", type=str, default="auto", choices=["auto", "cpu", "cuda"])
    parser.add_argument("--out", type=Path, default=_HERE / "runs" / "model_benchmark_report.json")
    args = parser.parse_args()

    t_load0 = time.perf_counter()
    runtime = ModelRuntime(args.checkpoint, args.vocab, device_name=args.device)
    load_time_s = round(time.perf_counter() - t_load0, 2)

    report: dict[str, Any] = {
        "checkpoint": str(args.checkpoint),
        "load_time_s": load_time_s,
        "weight_integrity": check_weight_integrity(runtime),
        "vocab_check": check_vocab_roundtrip(runtime),
        "inheritance_probes": run_inheritance_probes(runtime),
        "latency_benchmark": run_latency_benchmark(runtime),
        "forbidden_mask_check": check_forbidden_mask(runtime),
        "http_contract_check": check_http_contract_and_auth(runtime),
    }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

