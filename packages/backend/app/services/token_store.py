import json
import logging
import os

from cryptography.fernet import Fernet, InvalidToken

from app.core.config import settings

logger = logging.getLogger("nexo.token_store")

# Derive Fernet key from SECRET_KEY (must be 32 url-safe base64-encoded bytes)
# In production, use a dedicated encryption key stored securely
_fernet_key: bytes | None = None


def _get_fernet() -> Fernet:
    global _fernet_key
    if _fernet_key is None:
        # Use SECRET_KEY to derive a Fernet key
        # In production, use a proper key derivation or dedicated ENCRYPTION_KEY env var
        key_source = settings.SECRET_KEY.encode()
        import hashlib
        import base64
        derived = hashlib.sha256(key_source).digest()
        _fernet_key = base64.urlsafe_b64encode(derived)
    return Fernet(_fernet_key)


def encrypt_token(token_data: dict) -> str:
    """Encrypt OAuth token data (client_id, client_secret, refresh_token) for DB storage."""
    f = _get_fernet()
    plaintext = json.dumps(token_data).encode()
    return f.encrypt(plaintext).decode()


def get_decrypted_token(encrypted: str | None) -> dict | None:
    """Decrypt stored OAuth token data."""
    if not encrypted:
        return None
    try:
        f = _get_fernet()
        decrypted = f.decrypt(encrypted.encode())
        return json.loads(decrypted)
    except (InvalidToken, json.JSONDecodeError) as e:
        logger.error("Failed to decrypt token: %s", e)
        return None


def store_tenant_credentials(client_id: str, client_secret: str, refresh_token: str | None = None) -> str:
    """Encrypt and return tenant OAuth credentials for storage."""
    token_data = {
        "client_id": client_id,
        "client_secret": client_secret,
    }
    if refresh_token:
        token_data["refresh_token"] = refresh_token
    return encrypt_token(token_data)
