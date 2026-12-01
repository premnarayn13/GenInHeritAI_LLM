"""Security primitives: JWT RS256/ES256 with kid rotation, argon2id, authorize(), and text hygiene."""

from __future__ import annotations

import hashlib
import secrets
import unicodedata
from collections import deque
from dataclasses import dataclass, field
from datetime import timedelta
from enum import StrEnum

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError
from pydantic import BaseModel, ConfigDict

from app.core.clock import Clock
from app.core.errors import AuthError, PolicyError, ScopeError, ValidationError

_HASHER = PasswordHasher(
    time_cost=3,
    memory_cost=65536,
    parallelism=4,
    hash_len=32,
    salt_len=16,
)
_DUMMY_HASH = _HASHER.hash("dummy-timing-equalizer-secret-value")
_ALLOWED_ALGORITHMS = frozenset({"RS256", "RS384", "RS512", "ES256", "ES384", "ES512"})
_MIN_PASSWORD_LEN = 12


class AccessLevel(StrEnum):
    READ = "read"
    WRITE = "write"
    ADMIN = "admin"


_ACCESS_ORDER: dict[AccessLevel, int] = {
    AccessLevel.READ: 1,
    AccessLevel.WRITE: 2,
    AccessLevel.ADMIN: 3,
}


class Principal(BaseModel):
    """Authenticated caller identity extracted exclusively from verified JWT."""

    model_config = ConfigDict(frozen=True)

    user_id: str
    role: str
    family_scopes: dict[str, AccessLevel] = {}
    released_views: dict[str, bool] = {}
    synthetic_only_families: frozenset[str] = frozenset()
    cohort_scopes: tuple[str, ...] = ()
    session_id: str = ""
    jti: str = ""


class AccessScope(BaseModel):
    """Opaque scope token produced only by authorize() and required by repositories."""

    model_config = ConfigDict(frozen=True)

    principal_id: str
    role: str
    family_id: str | None = None
    cohort_id: str | None = None
    required_level: AccessLevel = AccessLevel.READ
    released_view_only: bool = False
    is_synthetic_family: bool = False


def hash_password(plaintext: str) -> str:
    """Hash password with argon2id after enforcing minimum length."""
    if len(plaintext) < _MIN_PASSWORD_LEN:
        raise ValidationError(f"Password must be at least {_MIN_PASSWORD_LEN} characters")
    return _HASHER.hash(plaintext)


def verify_password(plaintext: str, stored_hash: str | None) -> bool:
    """Constant-time argon2id verification using dummy verify if hash is missing."""
    target_hash = stored_hash or _DUMMY_HASH
    try:
        matched = _HASHER.verify(target_hash, plaintext)
    except (VerifyMismatchError, InvalidHashError):
        return False
    return bool(stored_hash and matched)


def hash_token(raw_token: str) -> str:
    """Hash opaque refresh token with SHA-256 before DB storage."""
    return hashlib.sha256(raw_token.encode("utf-8")).hexdigest()


def hash_email(email: str) -> str:
    """Normalised email hash for lookup without storing raw email."""
    norm = unicodedata.normalize("NFKC", email).strip().lower()
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


def create_access_token(
    *,
    subject: str,
    role: str,
    fam: dict[str, str],
    algorithm: str,
    private_key_pem: str,
    kid: str,
    issuer: str,
    audience: str,
    clock: Clock,
    expires_in: timedelta = timedelta(minutes=15),
    cohort_scopes: list[str] | None = None,
    released_views: dict[str, bool] | None = None,
    session_id: str = "",
) -> str:
    """Issue a signed JWT access token with required Part 15.1 claims."""
    _guard_algorithm(algorithm)
    now = clock.now()
    payload: dict[str, object] = {
        "iss": issuer,
        "aud": audience,
        "sub": subject,
        "role": role,
        "fam": fam,
        "released_views": released_views or {},
        "cohorts": cohort_scopes or [],
        "sid": session_id,
        "iat": int(now.timestamp()),
        "exp": int((now + expires_in).timestamp()),
        "jti": secrets.token_hex(16),
        "typ": "access",
    }
    return jwt.encode(payload, private_key_pem, algorithm=algorithm, headers={"kid": kid})


def decode_access_token(
    token: str,
    *,
    algorithm: str,
    public_keys: dict[str, str],
    issuer: str,
    audience: str,
    leeway_seconds: int = 30,
) -> Principal:
    """Decode and verify JWT using kid lookup. Fail closed on unknown kid or tampered claims."""
    _guard_algorithm(algorithm)
    try:
        header = jwt.get_unverified_header(token)
    except jwt.InvalidTokenError as exc:
        raise AuthError("Invalid token header") from exc

    kid = header.get("kid")
    alg = header.get("alg")
    if alg != algorithm:
        raise AuthError("Unexpected token algorithm")
    if not isinstance(kid, str) or kid not in public_keys:
        raise AuthError("Unknown or missing signing key id")

    try:
        payload = jwt.decode(
            token,
            public_keys[kid],
            algorithms=[algorithm],
            issuer=issuer,
            audience=audience,
            leeway=leeway_seconds,
            options={"require": ["iss", "aud", "sub", "exp", "iat", "jti", "role", "fam"]},
        )
    except jwt.ExpiredSignatureError as exc:
        raise AuthError("Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise AuthError("Invalid token") from exc

    if payload.get("typ") != "access":
        raise AuthError("Invalid token type")

    raw_fam = payload.get("fam")
    if not isinstance(raw_fam, dict):
        raise AuthError("Invalid fam claim")

    family_scopes: dict[str, AccessLevel] = {}
    for fid, lvl in raw_fam.items():
        try:
            family_scopes[str(fid)] = AccessLevel(str(lvl))
        except ValueError as exc:
            raise AuthError("Invalid family access level") from exc

    raw_rel = payload.get("released_views") or {}
    released_views = {str(k): bool(v) for k, v in raw_rel.items()} if isinstance(raw_rel, dict) else {}
    raw_cohorts = payload.get("cohorts") or []
    cohorts = tuple(str(c) for c in raw_cohorts) if isinstance(raw_cohorts, list) else ()

    return Principal(
        user_id=str(payload["sub"]),
        role=str(payload["role"]),
        family_scopes=family_scopes,
        released_views=released_views,
        cohort_scopes=cohorts,
        session_id=str(payload.get("sid", "")),
        jti=str(payload["jti"]),
    )


def authorize(
    principal: Principal,
    *,
    family_id: str | None = None,
    cohort_id: str | None = None,
    required_level: AccessLevel = AccessLevel.READ,
    allowed_roles: frozenset[str] | None = None,
    is_synthetic_family: bool = True,
) -> AccessScope:
    """Enforce role + family scope + released view + student sandbox invariant.

    Fails closed: out-of-scope raises ScopeError (HTTP 404); policy violations raise PolicyError (403).
    """
    valid_roles = {"CLINICIAN", "RESEARCHER", "STUDENT", "PATIENT_MEDIATED", "ADMIN"}
    if principal.role not in valid_roles:
        raise PolicyError("Unknown role")

    if allowed_roles is not None and principal.role not in allowed_roles:
        raise PolicyError("Role is not permitted for this operation")

    if principal.role == "ADMIN":
        return AccessScope(
            principal_id=principal.user_id,
            role=principal.role,
            family_id=family_id,
            cohort_id=cohort_id,
            required_level=required_level,
            released_view_only=False,
            is_synthetic_family=is_synthetic_family,
        )

    if family_id is not None:
        granted = principal.family_scopes.get(family_id)
        if granted is None:
            raise ScopeError("Family not found")
        if _ACCESS_ORDER[granted] < _ACCESS_ORDER[required_level]:
            raise PolicyError("Insufficient family access level")
        if principal.role == "STUDENT" and not is_synthetic_family:
            raise PolicyError("Student role may only access synthetic sandbox families")
        if principal.role == "RESEARCHER" and not is_synthetic_family:
            raise PolicyError("Researcher role cannot read non-synthetic individual family records")

    if cohort_id is not None and cohort_id not in principal.cohort_scopes:
        raise ScopeError("Cohort not found")

    released_only = principal.role == "PATIENT_MEDIATED"
    return AccessScope(
        principal_id=principal.user_id,
        role=principal.role,
        family_id=family_id,
        cohort_id=cohort_id,
        required_level=required_level,
        released_view_only=released_only,
        is_synthetic_family=is_synthetic_family,
    )


def sanitize_user_text(text: str, *, max_length: int = 2000) -> str:
    """Apply Unicode NFKC normalisation, reject ASCII control chars, enforce length bounds."""
    if not isinstance(text, str):
        raise ValidationError("Text input must be a string")
    norm = unicodedata.normalize("NFKC", text).strip()
    if not norm or len(norm) > max_length:
        raise ValidationError(f"Text length must be between 1 and {max_length} characters")
    for ch in norm:
        code = ord(ch)
        if (code < 32 and ch not in ("\n", "\t")) or code == 127:
            raise ValidationError("Control characters are not permitted in text input")
    return norm


@dataclass
class LoginThrottle:
    """In-memory exponential-backoff login throttle after 5 failed attempts."""

    clock: Clock
    max_attempts: int = 5
    window_seconds: float = 300.0
    base_lockout_seconds: float = 2.0
    _failures: dict[str, deque[float]] = field(default_factory=dict)
    _locked_until: dict[str, float] = field(default_factory=dict)

    def check_allowed(self, key: str) -> float:
        """Return 0.0 if allowed, else remaining lockout seconds."""
        now = self.clock.monotonic()
        locked = self._locked_until.get(key, 0.0)
        if locked > now:
            return locked - now
        return 0.0

    def record_failure(self, key: str) -> None:
        now = self.clock.monotonic()
        dq = self._failures.setdefault(key, deque())
        dq.append(now)
        cutoff = now - self.window_seconds
        while dq and dq[0] < cutoff:
            dq.popleft()
        if len(dq) >= self.max_attempts:
            exponent = len(dq) - self.max_attempts
            delay = min(300.0, self.base_lockout_seconds * (2**exponent))
            self._locked_until[key] = now + delay

    def record_success(self, key: str) -> None:
        self._failures.pop(key, None)
        self._locked_until.pop(key, None)


def _guard_algorithm(algorithm: str) -> None:
    if algorithm not in _ALLOWED_ALGORITHMS:
        raise ValueError(f"Algorithm {algorithm!r} is forbidden; allowed: {sorted(_ALLOWED_ALGORITHMS)}")
