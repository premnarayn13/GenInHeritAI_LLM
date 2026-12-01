"""Structured JSON logging with mandatory PHI scrubbing (Part 15.4 & Part 17)."""

from __future__ import annotations

import hashlib
import logging
import re
import sys
from collections.abc import Iterator, MutableMapping
from contextlib import contextmanager
from contextvars import ContextVar
from typing import Any

import structlog

_PHI_FIELD_NAMES: frozenset[str] = frozenset(
    {
        "name",
        "first_name",
        "last_name",
        "full_name",
        "display_name",
        "dob",
        "date_of_birth",
        "birth_date",
        "ssn",
        "mrn",
        "phone",
        "email",
        "address",
        "zip",
        "postcode",
        "nhs_number",
        "passport",
        "national_id",
        "password",
        "token",
        "secret",
        "raw_question",
    }
)

_PHI_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\b[A-Z]{2}\d{6}[A-Z]\b"),
    re.compile(r"\b(?:19|20)\d{2}[-/](?:0[1-9]|1[0-2])[-/](?:0[1-9]|[12]\d|3[01])\b"),
    re.compile(r"[a-z0-9._%+\-]+@[a-z0-9.\-]+\.[a-z]{2,}", re.I),
    re.compile(r"\bN[MCPR]_\d+\.\d+:[cpgmr]\.[^\s,;\"']+", re.I),
)

_request_phi_tokens: ContextVar[tuple[str, ...]] = ContextVar("request_phi_tokens", default=())


@contextmanager
def phi_scrub_context(tokens: list[str] | tuple[str, ...]) -> Iterator[None]:
    """Register request-scoped PHI tokens (names, DOBs) to scrub from logs."""
    cleaned = tuple(t for t in tokens if len(t) >= 3)
    token = _request_phi_tokens.set(cleaned)
    try:
        yield
    finally:
        _request_phi_tokens.reset(token)


def hash_family_id(family_id: str) -> str:
    """Return truncated SHA-256 of family_id for log correlation without raw ID leakage."""
    return hashlib.sha256(family_id.encode("utf-8")).hexdigest()[:16]


def _scrub_value(value: Any, extra_tokens: tuple[str, ...]) -> Any:
    if isinstance(value, str):
        out = value
        for pat in _PHI_PATTERNS:
            out = pat.sub("[REDACTED]", out)
        for tok in extra_tokens:
            if tok in out:
                out = out.replace(tok, "[REDACTED]")
        return out
    if isinstance(value, dict):
        return {
            k: ("[REDACTED]" if str(k).lower() in _PHI_FIELD_NAMES else _scrub_value(v, extra_tokens))
            for k, v in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_scrub_value(v, extra_tokens) for v in value]
    return value


def scrub_phi_processor(
    _logger: Any,
    _method: str,
    event_dict: MutableMapping[str, Any],
) -> MutableMapping[str, Any]:
    """Structlog processor stripping PHI keys, regex patterns, and dynamic tokens."""
    extra_tokens = _request_phi_tokens.get()
    for key in list(event_dict):
        if key.lower() in _PHI_FIELD_NAMES:
            event_dict[key] = "[REDACTED]"
        elif isinstance(event_dict[key], (str, dict, list, tuple)):
            event_dict[key] = _scrub_value(event_dict[key], extra_tokens)
    return event_dict


def _rename_timestamp(
    _logger: Any,
    _method: str,
    event_dict: MutableMapping[str, Any],
) -> MutableMapping[str, Any]:
    if "timestamp" in event_dict and "ts" not in event_dict:
        event_dict["ts"] = event_dict.pop("timestamp")
    return event_dict


def configure_logging(level: str = "INFO", json_logs: bool = True) -> None:
    """Configure structlog JSON logging with PHI scrubbing."""
    shared_processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        _rename_timestamp,
        scrub_phi_processor,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
    ]
    renderer: Any = structlog.processors.JSONRenderer() if json_logs else structlog.dev.ConsoleRenderer(colors=True)
    structlog.configure(
        processors=[
            *shared_processors,
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )
    formatter = structlog.stdlib.ProcessorFormatter(
        processor=renderer,
        foreign_pre_chain=shared_processors,
    )
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.handlers = [handler]
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))


def get_logger(name: str = "geninherit") -> structlog.stdlib.BoundLogger:
    """Return a bound structlog logger."""
    logger: structlog.stdlib.BoundLogger = structlog.get_logger(name)
    return logger
