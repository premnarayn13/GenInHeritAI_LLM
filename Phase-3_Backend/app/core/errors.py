"""RFC 9457 Problem Details & stable Appendix C error codes."""

from __future__ import annotations

from enum import StrEnum
from http import HTTPStatus
from typing import Any


class ErrorCode(StrEnum):
    """Canonical stable error codes from Appendix C."""

    E_AUTH = "E_AUTH"
    E_POLICY = "E_POLICY"
    E_SCOPE = "E_SCOPE"
    E_VALIDATION = "E_VALIDATION"
    E_SLOT = "E_SLOT"
    E_DATA = "E_DATA"
    E_CONFLICT = "E_CONFLICT"
    E_IDEMPOTENCY = "E_IDEMPOTENCY"
    E_RATE = "E_RATE"
    E_TIMEOUT = "E_TIMEOUT"
    E_CONTRACT = "E_CONTRACT"
    E_TIER1 = "E_TIER1"
    E_TIER2 = "E_TIER2"
    E_LLM = "E_LLM"
    E_RESOURCE = "E_RESOURCE"
    E_BUDGET = "E_BUDGET"
    E_INTERRUPTED = "E_INTERRUPTED"
    E_INTERNAL = "E_INTERNAL"


_ERROR_STATUS: dict[ErrorCode, int] = {
    ErrorCode.E_AUTH: 401,
    ErrorCode.E_POLICY: 403,
    ErrorCode.E_SCOPE: 404,
    ErrorCode.E_VALIDATION: 422,
    ErrorCode.E_SLOT: 200,
    ErrorCode.E_DATA: 200,
    ErrorCode.E_CONFLICT: 409,
    ErrorCode.E_IDEMPOTENCY: 422,
    ErrorCode.E_RATE: 429,
    ErrorCode.E_TIMEOUT: 504,
    ErrorCode.E_CONTRACT: 500,
    ErrorCode.E_TIER1: 502,
    ErrorCode.E_TIER2: 502,
    ErrorCode.E_LLM: 502,
    ErrorCode.E_RESOURCE: 413,
    ErrorCode.E_BUDGET: 504,
    ErrorCode.E_INTERRUPTED: 503,
    ErrorCode.E_INTERNAL: 500,
}


class AppError(Exception):
    """Base application error serialisable to RFC 9457 Problem Details."""

    def __init__(
        self,
        code: ErrorCode,
        detail: str,
        *,
        status_override: int | None = None,
        retry_after: int | None = None,
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(detail)
        self.code = code
        self.detail = detail
        self._status_override = status_override
        self.retry_after = retry_after
        self.extra: dict[str, Any] = extra or {}

    @property
    def status_code(self) -> int:
        if self._status_override is not None:
            return self._status_override
        return _ERROR_STATUS.get(self.code, 500)

    def to_problem(self, *, request_id: str = "") -> dict[str, Any]:
        """Serialise to RFC 9457 application/problem+json without leaking internals."""
        safe_detail = "An internal error occurred" if self.code == ErrorCode.E_INTERNAL else self.detail
        problem: dict[str, Any] = {
            "type": f"https://geninherit.local/errors/{self.code.value.lower()}",
            "title": HTTPStatus(self.status_code).phrase,
            "status": self.status_code,
            "detail": safe_detail,
            "code": self.code.value,
            "request_id": request_id,
        }
        if self.code != ErrorCode.E_INTERNAL and self.extra:
            for k, v in self.extra.items():
                if k not in problem:
                    problem[k] = v
        return problem


class AuthError(AppError):
    def __init__(self, detail: str = "Authentication required", *, code: ErrorCode = ErrorCode.E_AUTH) -> None:
        super().__init__(code, detail)


class PolicyError(AppError):
    def __init__(self, detail: str = "Action not permitted by role policy") -> None:
        super().__init__(ErrorCode.E_POLICY, detail)


class ScopeError(AppError):
    def __init__(self, detail: str = "Resource not found") -> None:
        super().__init__(ErrorCode.E_SCOPE, detail)


class ValidationError(AppError):
    def __init__(
        self,
        detail: str,
        *,
        code: ErrorCode = ErrorCode.E_VALIDATION,
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(code, detail, extra=extra)


class ConflictError(AppError):
    def __init__(
        self,
        detail: str,
        *,
        code: ErrorCode = ErrorCode.E_CONFLICT,
        extra: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(code, detail, extra=extra)


class RateLimitError(AppError):
    def __init__(self, detail: str = "Rate limit exceeded", *, retry_after: int = 5) -> None:
        super().__init__(ErrorCode.E_RATE, detail, retry_after=retry_after)


class ResourceLimitError(AppError):
    def __init__(self, detail: str = "Resource limit exceeded") -> None:
        super().__init__(ErrorCode.E_RESOURCE, detail)


class InvalidTransition(AppError):
    """Raised on illegal state machine transitions."""

    def __init__(self, from_state: str, to_state: str) -> None:
        super().__init__(
            ErrorCode.E_CONFLICT,
            f"Illegal state transition from {from_state!r} to {to_state!r}",
        )
