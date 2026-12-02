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


def test_encryption_aad_uniqueness_and_key_rotation() -> None:
    mk1 = b"1" * 32
    mk2 = b"2" * 32
    with pytest.raises(ValueError):
        generate_dek() and wrap_dek(b"short", mk1)
    with pytest.raises(ValueError):
        unwrap_dek(b"short", mk1)

    dek = generate_dek()
    wrapped1 = wrap_dek(dek, mk1, family_id="fam_01")
    assert unwrap_dek(wrapped1, mk1, family_id="fam_01") == dek

    ct1 = encrypt_field("secret text", dek, table="messages", column="content_enc", row_id="msg_1")
    ct2 = encrypt_field("secret text", dek, table="messages", column="content_enc", row_id="msg_1")
    assert ct1 != ct2
    assert decrypt_field(ct1, dek, table="messages", column="content_enc", row_id="msg_1") == "secret text"

    with pytest.raises(ValueError):
        decrypt_field(
            base64.b64encode(b"tiny").decode("ascii"), dek, table="messages", column="content_enc", row_id="msg_1"
        )
    with pytest.raises(InvalidTag):
        decrypt_field(ct1, dek, table="messages", column="content_enc", row_id="msg_2")

    wrapped2 = rotate_master_key(wrapped1, mk1, mk2, family_id="fam_01")
    dek2 = unwrap_dek(wrapped2, mk2, family_id="fam_01")
    assert dek2 == dek
    assert decrypt_field(ct1, dek2, table="messages", column="content_enc", row_id="msg_1") == "secret text"


def test_jwt_rotation_leeway_and_authorize() -> None:
    priv1, pub1 = _rsa_keypair()
    _, pub2 = _rsa_keypair()
    clock = UtcClock()

    tok = create_access_token(
        subject="usr_1",
        role="CLINICIAN",
        fam={"fam_1": "write"},
        algorithm="RS256",
        private_key_pem=priv1,
        kid="kid-v1",
        issuer="https://geninherit.local",
        audience="geninherit-workbench",
        clock=clock,
        cohort_scopes=["coh_1"],
        released_views={"fam_1": True},
        session_id="ses_1",
    )
    principal = decode_access_token(
        tok,
        algorithm="RS256",
        public_keys={"kid-v1": pub1, "kid-v2": pub2},
        issuer="https://geninherit.local",
        audience="geninherit-workbench",
    )
    assert principal.user_id == "usr_1"
    assert principal.cohort_scopes == ("coh_1",)
    scope = authorize(principal, family_id="fam_1", cohort_id="coh_1", required_level=AccessLevel.WRITE)
    assert scope.family_id == "fam_1"

    # Admin bypass + cohort scope failure + researcher/patient restrictions
    admin = Principal(user_id="adm_1", role="ADMIN")
    assert authorize(admin, family_id="fam_any").required_level == AccessLevel.READ
    with pytest.raises(ScopeError):
        authorize(principal, cohort_id="coh_missing")
    with pytest.raises(PolicyError):
        authorize(Principal(user_id="u", role="UNKNOWN_ROLE"), family_id="fam_1")
    with pytest.raises(PolicyError):
        authorize(principal, family_id="fam_1", allowed_roles=frozenset({"RESEARCHER"}))
    with pytest.raises(PolicyError):
        authorize(principal, family_id="fam_1", required_level=AccessLevel.ADMIN)
    with pytest.raises(PolicyError):
        authorize(
            Principal(user_id="r1", role="RESEARCHER", family_scopes={"fam_real": AccessLevel.READ}),
            family_id="fam_real",
            is_synthetic_family=False,
        )
    patient_scope = authorize(
        Principal(user_id="p1", role="PATIENT_MEDIATED", family_scopes={"fam_1": AccessLevel.READ}),
        family_id="fam_1",
    )
    assert patient_scope.released_view_only is True

    # Unknown kid / forbidden alg / invalid tokens
    with pytest.raises(ValueError, match="forbidden"):
        create_access_token(
            subject="usr_1",
            role="CLINICIAN",
            fam={},
            algorithm="HS256",
            private_key_pem="secret",
            kid="k",
            issuer="i",
            audience="a",
            clock=clock,
        )
    with pytest.raises(AuthError):
        decode_access_token(
            "not-a-jwt",
            algorithm="RS256",
            public_keys={"kid-v1": pub1},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )
    with pytest.raises(AuthError):
        decode_access_token(
            tok,
            algorithm="RS256",
            public_keys={"kid-v2": pub2},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )
    with pytest.raises(AuthError):
        decode_access_token(
            tok,
            algorithm="ES256",
            public_keys={"kid-v1": pub1},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )
    with pytest.raises(AuthError):
        decode_access_token(
            tok,
            algorithm="RS256",
            public_keys={"kid-v1": pub1},
            issuer="https://wrong-issuer",
            audience="geninherit-workbench",
        )

    # Wrong typ or bad fam claim
    bad_typ = jwt.encode(
        {
            "iss": "https://geninherit.local",
            "aud": "geninherit-workbench",
            "sub": "u1",
            "role": "CLINICIAN",
            "fam": {"f1": "read"},
            "iat": int(clock.now().timestamp()),
            "exp": int((clock.now() + timedelta(minutes=5)).timestamp()),
            "jti": "j1",
            "typ": "refresh",
        },
        priv1,
        algorithm="RS256",
        headers={"kid": "kid-v1"},
    )
    with pytest.raises(AuthError):
        decode_access_token(
            bad_typ,
            algorithm="RS256",
            public_keys={"kid-v1": pub1},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )

    bad_fam_type = jwt.encode(
        {
            "iss": "https://geninherit.local",
            "aud": "geninherit-workbench",
            "sub": "u1",
            "role": "CLINICIAN",
            "fam": "not-a-dict",
            "iat": int(clock.now().timestamp()),
            "exp": int((clock.now() + timedelta(minutes=5)).timestamp()),
            "jti": "j2",
            "typ": "access",
        },
        priv1,
        algorithm="RS256",
        headers={"kid": "kid-v1"},
    )
    with pytest.raises(AuthError, match="fam"):
        decode_access_token(
            bad_fam_type,
            algorithm="RS256",
            public_keys={"kid-v1": pub1},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )

    bad_fam_level = jwt.encode(
        {
            "iss": "https://geninherit.local",
            "aud": "geninherit-workbench",
            "sub": "u1",
            "role": "CLINICIAN",
            "fam": {"f1": "superroot"},
            "iat": int(clock.now().timestamp()),
            "exp": int((clock.now() + timedelta(minutes=5)).timestamp()),
            "jti": "j3",
            "typ": "access",
        },
        priv1,
        algorithm="RS256",
        headers={"kid": "kid-v1"},
    )
    with pytest.raises(AuthError, match="access level"):
        decode_access_token(
            bad_fam_level,
            algorithm="RS256",
            public_keys={"kid-v1": pub1},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )

    with pytest.raises(ScopeError):
        authorize(principal, family_id="fam_missing")
    with pytest.raises(PolicyError, match="Student"):
        authorize(
            Principal(user_id="s1", role="STUDENT", family_scopes={"fam_real": AccessLevel.READ}),
            family_id="fam_real",
            is_synthetic_family=False,
        )

    expired = create_access_token(
        subject="usr_1",
        role="CLINICIAN",
        fam={"fam_1": "read"},
        algorithm="RS256",
        private_key_pem=priv1,
        kid="kid-v1",
        issuer="https://geninherit.local",
        audience="geninherit-workbench",
        clock=FrozenClock(datetime(2020, 1, 1, tzinfo=UTC)),
        expires_in=timedelta(minutes=1),
    )
    with pytest.raises(AuthError):
        decode_access_token(
            expired,
            algorithm="RS256",
            public_keys={"kid-v1": pub1},
            issuer="https://geninherit.local",
            audience="geninherit-workbench",
        )


def test_passwords_throttle_and_text_sanitization() -> None:
    with pytest.raises(ValidationError):
        hash_password("short")
    h = hash_password("correct-horse-battery-staple")
    assert verify_password("correct-horse-battery-staple", h)
    assert not verify_password("wrong-password", h)
    assert not verify_password("any", None)
    assert hash_token("tok") == hash_token("tok")
    assert hash_email(" User@Example.com ") == hash_email("user@example.com")

    clock = FrozenClock()
    throttle = LoginThrottle(clock=clock, max_attempts=5)
    assert throttle.check_allowed("user@hash") == 0.0
    for _ in range(5):
        throttle.record_failure("user@hash")
    assert throttle.check_allowed("user@hash") > 0.0
    clock.advance(10.0)
    assert throttle.check_allowed("user@hash") == 0.0
    clock.advance(400.0)
    throttle.record_failure("user@hash")
    throttle.record_success("user@hash")

    assert sanitize_user_text("  What about ﬀ? ") == "What about ff?"
    with pytest.raises(ValidationError):
        sanitize_user_text(123)  # type: ignore[arg-type]
    with pytest.raises(ValidationError):
        sanitize_user_text("   ")
    with pytest.raises(ValidationError):
        sanitize_user_text("bad\x00input")


async def test_circuit_breaker_and_bulkhead_transitions() -> None:
    clock = FrozenClock()
    breaker = CircuitBreaker(name="test", failure_threshold=2, recovery_timeout=10.0, clock=clock)
    assert breaker.state == BreakerState.CLOSED

    async with breaker.call():
        pass

    for _ in range(2):
        with pytest.raises(RuntimeError):
            async with breaker.call():
                raise RuntimeError("boom")
    assert breaker.state == BreakerState.OPEN

    with pytest.raises(AppError) as err:
        async with breaker.call():
            pass
    assert err.value.code == ErrorCode.E_TIER2

    clock.advance(11.0)
    with pytest.raises(RuntimeError):
        async with breaker.call():
            raise RuntimeError("half-open failure")
    assert breaker.state == BreakerState.OPEN

    clock.advance(11.0)
    async with breaker.call():
        pass
    assert breaker.state == BreakerState.CLOSED

    bh = Bulkhead(1, "llm")
    async with bh.acquire():
        with pytest.raises(AppError):
            async with bh.acquire(timeout_s=0.05):
                pass

    attempts = [0]

    @make_idempotent_retry(max_attempts=2, min_wait=0.0, max_wait=0.0)
    async def flaky() -> str:
        attempts[0] += 1
        if attempts[0] == 1:
            raise TimeoutError("transient")
        return "ok"

    assert await flaky() == "ok"


def test_ssrf_metrics_errors_and_phi_log_scrubbing(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert validate_outbound_url("https://api.groq.com/v1/chat", allowed_hosts=("api.groq.com",)).startswith("https")
    with pytest.raises(ValidationError):
        validate_outbound_url("http://api.groq.com/v1", allowed_hosts=("api.groq.com",))
    with pytest.raises(ValidationError):
        validate_outbound_url("https://", allowed_hosts=("api.groq.com",))
    with pytest.raises(ValidationError):
        validate_outbound_url("https://127.0.0.1/admin", allowed_hosts=("127.0.0.1",))
    with pytest.raises(ValidationError):
        validate_outbound_url("https://evil.example/v1", allowed_hosts=("api.groq.com",))

    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *_a, **_kw: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("10.0.0.5", 443))],
    )
    with pytest.raises(ValidationError, match="private"):
        validate_outbound_url("https://api.groq.com/v1", allowed_hosts=("api.groq.com",), resolve_dns=True)

    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *_a, **_kw: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("1.1.1.1", 443))],
    )
    assert validate_outbound_url("https://api.groq.com/v1", allowed_hosts=("api.groq.com",), resolve_dns=True)

    internal = AppError(ErrorCode.E_INTERNAL, "SELECT * FROM users WHERE secret=xyz", extra={"secret": "nope"})
    prob = internal.to_problem(request_id="req_123")
    assert "SELECT" not in str(prob["detail"])
    assert "secret" not in prob
    assert prob["request_id"] == "req_123"

    err_custom = AppError(ErrorCode.E_VALIDATION, "bad input", status_override=400, extra={"field": "x"})
    assert err_custom.to_problem()["status"] == 400
    assert err_custom.to_problem()["field"] == "x"
    assert ConflictError("dup").status_code == 409
    assert RateLimitError(retry_after=10).retry_after == 10
    assert ResourceLimitError().status_code == 413
    assert len(hash_family_id("fam_1")) == 16
    assert b"runs_total" in render_prometheus_metrics()

    configure_logging("INFO", json_logs=False)
    configure_logging("INFO", json_logs=True)
    log = get_logger("test_phi")
    with caplog.at_level(logging.INFO), phi_scrub_context(["CANARY_PATIENT_DOE"]):
        log.info(
            "test_msg",
            name="Alice",
            nested={"email": "alice@example.com", "items": ["CANARY_PATIENT_DOE", 42]},
            msg="Contact CANARY_PATIENT_DOE at alice@example.com or NM_000277.3:c.1A>G",
        )
    joined = "\n".join(rec.message for rec in caplog.records)
    assert "Alice" not in joined
    assert "CANARY_PATIENT_DOE" not in joined
    assert "alice@example.com" not in joined
    assert "NM_000277.3" not in joined
