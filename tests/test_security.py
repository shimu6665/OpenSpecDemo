import os
from datetime import datetime, timedelta, timezone

import jwt

from app.security import (
    JWT_ALGORITHM,
    TOKEN_TTL,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)

TEST_SECRET = os.environ["JWT_SECRET"]


def test_hash_is_salted():
    first = hash_password("password123")
    second = hash_password("password123")
    assert first != second
    assert first.startswith("pbkdf2_sha256$600000$")
    assert verify_password("password123", first)
    assert verify_password("password123", second)


def test_wrong_password_rejected():
    stored = hash_password("password123")
    assert not verify_password("password124", stored)


def test_malformed_hash_rejected():
    assert not verify_password("password123", "not-a-hash")


def test_token_roundtrip():
    token, expires_in = create_access_token(42)
    assert expires_in == int(TOKEN_TTL.total_seconds())
    assert decode_access_token(token) == 42


def test_expired_token_rejected():
    expired = jwt.encode(
        {"sub": "42", "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
        TEST_SECRET,
        algorithm=JWT_ALGORITHM,
    )
    assert decode_access_token(expired) is None


def test_tampered_token_rejected():
    token, _ = create_access_token(42)
    assert decode_access_token(token[:-2] + "xx") is None


def test_token_signed_with_other_secret_rejected():
    forged = jwt.encode(
        {"sub": "42"},
        "other-secret-key-with-at-least-32-bytes",
        algorithm=JWT_ALGORITHM,
    )
    assert decode_access_token(forged) is None
