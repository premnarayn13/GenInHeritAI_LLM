"""Conversation and session memory repository with mandatory AccessScope (Part 5.3, 6)."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.clock import Clock
from app.core.encryption import decrypt_field, encrypt_field
from app.core.errors import ScopeError
from app.core.hashing import blake2b_hex
from app.core.ids import IdProvider
from app.core.security import AccessScope
from app.store.models import (
    AnswerRow,
    ClaimRow,
    ConversationRow,
    MessageRow,
    RunRow,
    SessionEntityRow,
)


def _scope_fam(scope: AccessScope) -> str:
    if not scope.family_id:
        raise ScopeError("Family scope required")
    return scope.family_id


class ConversationRepository:
    """Repository for immutable conversation messages and session entities."""

    def __init__(self, session: AsyncSession, clock: Clock, ids: IdProvider) -> None:
        self._session = session
        self._clock = clock
        self._ids = ids

    async def create_conversation(
        self,
        scope: AccessScope,
        *,
        title: str = "",
    ) -> ConversationRow:
        fam_id = _scope_fam(scope)
        row = ConversationRow(
            id=self._ids.new("conversation"),
            family_id=fam_id,
            user_id=scope.principal_id,
            role_at_creation=scope.role,
            title=title,
            archived_at=None,
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def get_conversation(self, scope: AccessScope, *, conversation_id: str) -> ConversationRow:
        fam_id = _scope_fam(scope)
        stmt = select(ConversationRow).where(
            ConversationRow.id == conversation_id,
            ConversationRow.family_id == fam_id,
        )
        if scope.role != "ADMIN":
            stmt = stmt.where(ConversationRow.user_id == scope.principal_id)
        res = await self._session.execute(stmt)
        row = res.scalar_one_or_none()
        if row is None:
            raise ScopeError("Conversation not found")
        return row

    async def list_conversations(
        self,
        scope: AccessScope,
        *,
        limit: int = 50,
    ) -> list[ConversationRow]:
        fam_id = _scope_fam(scope)
        stmt = select(ConversationRow).where(
            ConversationRow.family_id == fam_id,
            ConversationRow.user_id == scope.principal_id,
        )
        res = await self._session.execute(stmt.order_by(ConversationRow.created_at.desc()).limit(min(limit, 100)))
        return list(res.scalars().all())

    async def append_message(
        self,
        scope: AccessScope,
        *,
        conversation_id: str,
        author: str,
        plaintext: str,
        dek: bytes,
        entities: dict[str, Any] | None = None,
        run_id: str | None = None,
    ) -> MessageRow:
        fam_id = _scope_fam(scope)
        await self.get_conversation(scope, conversation_id=conversation_id)
        max_seq_res = await self._session.execute(
            select(func.coalesce(func.max(MessageRow.seq), 0)).where(MessageRow.conversation_id == conversation_id)
        )
        next_seq = int(max_seq_res.scalar_one()) + 1
        msg_id = self._ids.new("message")
        enc = encrypt_field(plaintext, dek, table="messages", column="content_enc", row_id=msg_id)
        digest = blake2b_hex({"conversation_id": conversation_id, "seq": next_seq, "content": plaintext})
        row = MessageRow(
            id=msg_id,
            conversation_id=conversation_id,
            family_id=fam_id,
            seq=next_seq,
            author=author,
            run_id=run_id,
            content_enc=enc,
            content_hash=digest,
            entities_json=json.dumps(entities or {}, sort_keys=True),
            created_at=self._clock.now(),
        )
        self._session.add(row)
        await self._session.flush()
        return row

    async def list_messages(
        self,
        scope: AccessScope,
        *,
        conversation_id: str,
        dek: bytes,
        after_seq: int = 0,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        _scope_fam(scope)
        await self.get_conversation(scope, conversation_id=conversation_id)
        res = await self._session.execute(
            select(MessageRow)
            .where(
                MessageRow.conversation_id == conversation_id,
                MessageRow.seq > after_seq,
            )
            .order_by(MessageRow.seq.asc())
            .limit(min(limit, 100))
        )
        out: list[dict[str, Any]] = []
        for row in res.scalars().all():
            content = decrypt_field(row.content_enc, dek, table="messages", column="content_enc", row_id=row.id)
            out.append(
                {
                    "id": row.id,
                    "seq": row.seq,
                    "author": row.author,
                    "run_id": row.run_id,
                    "content": content,
                    "entities": json.loads(row.entities_json),
                    "created_at": row.created_at,
                }
            )
        return out

    async def search_metadata(
        self,
        scope: AccessScope,
        *,
        conversation_id: str,
        entity_token: str,
    ) -> list[MessageRow]:
        """Search messages using metadata/entities only (never plaintext content)."""
        _scope_fam(scope)
        await self.get_conversation(scope, conversation_id=conversation_id)
        res = await self._session.execute(
            select(MessageRow).where(
                MessageRow.conversation_id == conversation_id,
                MessageRow.entities_json.contains(entity_token),
            )
        )
        return list(res.scalars().all())

    async def save_session_entities(
        self,
        scope: AccessScope,
        *,
        conversation_id: str,
        entities: list[dict[str, Any]],
    ) -> None:
        fam_id = _scope_fam(scope)
        await self.get_conversation(scope, conversation_id=conversation_id)
        await self._session.execute(delete(SessionEntityRow).where(SessionEntityRow.conversation_id == conversation_id))
        now = self._clock.now()
        for item in entities:
            self._session.add(
                SessionEntityRow(
                    id=self._ids.new("evidence"),
                    conversation_id=conversation_id,
                    family_id=fam_id,
                    slot_kind=str(item["slot_kind"]),
                    entity_ref=str(item["entity_ref"]),
                    last_turn_seq=int(item["last_turn_seq"]),
                    salience=float(item["salience"]),
                    created_at=now,
                )
            )
        await self._session.flush()

    async def load_session_entities(self, scope: AccessScope, *, conversation_id: str) -> list[SessionEntityRow]:
        _scope_fam(scope)
        await self.get_conversation(scope, conversation_id=conversation_id)
        res = await self._session.execute(
            select(SessionEntityRow)
            .where(SessionEntityRow.conversation_id == conversation_id)
            .order_by(SessionEntityRow.salience.desc())
        )
        return list(res.scalars().all())

    async def delete_conversation(self, scope: AccessScope, *, conversation_id: str) -> None:
        """Delete messages, answers, claims, and session entities; retain audit hashes (Part 5.6)."""
        _scope_fam(scope)
        conv = await self.get_conversation(scope, conversation_id=conversation_id)
        run_ids_res = await self._session.execute(select(RunRow.id).where(RunRow.conversation_id == conversation_id))
        run_ids = list(run_ids_res.scalars().all())
        if run_ids:
            await self._session.execute(delete(ClaimRow).where(ClaimRow.run_id.in_(run_ids)))
            await self._session.execute(delete(AnswerRow).where(AnswerRow.run_id.in_(run_ids)))
        await self._session.execute(delete(SessionEntityRow).where(SessionEntityRow.conversation_id == conversation_id))
        await self._session.execute(delete(MessageRow).where(MessageRow.conversation_id == conversation_id))
        await self._session.execute(delete(ConversationRow).where(ConversationRow.id == conv.id))
        await self._session.flush()
