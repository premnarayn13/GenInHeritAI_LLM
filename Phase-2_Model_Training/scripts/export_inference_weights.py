"""
GenInherit - Phase 2: Export Inference-Only Weights
Strips AdamW optimizer state and converts model weights to float16
so checkpoints shrink by ~5.5x (e.g., 1.7 GB -> ~296 MB for the 152M rung).

Usage:
    python Phase-2_Model_Training/scripts/export_inference_weights.py \
        --src runs/r04_150m/geninherit_r04_150m_end.pt \
        --dst runs/geninherit_150m_infer.pt
"""

from __future__ import annotations

import argparse
from pathlib import Path

import torch


def export_fp16(src: Path, dst: Path, *, dtype: str = "fp16") -> None:
    ckpt = torch.load(str(src), map_location="cpu", weights_only=False)
    state_dict = ckpt["model"] if isinstance(ckpt, dict) and "model" in ckpt else ckpt

    if dtype == "fp16":
        converted = {k: v.half() if v.is_floating_point() else v for k, v in state_dict.items()}
    else:
        converted = {k: v.float() if v.is_floating_point() else v for k, v in state_dict.items()}

    dst.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"model": converted}, str(dst))
    src_mb = src.stat().st_size / (1024 * 1024)
    dst_mb = dst.stat().st_size / (1024 * 1024)
    print(f"Exported {src.name} ({src_mb:.1f} MB) -> {dst} ({dst_mb:.1f} MB, dtype={dtype})")


def main() -> None:
    parser = argparse.ArgumentParser(description="Export weights-only GenInherit checkpoint")
    parser.add_argument("--src", type=Path, required=True, help="Source training checkpoint (.pt)")
    parser.add_argument("--dst", type=Path, required=True, help="Destination inference checkpoint (.pt)")
    parser.add_argument("--dtype", choices=["fp16", "fp32"], default="fp16")
    args = parser.parse_args()
    export_fp16(args.src, args.dst, dtype=args.dtype)


if __name__ == "__main__":
    main()

