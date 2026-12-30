from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app, auth_attempts
from app.models import User


client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    auth_attempts.clear()


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["database"] == "ok"
    assert response.headers["x-request-id"]
    assert response.headers["x-content-type-options"] == "nosniff"


def test_readiness_probe():
    response = client.get("/api/readyz")
    assert response.status_code == 200
    assert response.json()["ready"] is True


def test_register_login_and_me():
    registered = client.post(
        "/api/auth/register",
        json={"name": "Test User", "email": "test@example.com", "password": "secure-pass"},
    )
    assert registered.status_code == 201

    login = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "secure-pass"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "test@example.com"


def test_duplicate_registration_is_rejected():
    payload = {"name": "Test User", "email": "test@example.com", "password": "secure-pass"}
    first = client.post("/api/auth/register", json=payload)
    second = client.post("/api/auth/register", json=payload)

    assert first.status_code == 201
    assert second.status_code == 409
    assert "already exists" in second.json()["detail"].lower()


def test_wrong_password_is_rejected():
    client.post(
        "/api/auth/register",
        json={"name": "Test User", "email": "test@example.com", "password": "secure-pass"},
    )
    response = client.post(
        "/api/auth/login",
        json={"email": "test@example.com", "password": "incorrect-pass"},
    )

    assert response.status_code == 401
    assert "incorrect email or password" in response.json()["detail"].lower()


def test_invalid_bearer_token_is_rejected():
    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_authenticated_user_can_change_password():
    client.post(
        "/api/auth/register",
        json={"name": "Password User", "email": "password@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "password@example.com", "password": "secure-pass"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    changed = client.post(
        "/api/auth/change-password",
        headers=headers,
        json={"current_password": "secure-pass", "new_password": "new-secure-pass"},
    )
    assert changed.status_code == 200

    relogin = client.post(
        "/api/auth/login",
        json={"email": "password@example.com", "password": "new-secure-pass"},
    )
    assert relogin.status_code == 200


def test_authenticated_user_can_update_profile_name():
    client.post(
        "/api/auth/register",
        json={"name": "Original Name", "email": "profile@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "profile@example.com", "password": "secure-pass"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    updated = client.patch(
        "/api/auth/me",
        headers=headers,
        json={"name": "Updated Name"},
    )
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated Name"


def test_authentication_rate_limit_rejects_abuse():
    response = None
    for _ in range(21):
        response = client.post(
            "/api/auth/login",
            json={"email": "unknown@example.com", "password": "invalid-password"},
        )
    assert response.status_code == 429


def test_registration_rejects_whitespace_only_name():
    response = client.post(
        "/api/auth/register",
        json={"name": "  ", "email": "blank-name@example.com", "password": "secure-pass"},
    )
    assert response.status_code == 422


def test_authenticated_user_can_delete_account():
    client.post(
        "/api/auth/register",
        json={"name": "Delete User", "email": "delete@example.com", "password": "secure-pass"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "delete@example.com", "password": "secure-pass"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    deleted = client.delete("/api/auth/me", headers=headers)
    assert deleted.status_code == 204

    relogin = client.post(
        "/api/auth/login",
        json={"email": "delete@example.com", "password": "secure-pass"},
    )
    assert relogin.status_code == 401

