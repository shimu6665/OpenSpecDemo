import os
from datetime import datetime, timedelta, timezone

import jwt
import pytest
from fastapi.testclient import TestClient

from app.db import get_connection, init_db
from app.main import app
from app.security import JWT_ALGORITHM

client = TestClient(app)

USERNAME = "alice"
PASSWORD = "password123"


@pytest.fixture(autouse=True)
def clean_users():
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM users")
    conn.commit()
    yield


def register(username: str = USERNAME, password: str = PASSWORD):
    return client.post("/auth/register", json={"username": username, "password": password})


def login(username: str = USERNAME, password: str = PASSWORD):
    return client.post("/auth/login", json={"username": username, "password": password})


def test_register_success():
    response = register()
    assert response.status_code == 201
    body = response.json()
    assert body["username"] == USERNAME
    assert isinstance(body["id"], int)
    assert set(body) == {"id", "username"}


def test_register_duplicate_username():
    register()
    response = register()
    assert response.status_code == 409
    assert response.json()["detail"] == "用户名已存在"


def test_register_username_too_short():
    response = register(username="ab")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "username"]


def test_register_username_too_long():
    response = register(username="a" * 33)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "username"]


def test_register_password_too_short():
    response = register(password="short")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "password"]


def test_password_is_not_returned_or_stored_plaintext():
    response = register()
    assert "password" not in response.text
    row = get_connection().execute(
        "SELECT password_hash FROM users WHERE username = ?", (USERNAME,)
    ).fetchone()
    assert row["password_hash"] != PASSWORD
    assert row["password_hash"].startswith("pbkdf2_sha256$")


def test_login_success():
    register()
    response = login()
    assert response.status_code == 200
    body = response.json()
    assert body["access_token"]
    assert body["token_type"] == "bearer"
    assert body["expires_in"] == 86400


def test_login_with_wrong_password():
    register()
    response = login(password="wrong-password")
    assert response.status_code == 401
    assert response.json()["detail"] == "用户名或密码错误"


def test_login_with_unknown_user_uses_same_message():
    response = login(username="nobody")
    assert response.status_code == 401
    assert response.json()["detail"] == "用户名或密码错误"


def test_login_missing_field():
    response = client.post("/auth/login", json={"username": USERNAME})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", "password"]


def test_me_with_valid_token():
    user = register().json()
    token = login().json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {"id": user["id"], "username": USERNAME}


def test_me_without_token():
    assert client.get("/auth/me").status_code == 401


def test_me_with_forged_token():
    response = client.get(
        "/auth/me", headers={"Authorization": "Bearer forged-token"}
    )
    assert response.status_code == 401


def test_me_with_expired_token():
    expired = jwt.encode(
        {"sub": "1", "exp": datetime.now(timezone.utc) - timedelta(seconds=1)},
        os.environ["JWT_SECRET"],
        algorithm=JWT_ALGORITHM,
    )
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"})
    assert response.status_code == 401
