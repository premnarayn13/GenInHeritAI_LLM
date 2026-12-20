"""Conversation CRUD and cursor-paginated chat history endpoints (Part 6 & 14.2)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query, Response, status

from app.api.deps import ContainerDep, PrincipalDep
from app.api.schemas import CreateConversationRequest
from app.services import conversation_service

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_conversation(
    body: CreateConversationRequest,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await conversation_service.create_conversation(
        container, principal, family_id=body.family_id, title=body.title
    )


@router.get("")
async def list_conversations(
    principal: PrincipalDep,
    container: ContainerDep,
    family_id: str = Query(min_length=1),
    limit: int = Query(default=50, ge=1, le=100),
) -> list[dict[str, Any]]:
    return await conversation_service.list_conversations(container, principal, family_id=family_id, limit=limit)


@router.get("/search")
async def search_conversations(
    principal: PrincipalDep,
    container: ContainerDep,
    family_id: str = Query(min_length=1),
    q: str = Query(min_length=1),
) -> list[dict[str, Any]]:
    return await conversation_service.search_conversation_metadata(
        container, principal, family_id=family_id, entity_query=q
    )


@router.get("/{conversation_id}")
async def get_conversation(
    conversation_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await conversation_service.get_conversation(container, principal, conversation_id)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> Response:
    await conversation_service.delete_conversation(container, principal, conversation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{conversation_id}/messages")
async def list_messages(
    conversation_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
    cursor: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> dict[str, Any]:
    return await conversation_service.list_messages(
        container, principal, conversation_id, after_seq=cursor, limit=limit
    )
