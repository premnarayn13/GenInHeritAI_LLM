"""FastAPI dependency helpers with Annotated type aliases (no B008)."""

from __future__ import annotations

from typing import Annotated, cast

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.errors import AuthError, PolicyError
from app.core.security import Principal, decode_access_token
from app.services.container import AppContainer

_bearer_scheme = HTTPBearer(auto_error=False)


def get_container(request: Request) -> AppContainer:
    return cast(AppContainer, request.app.state.container)


ContainerDep = Annotated[AppContainer, Depends(get_container)]
BearerDep = Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer_scheme)]


async def get_current_principal(
    container: ContainerDep,
    credentials: BearerDep,
) -> Principal:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise AuthError("Missing Bearer authentication token")
    return decode_access_token(
        credentials.credentials,
        algorithm=container.jwt_algorithm,
        public_keys=container.jwt_public_keys,
        issuer=container.settings.jwt_issuer,
        audience=container.settings.jwt_audience,
        leeway_seconds=container.settings.jwt_leeway_seconds,
    )


PrincipalDep = Annotated[Principal, Depends(get_current_principal)]


async def require_admin(principal: PrincipalDep) -> Principal:
    if principal.role != "ADMIN":
        raise PolicyError("Admin role required")
    return principal


AdminDep = Annotated[Principal, Depends(require_admin)]
