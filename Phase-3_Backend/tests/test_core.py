"""Core primitive tests: config, clock, ids, encryption, security, resilience, SSRF, logging."""

from __future__ import annotations

import base64
import logging
import socket
from datetime import UTC, datetime, timedelta

import jwt
import pytest
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.core.clock import FrozenClock, UtcClock
from app.core.config import Env, Settings, get_settings, parse_public_keys_json
from app.core.encryption import (
    decrypt_field,
    encrypt_field,
    generate_dek,
    rotate_master_key,
    unwrap_dek,
    wrap_dek,
)
from app.core.errors import (
    AppError,
    AuthError,
    ConflictError,
    ErrorCode,
    PolicyError,
    RateLimitError,
    ResourceLimitError,
    ScopeError,
    ValidationError,
)
from app.core.ids import SequentialIdProvider, UlidIdProvider
from app.core.logging import configure_logging, get_logger, hash_family_id, phi_scrub_context
from app.core.metrics import render_prometheus_metrics
from app.core.resilience import BreakerState, Bulkhead, CircuitBreaker, make_idempotent_retry
from app.core.security import (
    AccessLevel,
    LoginThrottle,
    Principal,
    authorize,
    create_access_token,
    decode_access_token,
    hash_email,
    hash_password,
    hash_token,
    sanitize_user_text,
    verify_password,
)
from app.core.ssrf import validate_outbound_url


def _rsa_keypair() -> tuple[str, str]:
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    priv = key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ).decode("ascii")
    pub = (
        key.public_key()
        .public_bytes(
            serialization.Encoding.PEM,
            serialization.PublicFormat.SubjectPublicKeyInfo,
        )
        .decode("ascii")
    )
    return priv, pub


def test_settings_prod_rejects_sqlite_and_missing_keys() -> None:
    mk = base64.b64encode(b"k" * 32).decode("ascii")
    with pytest.raises(ValueError, match="base64"):
        Settings(master_data_key="not-valid-base64!")
    with pytest.raises(ValueError, match="32 bytes"):
        Settings(master_data_key=base64.b64encode(b"short").decode("ascii"))
    with pytest.raises(ValueError, match="SQLite"):
        Settings(env=Env.PROD, database_url="sqlite+aiosqlite:///./bad.db", master_data_key=mk)

    priv, pub = _rsa_keypair()
    with pytest.raises(ValueError, match="JWT_PRIVATE_KEY"):
        Settings(
            env=Env.PROD,
            database_url="postgresql+asyncpg://u:p@localhost/db",
            master_data_key=mk,
            ephemeral_master_key_allowed=False,
        )
    with pytest.raises(ValueError, match="Wildcard CORS"):
        Settings(
            env=Env.PROD,
            database_url="postgresql+asyncpg://u:p@localhost/db",
            master_data_key=mk,
            ephemeral_master_key_allowed=False,
            jwt_private_key=priv,
            jwt_public_keys={"kid-1": pub},
            cors_allowed_origins=("*",),
        )

    s = Settings(
        env=Env.PROD,
        database_url="postgresql+asyncpg://u:p@localhost/db",
        master_data_key=mk,
        ephemeral_master_key_allowed=False,
        jwt_private_key=priv,
        jwt_public_keys={"kid-1": pub},
    )
    assert s.master_key_bytes() == b"k" * 32
    assert get_settings().service_name == "geninherit-backend"
    assert parse_public_keys_json('{"k1": "pem"}') == {"k1": "pem"}
    with pytest.raises(ValueError):
        parse_public_keys_json("[]")


def test_clock_and_ids() -> None:
    utc = UtcClock()
    assert utc.now().tzinfo == UTC
    assert utc.utcnow_ms() > 0
    assert utc.monotonic() >= 0.0

    c = FrozenClock(datetime(2025, 1, 1, 0, 0, 0, tzinfo=UTC))
    t0 = c.now()
    assert c.utcnow_ms() > 0
    c.advance(30)
    assert (c.now() - t0).total_seconds() == 30
    assert c.monotonic() == 30.0

    seq = SequentialIdProvider()
    assert seq.new("family").startswith("fam_")
    assert seq.new("conversation").startswith("cnv_")
    assert seq.new("message").startswith("msg_")
    with pytest.raises(ValueError):
        seq.new("bad_kind")
    ulid_gen = UlidIdProvider()
    assert ulid_gen.new("run").startswith("run_")
    with pytest.raises(ValueError):
        ulid_gen.new("unknown")


