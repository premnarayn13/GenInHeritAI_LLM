"""Application settings — loaded once at startup via pydantic-settings.

Implements Part 18 configuration contract. Invalid or forbidden production
settings fail closed at construction time.
"""

from __future__ import annotations

import base64
import json
import os
from enum import StrEnum
from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Env(StrEnum):
    DEV = "dev"
    TEST = "test"
    PROD = "prod"


def _default_dev_master_key_b64() -> str:
    # 32 deterministic dev-only zero bytes ONLY when ENV != prod; validator rejects in prod.
    return base64.b64encode(os.urandom(32)).decode("ascii")


class Settings(BaseSettings):
    """Frozen runtime configuration parsed from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid",
        frozen=True,
    )

    # Environment
    env: Env = Env.DEV
    debug: bool = False
    service_name: str = "geninherit-backend"
    version: str = "0.1.0"

    # Database
    database_url: str = "sqlite+aiosqlite:///./dev.db"
    db_pool_size: int = Field(default=10, ge=1, le=100)
    db_max_overflow: int = Field(default=10, ge=0, le=100)
    db_pool_timeout: float = Field(default=5.0, gt=0)
    db_pool_recycle: int = Field(default=1800, ge=60)
    db_echo: bool = False

    # JWT Security (RS256/ES256 only; kid rotation supported via jwt_public_keys JSON map)
    jwt_algorithm: Literal["RS256", "RS384", "RS512", "ES256", "ES384", "ES512"] = "RS256"
    jwt_private_key: str = ""
    jwt_public_keys: dict[str, str] = Field(default_factory=dict)
    jwt_key_id: str = "kid-default"
    jwt_issuer: str = "https://geninherit.local"
    jwt_audience: str = "geninherit-workbench"
    jwt_access_token_expire_minutes: int = Field(default=15, ge=1, le=120)
    jwt_refresh_token_expire_days: int = Field(default=7, ge=1, le=90)
    jwt_leeway_seconds: int = Field(default=30, ge=0, le=120)

    # Encryption (32-byte key base64-encoded; ephemeral warning in dev, mandatory in prod)
    master_data_key: SecretStr = Field(default_factory=lambda: SecretStr(_default_dev_master_key_b64()))
    master_data_key_id: str = "mk-1"
    ephemeral_master_key_allowed: bool = True

    # Knowledge manifest
    knowledge_manifest: Path = Path("data/knowledge_manifest.json")

    # Tier 1 / Tier 2 modes
    bie_mode: Literal["inprocess", "mock"] = "mock"
    model_mode: Literal["http", "mock"] = "mock"
    model_url: str = "http://localhost:9000"
    model_api_key: SecretStr = SecretStr("")
    model_connect_timeout_s: float = Field(default=3.0, gt=0)
    model_read_timeout_s: float = Field(default=30.0, gt=0)
    model_bulkhead: int = Field(default=4, ge=1)

    # Narrator (disabled by default; SSRF allow-listed)
    narrator_enabled: bool = False
    narrator_provider: Literal["openai_compatible", "groq", "openrouter", "mock"] = "mock"
    narrator_base_url: str = "https://api.groq.com/openai/v1"
    narrator_model: str = "llama-3.3-70b-versatile"
    narrator_api_key: SecretStr = SecretStr("")
    narrator_allowed_hosts: tuple[str, ...] = ("api.groq.com", "openrouter.ai", "api.openai.com")
    narrator_timeout_s: float = Field(default=20.0, gt=0)
    narrator_bulkhead: int = Field(default=2, ge=1)

    # Webhooks
    webhooks_enabled: bool = False
    webhook_allowed_hosts: tuple[str, ...] = ()
    webhook_signing_secret: SecretStr = SecretStr("")

    # CORS & HTTP limits
    cors_allowed_origins: tuple[str, ...] = ()
    max_json_body_bytes: int = Field(default=256 * 1024, ge=1024)
    max_upload_bytes: int = Field(default=5 * 1024 * 1024, ge=1024)

    # Admission & SSE
    max_concurrent_runs: int = Field(default=32, ge=1)
    max_runs_per_user: int = Field(default=3, ge=1)
    max_sse_per_user: int = Field(default=6, ge=1)
    run_queue_size: int = Field(default=256, ge=1)
    run_budget_seconds: int = Field(default=60, ge=5)
    deep_run_budget_seconds: int = Field(default=120, ge=10)
    sse_heartbeat_seconds: float = Field(default=15.0, gt=0)
    sse_poll_interval_ms: int = Field(default=250, ge=25)
    sse_max_age_seconds: int = Field(default=600, ge=10)
    clarification_timeout_seconds: int = Field(default=1800, ge=30)

    # Retention & dev flags
    retention_days_messages: int = Field(default=365, ge=1)
    retention_days_runs: int = Field(default=365, ge=1)
    auto_commit_synthetic: bool = False

    # Intent classifier weights
    intent_weights_path: Path = Path("app/orchestrator/intent_weights.json")
    plans_dir: Path = Path("app/orchestrator/plans")

    # Observability
    log_level: str = "INFO"
    json_logs: bool = True
    otel_enabled: bool = False

    @model_validator(mode="after")
    def _validate_security_and_env(self) -> Settings:
        raw_mk = self.master_data_key.get_secret_value()
        try:
            decoded = base64.b64decode(raw_mk, validate=True)
        except Exception as exc:
            raise ValueError("MASTER_DATA_KEY must be valid base64") from exc
        if len(decoded) != 32:
            raise ValueError(f"MASTER_DATA_KEY must decode to 32 bytes, got {len(decoded)}")

        if self.env == Env.PROD:
            if "sqlite" in self.database_url.lower():
                raise ValueError("Forbidden in prod: SQLite database_url cannot be used when ENV=prod")
            if self.ephemeral_master_key_allowed and not os.environ.get("MASTER_DATA_KEY"):
                raise ValueError("MASTER_DATA_KEY must be explicitly set in prod")
            if not self.jwt_private_key or not self.jwt_public_keys:
                raise ValueError("JWT_PRIVATE_KEY and JWT_PUBLIC_KEYS are required in prod")
            if "*" in self.cors_allowed_origins:
                raise ValueError("Wildcard CORS origins are forbidden in prod")
        return self

    def master_key_bytes(self) -> bytes:
        """Decode base64 master data key to raw 32 bytes."""
        return base64.b64decode(self.master_data_key.get_secret_value())


def parse_public_keys_json(raw: str) -> dict[str, str]:
    """Parse JSON mapping of kid -> PEM public key."""
    parsed = json.loads(raw)
    if not isinstance(parsed, dict):
        raise ValueError("JWT_PUBLIC_KEYS must be a JSON object")
    return {str(k): str(v) for k, v in parsed.items()}


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached frozen Settings instance."""
    return Settings()


def reset_settings_cache() -> None:
    """Clear cached settings (for tests only)."""
    get_settings.cache_clear()
