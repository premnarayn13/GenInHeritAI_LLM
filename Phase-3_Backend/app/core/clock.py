"""Injected UTC clock.

Never call datetime.now() or time.time() outside clock providers.
"""

from __future__ import annotations

import time
from datetime import UTC, datetime, timedelta
from typing import Protocol


class Clock(Protocol):
    """Protocol for injectable clocks."""

    def now(self) -> datetime: ...

    def utcnow_ms(self) -> int: ...

    def monotonic(self) -> float: ...


class UtcClock:
    """Production wall-clock UTC provider."""

    def now(self) -> datetime:
        return datetime.now(tz=UTC)

    def utcnow_ms(self) -> int:
        return int(time.time() * 1000)

    def monotonic(self) -> float:
        return time.monotonic()


class FrozenClock:
    """Deterministic test clock."""

    def __init__(self, instant: datetime | None = None, monotonic_s: float = 0.0) -> None:
        self._instant = instant or datetime(2025, 1, 1, 12, 0, 0, tzinfo=UTC)
        self._monotonic_s = monotonic_s

    def now(self) -> datetime:
        return self._instant

    def utcnow_ms(self) -> int:
        return int(self._instant.timestamp() * 1000)

    def monotonic(self) -> float:
        return self._monotonic_s

    def advance(self, seconds: float) -> None:
        self._instant = self._instant + timedelta(seconds=seconds)
        self._monotonic_s += seconds
