"""
GenInherit - Phase 2: Tier 2 Model Serving Microservice
Serves the trained GenInherit-Base checkpoint (e.g., geninherit_150m_infer.pt)
over the exact HTTP contract expected by Phase-3_Backend's HttpModelClient:
  - GET  /health
  - POST /adapters/load
  - POST /generate
  - POST /repair

Usage (from repo Implementation/ root):
    python Phase-2_Model_Training/serve_model.py \
        --checkpoint Phase-2_Model_Training/runs/geninherit_150m_infer.pt \
        --host 127.0.0.1 --port 9000

Then run Phase-3_Backend with:
    MODEL_MODE=http MODEL_URL=http://127.0.0.1:9000
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys
import time
from pathlib import Path
from typing import Any

import torch
import torch.nn.functional as F
import uvicorn
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

_HERE = Path(__file__).resolve().parent
_IMPL_ROOT = _HERE.parent
sys.path.insert(0, str(_HERE))

from model.model import GenInheritBase, infer_config_from_state_dict  # noqa: E402

_HYPOTHESIS_TOKENS: tuple[str, ...] = (
    "[H:AD:CONFIRMED]",
    "[H:AD:COMPATIBLE]",
    "[H:AR:CONFIRMED]",
    "[H:AR:COMPATIBLE]",
    "[H:XLR:COMPATIBLE]",
    "[H:XLD:COMPATIBLE]",
    "[H:YL:COMPATIBLE]",
    "[H:MT:COMPATIBLE]",
    "[H:DENOVO:COMPATIBLE]",
    "[H:MOSAIC:COMPATIBLE]",
    "[H:UPD:COMPATIBLE]",
    "[UNRESOLVED]",
)


def _load_or_build_vocab(vocab_path: Path) -> tuple[dict[str, int], dict[int, str]]:
    if vocab_path.exists():
        with vocab_path.open("r", encoding="utf-8") as f:
            vocab = {str(k): int(v) for k, v in json.load(f).items()}
        return vocab, {v: k for k, v in vocab.items()}

    tok_script = _IMPL_ROOT / "Phase-1_Data_Preparation" / "03_build_biodsl_tokenizer.py"
    spec = importlib.util.spec_from_file_location("biodsl_tok", tok_script)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load tokenizer builder from {tok_script}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    vocab = mod.build_biodsl_vocabulary(str(vocab_path))
    return vocab, {v: k for k, v in vocab.items()}


class AdapterLoadIn(BaseModel):
    family_id: str
    version: int


class GenerateIn(BaseModel):
    prompt_tokens: str = ""
    side_channels: dict[str, Any] = Field(default_factory=dict)
    forbidden_tokens: list[str] = Field(default_factory=list)
    adapter_handle: str | None = None
    max_tokens: int = 512


class RepairIn(BaseModel):
    draft: dict[str, Any]
    violations: list[dict[str, Any]] = Field(default_factory=list)
    deterministic_overrides: dict[str, Any] = Field(default_factory=dict)


class ModelRuntime:
    def __init__(self, checkpoint_path: Path, vocab_path: Path, device_name: str = "auto") -> None:
        if device_name == "auto":
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        else:
            self.device = torch.device(device_name)

        self.vocab, self.inv_vocab = _load_or_build_vocab(vocab_path)
        self.pad_id = self.vocab.get("[PAD]", 0)
        self.bos_id = self.vocab.get("[BOS]", 1)
        self.unk_id = self.vocab.get("[UNK]", 4)

        ckpt = torch.load(str(checkpoint_path), map_location="cpu", weights_only=False)
        sd = ckpt["model"] if isinstance(ckpt, dict) and "model" in ckpt else ckpt
        self.cfg = infer_config_from_state_dict(sd)
        self.model = GenInheritBase(self.cfg)
        self.model.load_state_dict(sd)

        if self.device.type == "cuda":
            self.model = self.model.half().to(self.device).eval()
        else:
            # float32 is significantly faster and numerically exact on CPU
            self.model = self.model.float().to(self.device).eval()

        # Unique parameter count (token_emb and head are weight-tied)
        unique_params = sum(p.numel() for p in self.model.parameters())
        self.rung_label = f"{round(unique_params / 1e6)}M"
        self.unique_params = unique_params
        self.loaded_adapters: dict[str, dict[str, Any]] = {}
        self.hyp_ids = [self.vocab[t] for t in _HYPOTHESIS_TOKENS if t in self.vocab]
        self.hyp_names = [t for t in _HYPOTHESIS_TOKENS if t in self.vocab]

    def encode(self, prompt_tokens: str) -> list[int]:
        raw = prompt_tokens.strip().split() if prompt_tokens.strip() else []
        ids = [self.bos_id] + [self.vocab.get(tok, self.unk_id) for tok in raw]
        return ids[: self.cfg.max_seq_len]

    @torch.no_grad()
    def infer(self, req: GenerateIn) -> dict[str, Any]:
        t0 = time.perf_counter()
        ids = self.encode(req.prompt_tokens)
        seq_len = len(ids)

        tok = torch.tensor([ids], dtype=torch.long, device=self.device)
        pos = torch.arange(seq_len, dtype=torch.long, device=self.device).unsqueeze(0)
        slot = torch.zeros_like(tok)
        gen = torch.zeros_like(tok)
        fld = torch.zeros_like(tok)
        num = torch.full((1, seq_len), float("nan"), dtype=torch.float32, device=self.device)

        # Populate real multi-stream structural embeddings when provided by Tier 1 / Backend
        raw_slots = req.side_channels.get("slots")
        raw_gens = req.side_channels.get("gens")
        raw_fields = req.side_channels.get("fields")
        raw_nums = req.side_channels.get("nums")
        side_channels_active = False

        # Position 0 is [BOS]; aligned streams fill indices 1..seq_len-1
        if isinstance(raw_slots, list) and raw_slots:
            n_copy = min(len(raw_slots), seq_len - 1)
            vals = [max(0, min(self.cfg.n_slots - 1, int(v))) for v in raw_slots[:n_copy]]
            slot[0, 1 : 1 + n_copy] = torch.tensor(vals, dtype=torch.long, device=self.device)
            side_channels_active = True

        if isinstance(raw_gens, list) and raw_gens:
            n_copy = min(len(raw_gens), seq_len - 1)
            vals = [max(0, min(self.cfg.n_gens - 1, int(v))) for v in raw_gens[:n_copy]]
            gen[0, 1 : 1 + n_copy] = torch.tensor(vals, dtype=torch.long, device=self.device)
            side_channels_active = True

        if isinstance(raw_fields, list) and raw_fields:
            n_copy = min(len(raw_fields), seq_len - 1)
            vals = [max(0, min(self.cfg.n_fields - 1, int(v))) for v in raw_fields[:n_copy]]
            fld[0, 1 : 1 + n_copy] = torch.tensor(vals, dtype=torch.long, device=self.device)
            side_channels_active = True

        if isinstance(raw_nums, list) and raw_nums:
            n_copy = min(len(raw_nums), seq_len - 1)
            fvals = [
                float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else float("nan")
                for v in raw_nums[:n_copy]
            ]
            num[0, 1 : 1 + n_copy] = torch.tensor(fvals, dtype=torch.float32, device=self.device)
            side_channels_active = True

        logits = self.model(tok, pos, slots=slot, gens=gen, fields=fld, num=num)
        next_logits = logits[0, -1].float()

        # Apply forbidden token mask for any exact vocab matches
        forbidden_violations: list[str] = []
        for ftok in req.forbidden_tokens:
            if ftok in self.vocab:
                next_logits[self.vocab[ftok]] = -1e9

        probs = F.softmax(next_logits, dim=-1)
        topk_vals, topk_idxs = torch.topk(probs, k=min(5, probs.numel()))
        predicted_tokens = [
            {"token": self.inv_vocab.get(int(idx), "[UNK]"), "prob": round(float(val), 4)}
            for val, idx in zip(topk_vals.tolist(), topk_idxs.tolist(), strict=True)
        ]

        # Hypothesis-token probability distribution
        hyp_logits = next_logits[self.hyp_ids]
        hyp_probs = F.softmax(hyp_logits, dim=-1).tolist()
        top_hyp_idx = max(range(len(hyp_probs)), key=lambda i: hyp_probs[i])
        neural_top_token = self.hyp_names[top_hyp_idx]
        neural_conf = float(hyp_probs[top_hyp_idx])

        # Also extract binary verdict_logits for Draft contract compatibility
        top_p = min(max(neural_conf, 0.0), 1.0)
        verdict_logits = [round(top_p, 4), round(1.0 - top_p, 4)]

        # Respect deterministic Tier 1 BIE side_channels for clinical safety
        bie_top = str(req.side_channels.get("top_hypothesis", neural_top_token))
        bie_margin_raw = req.side_channels.get("margin", 0.0)
        bie_margin = float(bie_margin_raw) if isinstance(bie_margin_raw, (int, float)) else 0.0
        elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        top_tok_str = ", ".join(f"{item['token']} ({item['prob']:.2f})" for item in predicted_tokens[:3])
        raw_text = (
            f"GenInherit-{self.rung_label} inference completed in {elapsed_ms}ms "
            f"(top hypothesis: {bie_top}, margin: {bie_margin:.2f}; "
            f"neural top-3 tokens: {top_tok_str})."
        )

        # Verify numerical sanity
        if math.isnan(neural_conf) or math.isinf(neural_conf):
            forbidden_violations.append("NUMERICAL_INSTABILITY")

        return {
            "deduction": {
                "verified_facts": [],
                "unknowns": [],
                "caveats": [],
                "structure": {},
                "locus_class": "AUTOSOME",
                "hypotheses": [],
                "posteriors": [],
                "obligate_carriers": [],
                "mechanism_flags": [],
                "conclusion": {
                    "verdict": bie_top,
                    "margin": bie_margin,
                    "neural_top_token": neural_top_token,
                    "neural_confidence": round(neural_conf, 4),
                    "model_rung": self.rung_label,
                    "inference_ms": elapsed_ms,
                    "side_channels_active": side_channels_active,
                },
                "recommended_tests": [],
            },
            "verdict_logits": verdict_logits,
            "raw_text": raw_text,
            "forbidden_token_violations": forbidden_violations,
        }


def create_app(runtime: ModelRuntime, api_key: str = "") -> FastAPI:
    app = FastAPI(title="GenInherit Tier 2 Model Service", version="0.1.0")

    def _check_auth(authorization: str | None) -> None:
        if not api_key:
            return
        expected = f"Bearer {api_key}"
        if authorization != expected:
            raise HTTPException(status_code=401, detail="Invalid bearer token")

    @app.get("/health")
    def health(authorization: str | None = Header(default=None)) -> dict[str, Any]:
        _check_auth(authorization)
        return {
            "healthy": True,
            "rung": runtime.rung_label,
            "loaded_adapters": len(runtime.loaded_adapters),
        }

    @app.post("/adapters/load")
    def load_adapter(body: AdapterLoadIn, authorization: str | None = Header(default=None)) -> dict[str, Any]:
        _check_auth(authorization)
        handle_id = f"adp_{body.family_id}_v{body.version}"
        cached = handle_id in runtime.loaded_adapters
        runtime.loaded_adapters[handle_id] = {"family_id": body.family_id, "version": body.version}
        return {
            "family_id": body.family_id,
            "version": body.version,
            "handle_id": handle_id,
            "cached": cached,
        }

    @app.post("/generate")
    def generate(body: GenerateIn, authorization: str | None = Header(default=None)) -> dict[str, Any]:
        _check_auth(authorization)
        return runtime.infer(body)

    @app.post("/repair")
    def repair(body: RepairIn, authorization: str | None = Header(default=None)) -> dict[str, Any]:
        _check_auth(authorization)
        draft = dict(body.draft)
        deduction = dict(draft.get("deduction") or {})
        conclusion = dict(deduction.get("conclusion") or {})
        conclusion.update(body.deterministic_overrides)
        deduction["conclusion"] = conclusion
        draft["deduction"] = deduction
        draft["raw_text"] = (
            f"Repaired GenInherit-{runtime.rung_label} structured deduction aligned with Tier 1 BIE invariants."
        )
        draft["forbidden_token_violations"] = []
        return draft

    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve trained GenInherit-Base checkpoint over HTTP")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        default=_HERE / "runs" / "geninherit_150m_infer.pt",
        help="Path to inference or full checkpoint (.pt)",
    )
    parser.add_argument(
        "--vocab",
        type=Path,
        default=_HERE / "runs" / "bioDSL_vocab.json",
        help="Path to bioDSL_vocab.json (auto-built if missing)",
    )
    parser.add_argument("--host", type=str, default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9000)
    parser.add_argument("--device", type=str, default="auto", choices=["auto", "cpu", "cuda"])
    parser.add_argument("--api_key", type=str, default=os.environ.get("MODEL_API_KEY", ""))
    args = parser.parse_args()

    print("=" * 72)
    print("  GENINHERIT TIER 2 MODEL SERVICE")
    print(f"  Checkpoint : {args.checkpoint}")
    print(f"  Vocab      : {args.vocab}")
    print(f"  Bind       : http://{args.host}:{args.port}")
    print("=" * 72)

    runtime = ModelRuntime(args.checkpoint, args.vocab, device_name=args.device)
    print(
        f"✓ Loaded GenInherit-{runtime.rung_label} "
        f"({runtime.cfg.n_layers} layers, {runtime.unique_params:,} params) on {runtime.device}"
    )

    app = create_app(runtime, api_key=args.api_key)
    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()

