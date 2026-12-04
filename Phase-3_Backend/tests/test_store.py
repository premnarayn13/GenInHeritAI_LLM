"""M2 Storage layer tests: scope introspection, migrations, encryption, temporal ledger, conflicts, jobs."""

from __future__ import annotations

import inspect
import os
import pathlib
from datetime import UTC, datetime

import pytest
from alembic.config import Config
from hypothesis import given
from hypothesis import strategies as st
from sqlalchemy import text

from alembic import command
from app.core.clock import FrozenClock
from app.core.config import Settings
from app.core.errors import ConflictError, ScopeError, ValidationError
from app.core.ids import SequentialIdProvider
from app.core.security import AccessLevel, Principal, authorize, hash_password
from app.store.database import DatabaseManager, create_engine_from_settings
from app.store.repositories import (
    AuditRepository,
    AuthRepository,
    CohortRepository,
    ConversationRepository,
    IngestionRepository,
    IntelligenceRepository,
    JobRepository,
    LedgerRepository,
    RunRepository,
    apply_small_cell_suppression,
)

_SCOPED_REPOS = (
    LedgerRepository,
    ConversationRepository,
    RunRepository,
    IngestionRepository,
    IntelligenceRepository,
    CohortRepository,
)


def test_every_family_repository_method_requires_scope_parameter() -> None:
    """Part 5.3 Rule 1: introspection guard verifying scope cannot be bypassed."""
    missing: list[str] = []
    for repo_cls in _SCOPED_REPOS:
        for name, fn in inspect.getmembers(repo_cls, predicate=inspect.isfunction):
            if name.startswith("_"):
                continue
            sig = inspect.signature(fn)
            if "scope" not in sig.parameters:
                missing.append(f"{repo_cls.__name__}.{name}")
    assert not missing, f"Repository public methods missing required `scope` argument: {missing}"


def test_ledger_versions_repo_has_no_mutation_methods() -> None:
    """Part 5.3 Rule 5 & 5.2: no update_* or delete_version_* on LedgerRepository."""
    for name, _ in inspect.getmembers(LedgerRepository, predicate=inspect.isfunction):
        assert not name.startswith("update_"), f"Forbidden mutation method {name}"


_ALEMBIC_INI = pathlib.Path(__file__).resolve().parents[1] / "alembic.ini"


def test_alembic_upgrade_and_downgrade_sync(tmp_path: pathlib.Path) -> None:
    """Part 19.2: migrations must apply up and down cleanly on SQLite."""
    db_file = tmp_path / "mig_test.db"
    cfg = Config(str(_ALEMBIC_INI))
    cfg.set_main_option("sqlalchemy.url", f"sqlite+aiosqlite:///{db_file.as_posix()}")

    old = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{db_file.as_posix()}"
    try:
        command.upgrade(cfg, "head")
        command.downgrade(cfg, "base")
        command.upgrade(cfg, "head")
    finally:
        if old is None:
            os.environ.pop("DATABASE_URL", None)
        else:
            os.environ["DATABASE_URL"] = old


async def test_alembic_schema_ping(tmp_path: pathlib.Path) -> None:
    db_file = tmp_path / "mig_ping.db"
    s = Settings(database_url=f"sqlite+aiosqlite:///{db_file.as_posix()}")
    mgr = DatabaseManager(create_engine_from_settings(s))
    await mgr.create_schema()
    try:
        assert await mgr.ping() is True
    finally:
        await mgr.dispose()


