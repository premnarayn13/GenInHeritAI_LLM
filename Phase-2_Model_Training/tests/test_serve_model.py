"""Unit tests for Phase-2 serve_model.py FastAPI contract and schema parity."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

_ROOT = Path(__file__).resolve().parents[1]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from serve_model import GenerateIn, create_app  # noqa: E402


class _FakeRuntime:
    rung_label = "152M"

    def __init__(self) -> None:
        self.loaded_adapters: dict[str, dict[str, Any]] = {}

    def infer(self, req: GenerateIn) -> dict[str, Any]:
        top = str(req.side_channels.get("top_hypothesis", "UNRESOLVED"))
        margin = float(req.side_channels.get("margin", 0.0) or 0.0)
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
                    "verdict": top,
                    "margin": margin,
                    "neural_top_token": "[H:AD:CONFIRMED]",
                    "neural_confidence": 0.48,
                    "model_rung": self.rung_label,
                    "inference_ms": 12.5,
                },
                "recommended_tests": [],
            },
            "verdict_logits": [0.48, 0.52],
            "raw_text": f"Stub inference for {top}",
            "forbidden_token_violations": [],
        }


def test_health_and_bearer_auth() -> None:
    app = create_app(_FakeRuntime(), api_key="secret-123")  # type: ignore[arg-type]
    client = TestClient(app)

    assert client.get("/health").status_code == 401
    assert client.get("/health", headers={"Authorization": "Bearer wrong"}).status_code == 401

    ok = client.get("/health", headers={"Authorization": "Bearer secret-123"})
    assert ok.status_code == 200
    assert ok.json() == {"healthy": True, "rung": "152M", "loaded_adapters": 0}


def test_adapter_cache_flag() -> None:
    app = create_app(_FakeRuntime(), api_key="")  # type: ignore[arg-type]
    client = TestClient(app)

    r1 = client.post("/adapters/load", json={"family_id": "fam_a", "version": 1})
    r2 = client.post("/adapters/load", json={"family_id": "fam_a", "version": 1})
    assert r1.status_code == 200 and r1.json()["cached"] is False
    assert r2.status_code == 200 and r2.json()["cached"] is True


def test_generate_and_repair_schema_parity() -> None:
    app = create_app(_FakeRuntime(), api_key="")  # type: ignore[arg-type]
    client = TestClient(app)

    gen = client.post(
        "/generate",
        json={
            "prompt_tokens": "[H:AD:COMPATIBLE] [IND:I-1]",
            "side_channels": {"top_hypothesis": "AD", "margin": 0.62},
            "forbidden_tokens": [],
        },
    )
    assert gen.status_code == 200
    draft = gen.json()
    # Critical contract check matching Phase-3 app.clients.models.Deduction
    assert isinstance(draft["deduction"]["posteriors"], list)
    assert draft["deduction"]["locus_class"] == "AUTOSOME"
    assert draft["deduction"]["conclusion"]["verdict"] == "AD"

    rep = client.post(
        "/repair",
        json={"draft": draft, "violations": [], "deterministic_overrides": {"verdict": "AR", "margin": 0.9}},
    )
    assert rep.status_code == 200
    assert rep.json()["deduction"]["conclusion"]["verdict"] == "AR"
    assert rep.json()["deduction"]["conclusion"]["margin"] == 0.9

