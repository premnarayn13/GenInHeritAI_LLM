"""Database engine, session factory, pool instrumentation, and RLS helper (Part 5 & 10.4)."""

from __future__ import annotations

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from typing import Protocol

from sqlalchemy import event, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings
from app.core.metrics import DB_POOL_IN_USE
from app.store.models import Base


class _CursorProto(Protocol):
    def execute(self, sql: str) -> object: ...
    def close(self) -> object: ...


class _ConnProto(Protocol):
    def cursor(self) -> _CursorProto: ...


def create_engine_from_settings(settings: Settings) -> AsyncEngine:
    """Create SQLAlchemy async engine configured per Part 10.4."""
    url = settings.database_url
    is_sqlite = url.startswith("sqlite")
    if is_sqlite:
        engine = create_async_engine(url, echo=settings.db_echo, connect_args={"timeout": 30.0})

        @event.listens_for(engine.sync_engine, "connect")
        def _set_sqlite_pragmas(dbapi_conn: _ConnProto, _conn_rec: object) -> None:
            cursor = dbapi_conn.cursor()
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA busy_timeout=30000")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    else:
        engine = create_async_engine(
            url,
            echo=settings.db_echo,
            pool_size=settings.db_pool_size,
            max_overflow=settings.db_max_overflow,
            pool_timeout=settings.db_pool_timeout,
            pool_pre_ping=True,
            pool_recycle=settings.db_pool_recycle,
            connect_args={"command_timeout": 10},
        )

    @event.listens_for(engine.sync_engine, "checkout")
    def _on_checkout(_dbapi_conn: object, _conn_rec: object, _conn_proxy: object) -> None:
        DB_POOL_IN_USE.inc()

    @event.listens_for(engine.sync_engine, "checkin")
    def _on_checkin(_dbapi_conn: object, _conn_rec: object) -> None:
        DB_POOL_IN_USE.dec()

    return engine


class DatabaseManager:
    """Lifecycle-managed async database pool and session factory."""

    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine
        self._factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
            engine,
            expire_on_commit=False,
            class_=AsyncSession,
        )

    @asynccontextmanager
    async def session(self, *, rls_family_ids: tuple[str, ...] = ()) -> AsyncGenerator[AsyncSession, None]:
        """Yield a transaction-scoped async session with optional PostgreSQL RLS binding."""
        async with self._factory() as sess:
            try:
                if rls_family_ids and sess.bind is not None and sess.bind.dialect.name == "postgresql":
                    joined = ",".join(f.replace("'", "") for f in rls_family_ids)
                    await sess.execute(text("SELECT set_config('app.family_ids', :v, true)"), {"v": joined})
                yield sess
                await sess.commit()
            except Exception:
                await sess.rollback()
                raise

    async def create_schema(self) -> None:
        """Create schema tables (dev/tests only; production uses Alembic)."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def ping(self) -> bool:
        """Verify database connectivity."""
        async with self.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return True

    async def dispose(self) -> None:
        """Dispose all pooled connections cleanly on shutdown."""
        await self.engine.dispose()
