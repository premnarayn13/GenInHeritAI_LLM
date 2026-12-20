"""HTTP middleware (X-Request-ID, security headers, size guard) & RFC 9457 error handlers."""

from __future__ import annotations

import secrets
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.types import ASGIApp

from app.core.errors import AppError, ErrorCode
from app.core.logging import get_logger

_logger = get_logger("api.middleware")

_PHI_ROUTE_PREFIXES = (
    "/v1/families",
    "/v1/conversations",
    "/v1/runs",
    "/v1/ingestions",
    "/v1/claims",
)


class RequestAndSecurityMiddleware(BaseHTTPMiddleware):
    """Attach X-Request-ID, enforce security headers (Part 14.5), and cap JSON payload sizes."""

    def __init__(self, app: ASGIApp, *, max_json_bytes: int, max_upload_bytes: int) -> None:
        super().__init__(app)
        self._max_json_bytes = max_json_bytes
        self._max_upload_bytes = max_upload_bytes

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        req_id = request.headers.get("X-Request-ID") or f"req_{secrets.token_hex(8)}"
        request.state.request_id = req_id

        cl_hdr = request.headers.get("Content-Length")
        if cl_hdr and cl_hdr.isdigit():
            length = int(cl_hdr)
            is_upload = "/ingestions" in request.url.path
            limit = self._max_upload_bytes if is_upload else self._max_json_bytes
            if length > limit:
                return JSONResponse(
                    status_code=413,
                    content={
                        "type": f"https://geninherit.org/errors/{ErrorCode.E_RESOURCE.value}",
                        "title": "Payload Too Large",
                        "status": 413,
                        "detail": "Request body exceeds configured limit",
                        "code": ErrorCode.E_RESOURCE.value,
                        "request_id": req_id,
                    },
                    media_type="application/problem+json",
                    headers={"X-Request-ID": req_id},
                )

        response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if any(request.url.path.startswith(p) for p in _PHI_ROUTE_PREFIXES):
            response.headers["Cache-Control"] = "no-store"
        return response


def register_exception_handlers(app: FastAPI) -> None:
    """Register RFC 9457 application/problem+json exception handlers without leaking PHI or internals."""

    @app.exception_handler(AppError)
    async def _handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        req_id = str(getattr(request.state, "request_id", ""))
        headers: dict[str, str] = {"X-Request-ID": req_id}
        if exc.retry_after is not None:
            headers["Retry-After"] = str(exc.retry_after)
        return JSONResponse(
            status_code=exc.status_code,
            content=exc.to_problem(request_id=req_id),
            media_type="application/problem+json",
            headers=headers,
        )

    @app.exception_handler(RequestValidationError)
    async def _handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        req_id = str(getattr(request.state, "request_id", ""))
        locs = [".".join(str(x) for x in e.get("loc", ())) for e in exc.errors()]
        return JSONResponse(
            status_code=422,
            content={
                "type": f"https://geninherit.org/errors/{ErrorCode.E_VALIDATION.value}",
                "title": HTTPStatus.UNPROCESSABLE_ENTITY.phrase,
                "status": 422,
                "detail": f"Request validation failed at fields: {', '.join(locs[:5])}",
                "code": ErrorCode.E_VALIDATION.value,
                "request_id": req_id,
            },
            media_type="application/problem+json",
            headers={"X-Request-ID": req_id},
        )

    @app.exception_handler(Exception)
    async def _handle_unexpected(request: Request, exc: Exception) -> JSONResponse:
        req_id = str(getattr(request.state, "request_id", ""))
        _logger.error("unhandled_exception", request_id=req_id, error_type=type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content={
                "type": f"https://geninherit.org/errors/{ErrorCode.E_INTERNAL.value}",
                "title": "Internal Server Error",
                "status": 500,
                "detail": f"Internal error occurred; reference request_id={req_id}",
                "code": ErrorCode.E_INTERNAL.value,
                "request_id": req_id,
            },
            media_type="application/problem+json",
            headers={"X-Request-ID": req_id},
        )
