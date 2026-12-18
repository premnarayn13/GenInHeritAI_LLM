"""Conversation management and encrypted cursor-paginated chat history service (Part 6)."""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select

from app.core.errors import ScopeError
from app.core.security import AccessLevel, Principal, authorize, sanitize_user_text
from app.services.container import AppContainer
from app.store.models import ConversationRow, FamilyRow
from app.store.repositories import ConversationRepository, LedgerRepository


def _ledger_repo(container: AppContainer, session: Any) -> LedgerRepository:
    return LedgerRepository(
        session,
        container.clock,
        container.ids,
        container.settings.master_key_bytes(),
        container.settings.master_data_key_id,
    )


async def create_conversation(
    container: AppContainer,
    principal: Principal,
    *,
    family_id: str,
    title: str = "",
) -> dict[str, Any]:
    clean_title = sanitize_user_text(title, max_length=120) if title.strip() else "New genetic consultation"
    async with container.db.session() as session:
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == family_id))
        fam = fam_res.scalar_one_or_none()
        if fam is None:
            raise ScopeError("Family not found")
        scope = authorize(
            principal,
            family_id=family_id,
            required_level=AccessLevel.READ,
            is_synthetic_family=fam.is_synthetic,
        )
        row = await ConversationRepository(session, container.clock, container.ids).create_conversation(
            scope, title=clean_title
        )
        await session.commit()
        return {
            "id": row.id,
            "family_id": row.family_id,
            "title": row.title,
            "role": row.role_at_creation,
            "created_at": row.created_at.isoformat(),
        }


async def list_conversations(
    container: AppContainer,
    principal: Principal,
    *,
    family_id: str,
    limit: int = 50,
) -> list[dict[str, Any]]:
    async with container.db.session() as session:
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == family_id))
        fam = fam_res.scalar_one_or_none()
        if fam is None:
            raise ScopeError("Family not found")
        scope = authorize(
            principal,
            family_id=family_id,
            required_level=AccessLevel.READ,
            is_synthetic_family=fam.is_synthetic,
        )
        rows = await ConversationRepository(session, container.clock, container.ids).list_conversations(
            scope, limit=min(limit, 100)
        )
        return [
            {
                "id": r.id,
                "family_id": r.family_id,
                "title": r.title,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]


async def get_conversation(
    container: AppContainer,
    principal: Principal,
    conversation_id: str,
) -> dict[str, Any]:
    async with container.db.session() as session:
        c_res = await session.execute(select(ConversationRow).where(ConversationRow.id == conversation_id))
        crow = c_res.scalar_one_or_none()
        if crow is None:
            raise ScopeError("Conversation not found")
        fam_res = await session.execute(select(FamilyRow).where(FamilyRow.id == crow.family_id))
        fam = fam_res.scalar_one()
        scope = authorize(
            principal,
            family_id=crow.family_id,
            required_level=AccessLevel.READ,
            is_synthetic_family=fam.is_synthetic,
        )
        row = await ConversationRepository(session, container.clock, container.ids).get_conversation(
            scope, conversation_id=conversation_id
        )
        return {
            "id": row.id,
            "family_id": row.family_id,
            "title": row.title,
            "role": row.role_at_creation,
            "created_at": row.created_at.isoformat(),
        }


