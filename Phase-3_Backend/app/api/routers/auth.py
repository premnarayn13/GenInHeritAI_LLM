"""Auth, caller introspection, and role-filtered registry routes (Part 14.2, 15.1)."""

from __future__ import annotations

import secrets
from datetime import timedelta

from fastapi import APIRouter, Request

from app.api.deps import ContainerDep, PrincipalDep
from app.api.schemas import MeResponse, RefreshRequest, RegistryEntryOut, TokenRequest, TokenResponse
from app.core.errors import AppError, AuthError, ErrorCode
from app.core.security import (
    create_access_token,
    hash_email,
    verify_password,
)
from app.orchestrator.contracts import Role
from app.store.repositories import AuditRepository, AuthRepository

router = APIRouter(tags=["auth"])


@router.post("/auth/token", response_model=TokenResponse)
async def issue_token(
    body: TokenRequest,
    request: Request,
    container: ContainerDep,
) -> TokenResponse:
    """Authenticate email/password with constant-time argon2id + exponential failure throttling."""
    email_key = hash_email(body.email)
    lock_rem = container.login_throttle.check_allowed(email_key)
    if lock_rem > 0:
        raise AppError(
            ErrorCode.E_RATE,
            "Too many failed login attempts",
            retry_after=max(1, int(lock_rem)),
        )

    async with container.db.session() as session:
        auth_repo = AuthRepository(session, container.clock, container.ids)
        user = await auth_repo.get_user_by_email(body.email)
        pw_ok = verify_password(body.password, user.password_hash if user else None)
        if user is None or user.status != "active" or not pw_ok:
            container.login_throttle.record_failure(email_key)
            await AuditRepository(session, container.clock).append(
                {
                    "actor_id": user.id if user else "anonymous",
                    "actor_role": user.role if user else "anonymous",
                    "action": "auth.login_failed",
                    "request_id": str(getattr(request.state, "request_id", "")),
                    "outcome": "denied",
                }
            )
            await session.commit()
            raise AuthError("Invalid email or password")

        container.login_throttle.record_success(email_key)
        principal = await auth_repo.get_principal(user.id)
        refresh_raw = secrets.token_urlsafe(32)
        await auth_repo.issue_refresh_token(user_id=user.id, raw_token=refresh_raw, jti=secrets.token_hex(12))
        expires_td = timedelta(minutes=container.settings.jwt_access_token_expire_minutes)
        access = create_access_token(
            subject=principal.user_id,
            role=principal.role,
            fam={k: v.value for k, v in principal.family_scopes.items()},
            algorithm=container.jwt_algorithm,
            private_key_pem=container.jwt_private_key,
            kid=container.jwt_key_id,
            issuer=container.settings.jwt_issuer,
            audience=container.settings.jwt_audience,
            clock=container.clock,
            expires_in=expires_td,
            cohort_scopes=list(principal.cohort_scopes),
            released_views=dict(principal.released_views),
        )
        await AuditRepository(session, container.clock).append(
            {
                "actor_id": principal.user_id,
                "actor_role": principal.role,
                "action": "auth.login",
                "request_id": str(getattr(request.state, "request_id", "")),
                "outcome": "ok",
            }
        )
        await session.commit()
        return TokenResponse(
            access_token=access,
            refresh_token=refresh_raw,
            expires_in=int(expires_td.total_seconds()),
            role=principal.role,
            user_id=principal.user_id,
        )


@router.post("/auth/refresh", response_model=TokenResponse)
async def refresh_token(
    body: RefreshRequest,
    container: ContainerDep,
) -> TokenResponse:
    """Rotate refresh token atomically and issue fresh short-lived access JWT."""
    new_refresh = secrets.token_urlsafe(32)
    async with container.db.session() as session:
        auth_repo = AuthRepository(session, container.clock, container.ids)
        user_id = await auth_repo.rotate_refresh_token(
            raw_token=body.refresh_token,
            new_raw_token=new_refresh,
            new_jti=secrets.token_hex(12),
        )
        principal = await auth_repo.get_principal(user_id)
        expires_td = timedelta(minutes=container.settings.jwt_access_token_expire_minutes)
        access = create_access_token(
            subject=principal.user_id,
            role=principal.role,
            fam={k: v.value for k, v in principal.family_scopes.items()},
            algorithm=container.jwt_algorithm,
            private_key_pem=container.jwt_private_key,
            kid=container.jwt_key_id,
            issuer=container.settings.jwt_issuer,
            audience=container.settings.jwt_audience,
            clock=container.clock,
            expires_in=expires_td,
            cohort_scopes=list(principal.cohort_scopes),
            released_views=dict(principal.released_views),
        )
        await session.commit()
        return TokenResponse(
            access_token=access,
            refresh_token=new_refresh,
            expires_in=int(expires_td.total_seconds()),
            role=principal.role,
            user_id=principal.user_id,
        )


@router.get("/me", response_model=MeResponse)
async def get_me(
    principal: PrincipalDep,
    container: ContainerDep,
) -> MeResponse:
    return MeResponse(
        user_id=principal.user_id,
        role=principal.role,
        family_scopes={k: v.value for k, v in principal.family_scopes.items()},
        cohort_scopes=list(principal.cohort_scopes),
        feature_flags={
            "narrator_enabled": container.settings.narrator_enabled,
            "deep_mode_enabled": True,
        },
    )


@router.get("/registry", response_model=list[RegistryEntryOut])
async def get_role_registry(
    principal: PrincipalDep,
    container: ContainerDep,
) -> list[RegistryEntryOut]:
    role_filter = Role.CLINICIAN if principal.role == "ADMIN" else Role(principal.role)
    entries: list[RegistryEntryOut] = []
    for fid in container.registry.ids():
        spec = container.registry.spec(fid)
        if spec.visible and role_filter in spec.roles:
            entries.append(
                RegistryEntryOut(
                    id=spec.id,
                    name=spec.name,
                    op=spec.op.value,
                    trace_title=spec.trace_title,
                )
            )
    return entries
