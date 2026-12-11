"""Event sink with a strictly increasing sequence per run, and SSE framing."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from typing import Protocol

from pydantic import JsonValue

from .canon import canonical_json
from .contracts import EventType, RunEvent


class EventSink(Protocol):
    async def emit(self, type: EventType, data: dict[str, JsonValue]) -> None: ...


class SequencedSink:
    """Assigns seq 1..n under a lock, keeps events in memory, and forwards each to `on_event`
    (the API layer persists first, then streams; persisting before streaming enables Last-Event-ID replay)."""

    def __init__(
        self, run_id: str, on_event: Callable[[RunEvent], Awaitable[None]] | None = None, start_seq: int = 0
    ) -> None:
        self.run_id = run_id
        self.events: list[RunEvent] = []
        self._seq = start_seq
        self._lock = asyncio.Lock()
        self._on_event = on_event

    async def emit(self, type: EventType, data: dict[str, JsonValue]) -> None:
        async with self._lock:
            self._seq += 1
            event = RunEvent(run_id=self.run_id, seq=self._seq, type=type, data=data)
            self.events.append(event)
            if self._on_event is not None:
                await self._on_event(event)


def format_sse(event: RunEvent) -> str:
    """One SSE frame. `data` is single-line canonical JSON, so no frame can be split by embedded newlines."""
    return f"id: {event.seq}\nevent: {event.type.value}\ndata: {canonical_json(event.data).decode('utf-8')}\n\n"
