"""In-process BIE client offloading CPU-bound kinship/lattice work to ProcessPoolExecutor (Part 2.2, 10.2, 10.4)."""

from __future__ import annotations

import asyncio
import os
from concurrent.futures import ProcessPoolExecutor
from typing import Any

from app.clients.mock_bie import MockBieClient, _evaluate_lattice_sync, _solve_kinship_sync
from app.clients.models import (
    KinshipResult,
    LatticeRequest,
    LatticeResult,
    PedigreeGraph,
)
from app.core.errors import AppError, ErrorCode


def _warmup_noop() -> bool:
    return True


class InProcessBieClient(MockBieClient):
    """Wraps CPU-bound Tier 1 functions in a bounded ProcessPoolExecutor (20s limit, recycled every 500 tasks)."""

    def __init__(self, *, max_workers: int | None = None, task_timeout_s: float = 20.0) -> None:
        workers = max_workers if max_workers is not None else max(1, (os.cpu_count() or 2) - 1)
        self._max_workers = workers
        self._pool = ProcessPoolExecutor(max_workers=workers, max_tasks_per_child=500)
        self._task_timeout_s = task_timeout_s

    async def warmup(self) -> None:
        """Pre-spawn worker processes so first live request never hits Windows cold-spawn timeout."""
        loop = asyncio.get_running_loop()
        await asyncio.gather(*(loop.run_in_executor(self._pool, _warmup_noop) for _ in range(self._max_workers)))

    async def kinship(self, graph: PedigreeGraph) -> KinshipResult:
        loop = asyncio.get_running_loop()
        payload = graph.model_dump(mode="json")
        try:
            async with asyncio.timeout(self._task_timeout_s):
                raw: dict[str, Any] = await loop.run_in_executor(self._pool, _solve_kinship_sync, payload)
        except Exception as exc:
            raise AppError(ErrorCode.E_TIER1, "Tier 1 kinship process execution failed") from exc
        return KinshipResult.model_validate(raw)

    async def lattice(self, req: LatticeRequest) -> LatticeResult:
        loop = asyncio.get_running_loop()
        payload = req.model_dump(mode="json")
        try:
            async with asyncio.timeout(self._task_timeout_s):
                raw: dict[str, Any] = await loop.run_in_executor(self._pool, _evaluate_lattice_sync, payload)
        except Exception as exc:
            raise AppError(ErrorCode.E_TIER1, "Tier 1 lattice process execution failed") from exc
        return LatticeResult.model_validate(raw)

    def shutdown(self) -> None:
        """Cleanly shut down worker processes during app lifespan teardown."""
        self._pool.shutdown(wait=True, cancel_futures=True)
