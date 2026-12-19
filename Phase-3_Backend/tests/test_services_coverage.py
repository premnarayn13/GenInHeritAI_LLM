"""Additional coverage tests for services, API routers, SSRF/hashing, viz spec guards, and lifespan."""

from __future__ import annotations

import pathlib
import socket
from types import SimpleNamespace
from typing import Any

import httpx
import pytest
from httpx import ASGITransport
from pydantic import BaseModel

from app.clients.models import ModelHealth
from app.core.config import Env, Settings, reset_settings_cache
from app.core.errors import ConflictError, PolicyError, ScopeError, ValidationError
from app.core.hashing import blake2b_hex, canonical_json_bytes
from app.core.security import AccessLevel, Principal, hash_password
from app.core.ssrf import _is_forbidden_ip, validate_outbound_url
from app.ingestion.parsers import IngestionFormat
from app.main import create_app
from app.services import conversation_service, family_service, ingestion_service, run_service
from app.services.container import AppContainer, build_container
from app.services.job_worker import mark_active_runs_aborted, process_next_job
from app.store.models import FamilyAccessRow, JobRow, RunRow
from app.store.repositories import AuthRepository, JobRepository, LedgerRepository
from app.viz.specs import (
    AccessibleDataTable,
    GraphSpec,
    PedigreeBounds,
    PedigreeLegendItem,
    PedigreeNode,
    PedigreeSpec,
    PlotlySpec,
    TableColumn,
    TableSpec,
    VisualPlan,
    VisualProvenance,
)


class _DummyModel(BaseModel):
    x: int
    tags: frozenset[str]


def test_hashing_and_ssrf_edge_cases(monkeypatch: pytest.MonkeyPatch) -> None:
    dm = _DummyModel(x=3, tags=frozenset({"b", "a"}))
    raw = canonical_json_bytes({"m": dm, "s": {2, 1}})
    assert b'"s":[1,2]' in raw
    assert b'"tags":["a","b"]' in canonical_json_bytes({"tags": frozenset({"b", "a"})})
    assert len(blake2b_hex(dm)) == 64

    with pytest.raises(TypeError, match="not canonicalisable"):
        canonical_json_bytes(object())

    assert _is_forbidden_ip("not-an-ip") is True

    def _raise_gai(*_a: object, **_kw: object) -> list[object]:
        raise socket.gaierror("dns down")

    monkeypatch.setattr(socket, "getaddrinfo", _raise_gai)
    with pytest.raises(ValidationError, match="DNS resolution failed"):
        validate_outbound_url("https://api.groq.com/v1", allowed_hosts=("api.groq.com",), resolve_dns=True)


