"""Deterministic canonical JSON and BLAKE2b hashing in core layer."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from pydantic import BaseModel


def _default(obj: Any) -> Any:
    if isinstance(obj, BaseModel):
        return obj.model_dump(mode="json")
    if isinstance(obj, (set, frozenset)):
        return sorted(obj)
    raise TypeError(f"not canonicalisable: {type(obj).__name__}")


def canonical_json_bytes(obj: Any) -> bytes:
    """Deterministic UTF-8 JSON with sorted keys and finite numbers only."""
    return json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
        default=_default,
    ).encode("utf-8")


def blake2b_hex(obj: Any, *, digest_size: int = 32) -> str:
    """Return hex BLAKE2b digest over canonical JSON."""
    return hashlib.blake2b(canonical_json_bytes(obj), digest_size=digest_size).hexdigest()
