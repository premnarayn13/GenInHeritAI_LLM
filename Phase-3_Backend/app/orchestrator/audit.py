"""Tamper-evident append-only audit chain (hash chain over canonical JSON)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from pydantic import JsonValue

from .canon import content_hash

GENESIS = "0" * 32


@dataclass(frozen=True)
class AuditEntry:
    seq: int
    record: Mapping[str, JsonValue]
    prev_hash: str
    hash: str


class AuditChain:
    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    @property
    def entries(self) -> Sequence[AuditEntry]:
        return tuple(self._entries)

    def append(self, record: Mapping[str, JsonValue]) -> AuditEntry:
        prev = self._entries[-1].hash if self._entries else GENESIS
        seq = len(self._entries) + 1
        entry = AuditEntry(seq, dict(record), prev, content_hash({"seq": seq, "prev": prev, "record": record}))
        self._entries.append(entry)
        return entry


def verify_chain(entries: Sequence[AuditEntry]) -> bool:
    prev = GENESIS
    for i, e in enumerate(entries, start=1):
        if e.seq != i or e.prev_hash != prev:
            return False
        if e.hash != content_hash({"seq": e.seq, "prev": e.prev_hash, "record": e.record}):
            return False
        prev = e.hash
    return True
