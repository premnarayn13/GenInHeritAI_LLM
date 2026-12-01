"""AES-256-GCM envelope encryption with associated data binding (Part 5.5).

Every sensitive value is encrypted with AES-256-GCM using a fresh 96-bit nonce
and associated data (AAD) encoding `table:column:row_id`.
Master key rotation re-wraps per-family DEKs only, without re-encrypting rows.
"""

from __future__ import annotations

import base64
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

_NONCE_SIZE = 12
_KEY_SIZE = 32


def _aad_bytes(table: str, column: str, row_id: str) -> bytes:
    return f"{table}:{column}:{row_id}".encode()


def _validate_key(key: bytes, label: str = "key") -> None:
    if len(key) != _KEY_SIZE:
        raise ValueError(f"{label} must be {_KEY_SIZE} bytes, got {len(key)}")


def generate_dek() -> bytes:
    """Generate a fresh random 256-bit Data Encryption Key."""
    return os.urandom(_KEY_SIZE)


def wrap_dek(dek: bytes, master_key: bytes, *, family_id: str = "") -> bytes:
    """Wrap a family DEK using the master KEK with AES-256-GCM."""
    _validate_key(dek, "DEK")
    _validate_key(master_key, "master_key")
    nonce = os.urandom(_NONCE_SIZE)
    aad = _aad_bytes("family_keys", "wrapped_data_key", family_id)
    ct = AESGCM(master_key).encrypt(nonce, dek, aad)
    return nonce + ct


def unwrap_dek(wrapped: bytes, master_key: bytes, *, family_id: str = "") -> bytes:
    """Unwrap a family DEK using the master KEK."""
    _validate_key(master_key, "master_key")
    if len(wrapped) <= _NONCE_SIZE:
        raise ValueError("Wrapped DEK is too short")
    nonce, ct = wrapped[:_NONCE_SIZE], wrapped[_NONCE_SIZE:]
    aad = _aad_bytes("family_keys", "wrapped_data_key", family_id)
    return AESGCM(master_key).decrypt(nonce, ct, aad)


def rotate_master_key(
    wrapped_dek: bytes,
    old_master_key: bytes,
    new_master_key: bytes,
    *,
    family_id: str = "",
) -> bytes:
    """Re-wrap a family DEK under a new master key without touching row ciphertext."""
    dek = unwrap_dek(wrapped_dek, old_master_key, family_id=family_id)
    return wrap_dek(dek, new_master_key, family_id=family_id)


def encrypt_field(
    plaintext: str,
    dek: bytes,
    *,
    table: str,
    column: str,
    row_id: str,
) -> str:
    """Encrypt plaintext string with AAD bound to (table, column, row_id)."""
    _validate_key(dek, "DEK")
    nonce = os.urandom(_NONCE_SIZE)
    aad = _aad_bytes(table, column, row_id)
    ct = AESGCM(dek).encrypt(nonce, plaintext.encode("utf-8"), aad)
    return base64.b64encode(nonce + ct).decode("ascii")


def decrypt_field(
    ciphertext_b64: str,
    dek: bytes,
    *,
    table: str,
    column: str,
    row_id: str,
) -> str:
    """Decrypt base64 ciphertext string verifying AAD."""
    _validate_key(dek, "DEK")
    raw = base64.b64decode(ciphertext_b64)
    if len(raw) <= _NONCE_SIZE:
        raise ValueError("Ciphertext too short")
    nonce, ct = raw[:_NONCE_SIZE], raw[_NONCE_SIZE:]
    aad = _aad_bytes(table, column, row_id)
    return AESGCM(dek).decrypt(nonce, ct, aad).decode("utf-8")
