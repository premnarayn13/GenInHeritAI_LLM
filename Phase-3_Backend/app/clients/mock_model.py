"""Tier 2 Model clients: MockModelClient (with fault injection) and pooled HttpModelClient."""

from __future__ import annotations

from typing import Any

import httpx

from app.clients.models import (
    AdapterHandle,
    Deduction,
    Draft,
    GenerateRequest,
    ModelHealth,
    RepairRequest,
)
from app.clients.protocols import ModelClient
from app.core.clock import Clock, UtcClock
from app.core.errors import AppError, ErrorCode
from app.core.metrics import BREAKER_STATE
from app.core.resilience import BreakerState, Bulkhead, CircuitBreaker, make_idempotent_retry


class MockModelClient(ModelClient):
    """Deterministic Tier 2 mock with fault injection switches (Part 10.2 & 19.3)."""

    def __init__(
        self,
        *,
        inject_timeout: bool = False,
        inject_malformed_json: bool = False,
        inject_forbidden_token: bool = False,
        inject_unknown_as_absent: bool = False,
        inject_wrong_numbers: bool = False,
    ) -> None:
        self._inject_timeout = inject_timeout
        self._inject_malformed_json = inject_malformed_json
        self._inject_forbidden_token = inject_forbidden_token
        self._inject_unknown_as_absent = inject_unknown_as_absent
        self._inject_wrong_numbers = inject_wrong_numbers

    async def health(self) -> ModelHealth:
        if self._inject_timeout:
            raise TimeoutError("Mock model health timeout")
        return ModelHealth(healthy=True, rung="84M", loaded_adapters=1)

    async def load_adapter(self, family_id: str, version: int) -> AdapterHandle:
        if self._inject_timeout:
            raise TimeoutError("Mock adapter load timeout")
        return AdapterHandle(
            family_id=family_id,
            version=version,
            handle_id=f"adp_{family_id}_v{version}",
            cached=True,
        )

    async def generate_structured(self, req: GenerateRequest) -> Draft:
        if self._inject_timeout:
            raise TimeoutError("Mock model timeout")
        if self._inject_malformed_json:
            raise AppError(ErrorCode.E_TIER2, "Malformed JSON from model")

        top = str(req.side_channels.get("top_hypothesis", "UNRESOLVED"))
        margin = float(req.side_channels.get("margin", 0.0) or 0.0)  # type: ignore[arg-type]
        if self._inject_wrong_numbers:
            margin = 0.99

        verified_facts: tuple[dict[str, Any], ...] = ()
        verdict = top
        if self._inject_unknown_as_absent:
            verdict = "UNKNOWN_TREATED_AS_ABSENT"
            verified_facts = ({"person": "mother", "state": "VERIFIED_ABSENT"},)

        forbidden: tuple[str, ...] = ()
        raw_text = f"Structured deduction favouring {top} with margin {margin:.2f}."
        if self._inject_forbidden_token:
            forbidden = ("FORBIDDEN_DIAGNOSIS_CLAIM",)
            raw_text = "Diagnosed with pathogenic condition."

        return Draft(
            deduction=Deduction(
                verified_facts=verified_facts,
                conclusion={"verdict": verdict, "margin": margin},
            ),
            verdict_logits=(0.8, 0.2),
            raw_text=raw_text,
            forbidden_token_violations=forbidden,
        )

    async def repair(self, req: RepairRequest) -> Draft:
        if self._inject_timeout:
            raise TimeoutError("Mock model repair timeout")
        # Overwrite deterministic conclusion and remove offending claims
        new_conc = dict(req.draft.deduction.conclusion)
        new_conc.update(req.deterministic_overrides)
        return Draft(
            deduction=Deduction(
                verified_facts=(),
                unknowns=req.draft.deduction.unknowns,
                caveats=req.draft.deduction.caveats,
                structure=req.draft.deduction.structure,
                locus_class=req.draft.deduction.locus_class,
                hypotheses=req.draft.deduction.hypotheses,
                posteriors=req.draft.deduction.posteriors,
                obligate_carriers=req.draft.deduction.obligate_carriers,
                mechanism_flags=req.draft.deduction.mechanism_flags,
                conclusion=new_conc,
                recommended_tests=req.draft.deduction.recommended_tests,
            ),
            verdict_logits=req.draft.verdict_logits,
            raw_text="Repaired structured deduction aligned with BIE invariants.",
        )


class HttpModelClient(ModelClient):
    """Pooled async HTTP client for Tier 2 model service with breaker, bulkhead, and retries (Part 10.3-10.4)."""

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str = "",
        connect_timeout_s: float = 3.0,
        read_timeout_s: float = 30.0,
        clock: Clock | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._api_key = api_key
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(read_timeout_s, connect=connect_timeout_s),
            limits=httpx.Limits(max_connections=50, max_keepalive_connections=20, keepalive_expiry=30.0),
            transport=transport,
        )
        self._breaker = CircuitBreaker(
            name="model_service",
            failure_threshold=5,
            window_seconds=60.0,
            recovery_timeout=30.0,
            open_error_code=ErrorCode.E_TIER2,
            clock=clock or UtcClock(),
        )
        self._infer_bulkhead = Bulkhead(4, "model_infer", error_code=ErrorCode.E_TIER2)
        self._ctrl_bulkhead = Bulkhead(2, "model_control", error_code=ErrorCode.E_TIER2)

    @property
    def breaker(self) -> CircuitBreaker:
        return self._breaker

    def _sync_metric(self) -> None:
        val = {BreakerState.CLOSED: 0.0, BreakerState.HALF_OPEN: 1.0, BreakerState.OPEN: 2.0}[self._breaker.state]
        BREAKER_STATE.labels(client="model").set(val)

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._api_key}"} if self._api_key else {}

    @make_idempotent_retry(max_attempts=3, min_wait=0.05, max_wait=0.2)
    async def health(self) -> ModelHealth:
        try:
            async with self._ctrl_bulkhead.acquire(), self._breaker.call():
                resp = await self._client.get("/health", headers=self._headers(), timeout=10.0)
                resp.raise_for_status()
                return ModelHealth.model_validate(resp.json())
        except AppError:
            raise
        except Exception as exc:
            self._sync_metric()
            raise TimeoutError("Model health check failed") from exc
        finally:
            self._sync_metric()

    @make_idempotent_retry(max_attempts=3, min_wait=0.05, max_wait=0.2)
    async def load_adapter(self, family_id: str, version: int) -> AdapterHandle:
        try:
            async with self._ctrl_bulkhead.acquire(), self._breaker.call():
                resp = await self._client.post(
                    "/adapters/load",
                    json={"family_id": family_id, "version": version},
                    headers=self._headers(),
                    timeout=10.0,
                )
                resp.raise_for_status()
                return AdapterHandle.model_validate(resp.json())
        except AppError:
            raise
        except Exception as exc:
            self._sync_metric()
            raise ConnectionError("Model adapter load failed") from exc
        finally:
            self._sync_metric()

    async def generate_structured(self, req: GenerateRequest) -> Draft:
        try:
            async with self._infer_bulkhead.acquire(), self._breaker.call():
                resp = await self._client.post(
                    "/generate",
                    json=req.model_dump(mode="json"),
                    headers=self._headers(),
                )
                resp.raise_for_status()
                return Draft.model_validate(resp.json())
        except AppError:
            raise
        except Exception as exc:
            raise AppError(ErrorCode.E_TIER2, "Model generate_structured failed") from exc
        finally:
            self._sync_metric()

    async def repair(self, req: RepairRequest) -> Draft:
        try:
            async with self._infer_bulkhead.acquire(), self._breaker.call():
                resp = await self._client.post(
                    "/repair",
                    json=req.model_dump(mode="json"),
                    headers=self._headers(),
                )
                resp.raise_for_status()
                return Draft.model_validate(resp.json())
        except AppError:
            raise
        except Exception as exc:
            raise AppError(ErrorCode.E_TIER2, "Model repair failed") from exc
        finally:
            self._sync_metric()

    async def aclose(self) -> None:
        await self._client.aclose()
