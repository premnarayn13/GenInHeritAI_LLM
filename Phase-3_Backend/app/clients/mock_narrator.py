"""Narrator LLM clients: MockNarratorClient and SSRF-protected OpenAI-compatible HttpNarratorClient."""

from __future__ import annotations

import httpx

from app.clients.models import AnonymousPayload
from app.clients.protocols import NarratorClient
from app.core.clock import Clock, UtcClock
from app.core.errors import AppError, ErrorCode
from app.core.logging import get_logger
from app.core.metrics import BREAKER_STATE
from app.core.resilience import BreakerState, Bulkhead, CircuitBreaker
from app.core.ssrf import validate_outbound_url

_log = get_logger("narrator_client")


class MockNarratorClient(NarratorClient):
    """Deterministic narrator mock with drift and policy fault switches."""

    def __init__(
        self,
        *,
        inject_number_drift: bool = False,
        inject_new_facts: bool = False,
        inject_banned_phrase: bool = False,
    ) -> None:
        self._inject_number_drift = inject_number_drift
        self._inject_new_facts = inject_new_facts
        self._inject_banned_phrase = inject_banned_phrase

    async def narrate(self, payload: AnonymousPayload, role: str, style: str = "clinical") -> str:
        if self._inject_banned_phrase:
            return "This variant definitely proves the condition and you should take medication now."
        if self._inject_number_drift:
            return "The computed probability is 97.5% based on the family data."
        if self._inject_new_facts:
            return "INDIVIDUAL_C carries a pathogenic TP53 variant with full certainty."

        nums = ", ".join(payload.numbers) if payload.numbers else "available"
        prefix = "Plain-language summary: " if role == "PATIENT_MEDIATED" else ""
        return (
            f"{prefix}{payload.headline_hint} Using {nums} values, the observed data and inferred hypotheses "
            "may explain the pattern, while untested entries remain unknown until targeted testing completes."
        )


class HttpNarratorClient(NarratorClient):
    """OpenAI-compatible HTTPS narrator client with SSRF check, circuit breaker, bulkhead, and no body logging."""

    def __init__(
        self,
        *,
        base_url: str,
        model: str,
        api_key: str,
        allowed_hosts: tuple[str, ...],
        timeout_s: float = 20.0,
        clock: Clock | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        validate_outbound_url(base_url, allowed_hosts=allowed_hosts, resolve_dns=False)
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._api_key = api_key
        self._allowed_hosts = allowed_hosts
        self._client = httpx.AsyncClient(
            timeout=httpx.Timeout(timeout_s, connect=3.0),
            limits=httpx.Limits(max_connections=20, max_keepalive_connections=10, keepalive_expiry=30.0),
            follow_redirects=False,
            transport=transport,
        )
        self._breaker = CircuitBreaker(
            name="narrator",
            failure_threshold=3,
            window_seconds=60.0,
            recovery_timeout=120.0,
            open_error_code=ErrorCode.E_LLM,
            clock=clock or UtcClock(),
        )
        self._bulkhead = Bulkhead(2, "narrator", error_code=ErrorCode.E_LLM)

    async def narrate(self, payload: AnonymousPayload, role: str, style: str = "clinical") -> str:
        validate_outbound_url(self._base_url, allowed_hosts=self._allowed_hosts, resolve_dns=False)
        system_msg = (
            "You are a clinical genomics decision-support narrator. Only restate numbers and facts "
            "explicitly present in the de-identified JSON payload. Use uncertainty wording for inferred/unknown items."
        )
        body = {
            "model": self._model,
            "temperature": 0.0,
            "messages": [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": payload.model_dump_json()},
            ],
        }
        headers = {"Authorization": f"Bearer {self._api_key}", "Content-Type": "application/json"}
        try:
            async with self._bulkhead.acquire(), self._breaker.call():
                resp = await self._client.post(f"{self._base_url}/chat/completions", json=body, headers=headers)
                if resp.status_code == 429 or resp.status_code >= 500:
                    raise AppError(ErrorCode.E_LLM, f"Narrator HTTP {resp.status_code}")
                resp.raise_for_status()
                data = resp.json()
                text = str(data["choices"][0]["message"]["content"])
                _log.info("narrator_request_completed", status=resp.status_code, role=role, style=style)
                return text
        except AppError:
            raise
        except Exception as exc:
            _log.warning("narrator_request_failed", error_type=type(exc).__name__)
            raise AppError(ErrorCode.E_LLM, "Narrator call failed") from exc
        finally:
            val = {BreakerState.CLOSED: 0.0, BreakerState.HALF_OPEN: 1.0, BreakerState.OPEN: 2.0}[self._breaker.state]
            BREAKER_STATE.labels(client="narrator").set(val)

    async def aclose(self) -> None:
        await self._client.aclose()
