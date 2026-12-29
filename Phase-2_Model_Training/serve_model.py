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


