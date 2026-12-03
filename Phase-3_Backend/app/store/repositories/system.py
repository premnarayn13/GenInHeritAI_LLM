"""System repositories: authentication, append-only audit log, and outbox job queue."""

from __future__ import annotations

import json
from datetime import timedelta
from typing import Any

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.encryption import rotate_master_key
from app.core.errors import AuthError, ErrorCode
from app.core.hashing import blake2b_hex
from app.core.ids import IdProvider
from app.core.security import AccessLevel, Principal, hash_email, hash_token
from app.store.models import (
    AuditLogRow,
    FamilyAccessRow,
    FamilyKeyRow,
    JobRow,
    RefreshTokenRow,
    UserRow,
)

_AUDIT_GENESIS = "0" * 32


class AuthRepository:
    """User credential, refresh token, and master-key rotation repository."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def create_user(
        self,
        *,
        email: str,
        display_name: str,
        role: str,
        password_hash: str,
    ) -> UserRow:
        row = UserRow(
            id=self._ids.new("user"),
            email_hash=hash_email(email),
            display_name=display_name,
            role=role,
            password_hash=password_hash,
            status="active",
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def get_user_by_email(self, email: str) -> UserRow | None:
        eh = hash_email(email)
        res = await self._session.execute(select(UserRow).where(UserRow.email_hash == eh))
        return res.scalar_one_or_none()

    async def get_principal(self, user_id: str) -> Principal:
        u_res = await self._session.execute(select(UserRow).where(UserRow.id == user_id, UserRow.status == "active"))
        user = u_res.scalar_one_or_none()
        if user is None:
            raise AuthError("User not found or inactive")
        a_res = await self._session.execute(select(FamilyAccessRow).where(FamilyAccessRow.user_id == user_id))
        fam_scopes: dict[str, AccessLevel] = {}
        released: dict[str, bool] = {}
        for acc in a_res.scalars().all():
            fam_scopes[acc.family_id] = AccessLevel(acc.access_level)
            released[acc.family_id] = bool(acc.released_view)
        return Principal(
            user_id=user.id,
            role=user.role,
            family_scopes=fam_scopes,
            released_views=released,
        )

    async def issue_refresh_token(
        self, *, user_id: str, raw_token: str, jti: str, ttl_days: int = 7
    ) -> RefreshTokenRow:
        now = self._clock.now()
        row = RefreshTokenRow(
            id=self._ids.new("event"),
            user_id=user_id,
            token_hash=hash_token(raw_token),
            jti=jti,
            expires_at=now + timedelta(days=ttl_days),
            revoked_at=None,
            created_at=now,
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def rotate_refresh_token(self, *, raw_token: str, new_raw_token: str, new_jti: str) -> str:
        th = hash_token(raw_token)
        res = await self._session.execute(select(RefreshTokenRow).where(RefreshTokenRow.token_hash == th))
        row = res.scalar_one_or_none()
        now = self._clock.now()
        exp = (
            row.expires_at.replace(tzinfo=now.tzinfo)
            if row and row.expires_at.tzinfo is None
            else (row.expires_at if row else now)
        )
        if row is None or row.revoked_at is not None or exp <= now:
            raise AuthError("Refresh token invalid or revoked")
        row.revoked_at = now
        await self.issue_refresh_token(user_id=row.user_id, raw_token=new_raw_token, jti=new_jti)
        return row.user_id

    async def rotate_all_master_keys(
        self,
        *,
        old_master_key: bytes,
        new_master_key: bytes,
        new_master_key_id: str,
    ) -> int:
        """Re-wrap every family DEK under `new_master_key` without re-encrypting rows (Part 5.5)."""
        res = await self._session.execute(select(FamilyKeyRow))
        rows = list(res.scalars().all())
        for row in rows:
            row.wrapped_data_key = rotate_master_key(
                row.wrapped_data_key,
                old_master_key,
                new_master_key,
                family_id=row.family_id,
            )
            row.master_key_id = new_master_key_id
        await self._session.flush()
        return len(rows)


class AuditRepository:
    """Append-only hash-chained persistent audit log (Part 5.2, 15.5)."""

    def __init__(self, session: AsyncSession, clock: Clock) -> None:
        self._session = session
        self._clock = clock

    async def append(self, record: dict[str, Any]) -> AuditLogRow:
        res = await self._session.execute(select(AuditLogRow).order_by(AuditLogRow.seq.desc()).limit(1))
        last = res.scalar_one_or_none()
        prev_hash = last.hash if last is not None else _AUDIT_GENESIS
        next_seq = (last.seq + 1) if last is not None else 1
        digest = blake2b_hex({"seq": next_seq, "prev": prev_hash, "record": record}, digest_size=16)
        row = AuditLogRow(
            seq=next_seq,
            prev_hash=prev_hash,
            hash=digest,
            record_json=json.dumps(record, sort_keys=True),
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def verify_all(self) -> tuple[bool, int]:
        """Verify entire persistent audit hash chain. Returns (ok, checked_count)."""
        res = await self._session.execute(
            select(AuditLogRow).order_by(AuditLogRow.seq.asc()).execution_options(populate_existing=True)
        )
        rows = list(res.scalars().all())
        prev = _AUDIT_GENESIS
        for i, row in enumerate(rows, start=1):
            if row.seq != i or row.prev_hash != prev:
                return False, i
            rec = json.loads(row.record_json)
            expected = blake2b_hex({"seq": row.seq, "prev": row.prev_hash, "record": rec}, digest_size=16)
            if row.hash != expected:
                return False, i
            prev = row.hash
        return True, len(rows)


class JobRepository:
    """Database outbox queue with dedupe_key and dead-letter handling (Part 16.1)."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def enqueue(
        self,
        *,
        kind: str,
        payload: dict[str, Any],
        dedupe_key: str | None = None,
        max_attempts: int = 5,
    ) -> JobRow:
        if dedupe_key is not None:
            res = await self._session.execute(
                select(JobRow).where(
                    JobRow.dedupe_key == dedupe_key,
                    JobRow.status.in_(("pending", "locked")),
                )
            )
            existing = res.scalar_one_or_none()
            if existing is not None:
                return existing

        now = self._clock.now()
        row = JobRow(
            id=self._ids.new("job"),
            kind=kind,
            payload_json=json.dumps(payload, sort_keys=True),
            status="pending",
            attempts=0,
            max_attempts=max_attempts,
            run_after=now,
            locked_by=None,
            locked_at=None,
            last_error_code=None,
            dedupe_key=dedupe_key,
            created_at=now,
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def claim_next(self, *, worker_id: str) -> JobRow | None:
        now = self._clock.now()
        stmt = (
            select(JobRow)
            .where(JobRow.status == "pending", JobRow.run_after <= now)
            .order_by(JobRow.created_at.asc())
            .limit(1)
        )
        if self._session.bind is not None and self._session.bind.dialect.name == "postgresql":
            stmt = stmt.with_for_update(skip_locked=True)
        res = await self._session.execute(stmt)
        job = res.scalar_one_or_none()
        if job is None:
            return None
        job.status = "locked"
        job.locked_by = worker_id
        job.locked_at = now
        job.attempts += 1
        await self._session.flush()
        return job

    async def mark_done(self, *, job_id: str) -> None:
        await self._session.execute(update(JobRow).where(JobRow.id == job_id).values(status="done", locked_by=None))

    async def mark_failed(self, *, job_id: str, error_code: str = ErrorCode.E_INTERNAL.value) -> str:
        res = await self._session.execute(select(JobRow).where(JobRow.id == job_id))
        job = res.scalar_one_or_none()
        if job is None:
            return "missing"
        if job.attempts >= job.max_attempts:
            job.status = "dead"
        else:
            job.status = "pending"
            job.run_after = self._clock.now() + timedelta(seconds=2**job.attempts)
        job.locked_by = None
        job.last_error_code = error_code
        await self._session.flush()
        return job.status

    async def list_jobs(self, *, limit: int = 100) -> list[JobRow]:
        res = await self._session.execute(select(JobRow).order_by(JobRow.created_at.desc()).limit(min(limit, 100)))
        return list(res.scalars().all())
