"""Ingestion upload, status, SSE progress stream, commit, and reject endpoints (Part 12.3)."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator
from email.parser import BytesParser
from email.policy import default as default_policy
from typing import Any, Literal, cast

from fastapi import APIRouter, Request, status
from fastapi.responses import StreamingResponse

from app.api.deps import ContainerDep, PrincipalDep
from app.api.schemas import CommitIngestionRequest, JsonIngestionRequest
from app.core.errors import ErrorCode, ValidationError
from app.ingestion.parsers import IngestionFormat
from app.services import ingestion_service

router = APIRouter(tags=["ingestions"])


def _parse_multipart_body(
    content_type: str,
    body: bytes,
) -> tuple[IngestionFormat, Literal["individuals", "variants", "phenotypes"], bytes]:
    raw_msg = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("latin-1") + body
    msg = BytesParser(policy=default_policy).parsebytes(raw_msg)
    fields: dict[str, bytes] = {}
    if msg.is_multipart():
        for part in msg.iter_parts():
            name = part.get_param("name", header="content-disposition")
            if isinstance(name, str):
                raw_part = part.get_payload(decode=True)
                if isinstance(raw_part, bytes):
                    fields[name] = raw_part
                else:
                    fields[name] = str(part.get_payload()).encode("utf-8")
    fmt_raw = fields.get("format", b"GENINHERIT_JSON").decode("utf-8", errors="replace").strip()
    try:
        fmt = IngestionFormat(fmt_raw)
    except ValueError as exc:
        raise ValidationError(f"Unsupported ingestion format: {fmt_raw!r}") from exc
    raw_kind = fields.get("csv_table_type", b"individuals").decode("utf-8", errors="replace").strip()
    csv_kind: Literal["individuals", "variants", "phenotypes"] = "individuals"
    if raw_kind in ("individuals", "variants", "phenotypes"):
        csv_kind = cast(Literal["individuals", "variants", "phenotypes"], raw_kind)
    data_bytes = fields["file"] if "file" in fields else fields.get("payload", b"")
    return fmt, csv_kind, data_bytes


@router.post("/families/{family_id}/ingestions", status_code=status.HTTP_202_ACCEPTED)
async def create_ingestion(
    family_id: str,
    request: Request,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    content_type = request.headers.get("content-type", "")
    fmt = IngestionFormat.GENINHERIT_JSON
    csv_kind: Literal["individuals", "variants", "phenotypes"] = "individuals"

    if "multipart/form-data" in content_type:
        raw_body = await request.body()
        if len(raw_body) > container.settings.max_upload_bytes + 4096:
            raise ValidationError("Upload exceeds maximum size", code=ErrorCode.E_RESOURCE)
        fmt, csv_kind, raw_bytes = _parse_multipart_body(content_type, raw_body)
    else:
        raw_json = await request.json()
        body = JsonIngestionRequest.model_validate(raw_json)
        fmt = IngestionFormat(body.format)
        csv_kind = body.csv_table_type
        if isinstance(body.payload, dict):
            raw_bytes = json.dumps(body.payload).encode("utf-8")
        else:
            raw_bytes = body.payload.encode("utf-8")

    if len(raw_bytes) > container.settings.max_upload_bytes:
        raise ValidationError("Upload exceeds maximum size", code=ErrorCode.E_RESOURCE)

    return await ingestion_service.upload_and_stage_ingestion(
        container,
        principal,
        family_id,
        raw_bytes=raw_bytes,
        fmt=fmt,
        csv_table_type=csv_kind,
    )


@router.get("/ingestions/{ingestion_id}")
async def get_ingestion(
    ingestion_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await ingestion_service.get_ingestion_status(container, principal, ingestion_id)


@router.post("/ingestions/{ingestion_id}/commit")
async def commit_ingestion(
    ingestion_id: str,
    body: CommitIngestionRequest,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await ingestion_service.commit_ingestion(
        container,
        principal,
        ingestion_id,
        expected_parent_version=body.expected_parent_version,
    )


@router.post("/ingestions/{ingestion_id}/reject")
async def reject_ingestion(
    ingestion_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await ingestion_service.reject_ingestion(container, principal, ingestion_id)


@router.get("/ingestions/{ingestion_id}/events")
async def stream_ingestion_events(
    ingestion_id: str,
    request: Request,
    principal: PrincipalDep,
    container: ContainerDep,
) -> StreamingResponse:
    """SSE stream reporting staged/committed/rejected ingestion updates."""
    initial = await ingestion_service.get_ingestion_status(container, principal, ingestion_id)

    async def _gen() -> AsyncIterator[str]:
        yield f"id: 1\nevent: ingestion.status\ndata: {json.dumps(initial, sort_keys=True)}\n\n"
        if initial["status"] in ("committed", "rejected", "needs_review", "needs_data"):
            return
        cond = container.condition_for(f"ing:{ingestion_id}")
        for seq in range(2, 20):
            if await request.is_disconnected():
                return
            try:
                async with cond:
                    await asyncio.wait_for(cond.wait(), timeout=0.5)
            except TimeoutError:
                pass
            cur = await ingestion_service.get_ingestion_status(container, principal, ingestion_id)
            yield f"id: {seq}\nevent: ingestion.status\ndata: {json.dumps(cur, sort_keys=True)}\n\n"
            if cur["status"] in ("committed", "rejected", "needs_review", "needs_data"):
                return

    return StreamingResponse(
        _gen(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
