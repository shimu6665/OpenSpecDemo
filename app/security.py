"""密码哈希与 JWT 令牌工具。"""

import hashlib
import hmac
import logging
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt

logger = logging.getLogger(__name__)

PBKDF2_ALGORITHM = "pbkdf2_sha256"
PBKDF2_ITERATIONS = 600_000
SALT_BYTES = 16
JWT_ALGORITHM = "HS256"
TOKEN_TTL = timedelta(hours=24)
DEV_SECRET = "dev-insecure-secret-change-me-0123456789"

_warned_default_secret = False


def _secret() -> str:
    global _warned_default_secret
    secret = os.environ.get("JWT_SECRET")
    if secret:
        return secret
    if not _warned_default_secret:
        logger.warning("未设置 JWT_SECRET，正在使用开发默认密钥；请勿用于生产环境")
        _warned_default_secret = True
    return DEV_SECRET


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(SALT_BYTES)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, PBKDF2_ITERATIONS)
    return f"{PBKDF2_ALGORITHM}${PBKDF2_ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algorithm, iterations, salt_hex, hash_hex = stored.split("$")
        if algorithm != PBKDF2_ALGORITHM:
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations)
        )
    except (AttributeError, TypeError, ValueError):
        return False
    return hmac.compare_digest(digest.hex(), hash_hex)


def create_access_token(user_id: int) -> tuple[str, int]:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "iat": now, "exp": now + TOKEN_TTL}
    token = jwt.encode(payload, _secret(), algorithm=JWT_ALGORITHM)
    return token, int(TOKEN_TTL.total_seconds())


def decode_access_token(token: str) -> int | None:
    try:
        payload = jwt.decode(token, _secret(), algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None
    subject = payload.get("sub")
    if not isinstance(subject, str) or not subject.isdigit():
        return None
    return int(subject)
