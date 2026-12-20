"""Family, ledger, pedigree, insights, and property-graph endpoints (Part 14.2)."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Query

from app.api.deps import ContainerDep, PrincipalDep
from app.services import family_service

router = APIRouter(prefix="/families", tags=["families"])


@router.get("")
async def list_families(
    principal: PrincipalDep,
    container: ContainerDep,
) -> list[dict[str, Any]]:
    return await family_service.list_accessible_families(container, principal)


@router.get("/{family_id}")
async def get_family(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> dict[str, Any]:
    return await family_service.get_family_summary(container, principal, family_id)


@router.get("/{family_id}/ledger")
async def get_family_ledger(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
    version: int | None = Query(default=None, ge=1),
) -> dict[str, Any]:
    return await family_service.get_role_filtered_ledger(container, principal, family_id, version=version)


@router.get("/{family_id}/versions")
async def get_family_versions(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
) -> list[dict[str, Any]]:
    return await family_service.get_family_versions(container, principal, family_id)


@router.get("/{family_id}/pedigree")
async def get_family_pedigree(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
    version: int | None = Query(default=None, ge=1),
    focus: str | None = Query(default=None),
) -> dict[str, Any]:
    return await family_service.get_family_pedigree(container, principal, family_id, version=version, focus=focus)


@router.get("/{family_id}/insights")
async def get_family_insights(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
    type: str | None = Query(default=None),
    status: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    return await family_service.get_family_insights(container, principal, family_id, insight_type=type, status=status)


@router.get("/{family_id}/graph")
async def get_family_graph(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
    center: str | None = Query(default=None),
    radius: int = Query(default=2, ge=1, le=5),
) -> dict[str, Any]:
    return await family_service.get_family_subgraph(container, principal, family_id, center=center, radius=radius)


@router.get("/{family_id}/graph/explain")
async def explain_family_graph(
    family_id: str,
    principal: PrincipalDep,
    container: ContainerDep,
    src: str = Query(min_length=1),
    dst: str = Query(min_length=1),
) -> list[dict[str, str]]:
    return await family_service.explain_graph_path(container, principal, family_id, src=src, dst=dst)
