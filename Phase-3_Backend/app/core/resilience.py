"""Circuit breaker, bulkhead, and retry policy (Part 10.3)."""

from __future__ import annotations

import asyncio
from collections import deque
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential_jitter,
)

from app.core.clock import Clock, UtcClock
from app.core.errors import AppError, ErrorCode


class BreakerState(StrEnum):
    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"


@dataclass
class CircuitBreaker:
    """Async circuit breaker using injected Clock for deterministic state tests."""

    name: str
    failure_threshold: int = 5
    window_seconds: float = 60.0
    recovery_timeout: float = 30.0
    half_open_success_threshold: int = 1
    open_error_code: ErrorCode = ErrorCode.E_TIER2
    clock: Clock = field(default_factory=UtcClock)

    _state: BreakerState = field(default=BreakerState.CLOSED, init=False)
    _failures: deque[float] = field(default_factory=deque, init=False)
    _opened_at: float | None = field(default=None, init=False)
    _half_open_successes: int = field(default=0, init=False)
    _lock: asyncio.Lock = field(default_factory=asyncio.Lock, init=False)

    @property
    def state(self) -> BreakerState:
        return self._state

    @asynccontextmanager
    async def call(self) -> AsyncIterator[None]:
        async with self._lock:
            now = self.clock.monotonic()
            if self._state == BreakerState.OPEN:
                if self._opened_at is not None and (now - self._opened_at) >= self.recovery_timeout:
                    self._state = BreakerState.HALF_OPEN
                    self._half_open_successes = 0
                else:
                    raise AppError(
                        self.open_error_code,
                        f"Circuit breaker {self.name!r} is OPEN",
                    )

        try:
            yield
        except Exception:
            async with self._lock:
                self._record_failure()
            raise
        else:
            async with self._lock:
                self._record_success()

    def _record_failure(self) -> None:
        now = self.clock.monotonic()
        self._failures.append(now)
        cutoff = now - self.window_seconds
        while self._failures and self._failures[0] < cutoff:
            self._failures.popleft()

        if self._state == BreakerState.HALF_OPEN or len(self._failures) >= self.failure_threshold:
            self._state = BreakerState.OPEN
            self._opened_at = now
            self._half_open_successes = 0

    def _record_success(self) -> None:
        if self._state == BreakerState.HALF_OPEN:
            self._half_open_successes += 1
            if self._half_open_successes >= self.half_open_success_threshold:
                self._state = BreakerState.CLOSED
                self._failures.clear()
                self._opened_at = None
                self._half_open_successes = 0
        elif self._state == BreakerState.CLOSED:
            now = self.clock.monotonic()
            cutoff = now - self.window_seconds
            while self._failures and self._failures[0] < cutoff:
                self._failures.popleft()


class Bulkhead:
    """Bounded concurrency bulkhead per downstream service."""

    def __init__(self, max_concurrent: int, name: str, error_code: ErrorCode = ErrorCode.E_RATE) -> None:
        self._sem = asyncio.Semaphore(max_concurrent)
        self._name = name
        self._error_code = error_code

    @asynccontextmanager
    async def acquire(self, *, timeout_s: float = 1.0) -> AsyncIterator[None]:
        try:
            await asyncio.wait_for(self._sem.acquire(), timeout=timeout_s)
        except TimeoutError as exc:
            raise AppError(self._error_code, f"Bulkhead {self._name!r} saturated") from exc
        try:
            yield
        finally:
            self._sem.release()


def make_idempotent_retry(
    *,
    max_attempts: int = 3,
    min_wait: float = 0.2,
    max_wait: float = 2.0,
) -> Callable[[Any], Any]:
    """Retry decorator with exponential jitter for idempotent transport failures only."""
    return retry(
        retry=retry_if_exception_type((TimeoutError, ConnectionError)),
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential_jitter(multiplier=min_wait, max=max_wait),
        reraise=True,
    )
