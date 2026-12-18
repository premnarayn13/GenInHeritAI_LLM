"""Application DI container managing pools, models, clients, semaphores, and SSE conditions."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.clients.file_knowledge import FileKnowledgeClient
from app.clients.inprocess_bie import InProcessBieClient
from app.clients.mock_bie import MockBieClient
from app.clients.mock_model import HttpModelClient, MockModelClient
from app.clients.mock_narrator import HttpNarratorClient, MockNarratorClient
from app.clients.protocols import BieClient, KnowledgeClient, ModelClient, NarratorClient
from app.core.clock import Clock, UtcClock
from app.core.config import Settings
from app.core.ids import IdProvider, UlidIdProvider
from app.core.logging import get_logger
from app.core.security import LoginThrottle
from app.orchestrator.executor import InMemoryCache
from app.orchestrator.full_registry import build_full_registry
from app.orchestrator.intents import IntentClassifier
from app.orchestrator.plan_selector import PlanSelector
from app.orchestrator.registry import Registry
from app.store.database import DatabaseManager, create_engine_from_settings

_logger = get_logger("container")


def _generate_dev_rsa_keys() -> tuple[str, str]:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("ascii")
    pub_pem = (
        private_key.public_key()
        .public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        .decode("ascii")
    )
    return priv_pem, pub_pem


@dataclass
class AppContainer:
    """Lifecycle-managed runtime services and bounded admission queues."""

    settings: Settings
    clock: Clock
    ids: IdProvider
    db: DatabaseManager
    registry: Registry
    selector: PlanSelector
    classifier: IntentClassifier
    bie: BieClient
    model: ModelClient
    narrator: NarratorClient
    knowledge: KnowledgeClient
    cache: InMemoryCache
    login_throttle: LoginThrottle
    jwt_private_key: str
    jwt_public_keys: dict[str, str]
    jwt_key_id: str
    jwt_algorithm: str
    run_semaphore: asyncio.Semaphore
    conditions: dict[str, asyncio.Condition] = field(default_factory=dict)
    event_locks: dict[str, asyncio.Lock] = field(default_factory=dict)
    cancel_flags: dict[str, asyncio.Event] = field(default_factory=dict)
    active_run_tasks: dict[str, asyncio.Task[None]] = field(default_factory=dict)
    active_user_runs: dict[str, int] = field(default_factory=dict)
    sse_per_user: dict[str, int] = field(default_factory=dict)
    queued_count: int = 0
    accepting_runs: bool = True

    def condition_for(self, key: str) -> asyncio.Condition:
        cond = self.conditions.get(key)
        if cond is None:
            cond = asyncio.Condition()
            self.conditions[key] = cond
        return cond

    def event_lock_for(self, run_id: str) -> asyncio.Lock:
        lock = self.event_locks.get(run_id)
        if lock is None:
            lock = asyncio.Lock()
            self.event_locks[run_id] = lock
        return lock

    def cancel_flag_for(self, run_id: str) -> asyncio.Event:
        ev = self.cancel_flags.get(run_id)
        if ev is None:
            ev = asyncio.Event()
            self.cancel_flags[run_id] = ev
        return ev

    async def notify(self, key: str) -> None:
        cond = self.condition_for(key)
        async with cond:
            cond.notify_all()

    async def shutdown(self) -> None:
        """Stop accepting runs, wait up to 30s for active runs, then close pools."""
        self.accepting_runs = False
        tasks = [t for t in self.active_run_tasks.values() if not t.done()]
        if tasks:
            _, pending = await asyncio.wait(tasks, timeout=30.0)
            for p in pending:
                p.cancel()
            if pending:
                await asyncio.gather(*pending, return_exceptions=True)
        if isinstance(self.bie, InProcessBieClient):
            self.bie.shutdown()
        if isinstance(self.model, HttpModelClient):
            await self.model.aclose()
        if isinstance(self.narrator, HttpNarratorClient):
            await self.narrator.aclose()
        await self.db.dispose()

    def client_services_map(self) -> dict[str, object]:
        return {
            "bie": self.bie,
            "model": self.model,
            "narrator": self.narrator,
            "knowledge": self.knowledge,
        }


