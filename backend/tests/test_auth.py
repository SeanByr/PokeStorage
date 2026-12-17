import pytest

from app.models import UserSession, User
from app.security import verify_password


def test_register_user(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "sean@example.com", "password": "MySecurePassword123"},
    )

    assert response.status_code == 201
    assert response.json()["email"] == "sean@example.com"
    assert "id" in response.json()
    assert "password" not in response.json()
    assert "password_hash" not in response.json()


def test_duplicate_email(client):
    user = {"email": "sean@example.com", "password": "MySecurePassword123"}

    client.post("/api/auth/register", json=user)

    response = client.post("/api/auth/register", json=user)

    assert response.status_code == 409


def test_invalid_email(client):
    response = client.post(
        "/api/auth/register",
        json={"email": "invalid-email", "password": "MySecurePassword123"},
    )

    assert response.status_code == 422


def test_short_password(client):
    response = client.post(
        "/api/auth/register", json={"email": "sean@example.com", "password": "123"}
    )

    assert response.status_code == 422


def test_password_stored_securely(client, db):
    password = "MySecurePassword123"

    response = client.post(
        "/api/auth/register", json={"email": "sean@example.com", "password": password}
    )

    assert response.status_code == 201

    user = db.query(User).filter_by(email="sean@example.com").one()

    assert user.password_hash != password
    assert verify_password(password, user.password_hash)


def test_email_case_insensitive(client):
    user = {"email": "Sean@example.com", "password": "MySecurePassword123"}

    client.post("/api/auth/register", json=user)

    user["email"] = "sean@example.com"

    response = client.post("/api/auth/register", json=user)

    assert response.status_code == 409


@pytest.fixture
def registered_user(client):
    user = {"email": "login-test@example.com", "password": "MySecurePassword123"}

    response = client.post("/api/auth/register", json=user)

    assert response.status_code == 201

    return user


def test_login_success(client, registered_user):
    response = client.post("/api/auth/login", json=registered_user)

    assert response.status_code == 200
    assert response.json()["email"] == registered_user["email"]


def test_login_incorrect_password(client, registered_user):
    response = client.post(
        "/api/auth/login",
        json={"email": registered_user["email"], "password": "IncorrectPassword123"},
    )

    assert response.status_code == 401


def test_login_unknown_email(client):
    response = client.post(
        "/api/auth/login",
        json={"email": "unknown@example.com", "password": "MySecurePassword123"},
    )

    assert response.status_code == 401


def test_login_creates_cookie(client, registered_user):
    response = client.post("/api/auth/login", json=registered_user)

    assert "session_token" in response.cookies
    assert "httponly" in response.headers["set-cookie"].lower()


def test_login_creates_session(client, db, registered_user):
    response = client.post("/api/auth/login", json=registered_user)

    session = db.query(UserSession).filter_by(user_id=response.json()["id"]).one()

    assert session.token_hash != response.cookies["session_token"]


def test_get_current_user(client, registered_user):
    client.post("/api/auth/login", json=registered_user)

    response = client.get("/api/auth/me")

    assert response.status_code == 200
    assert response.json()["email"] == registered_user["email"]


def test_unauthenticated_user(client):
    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_logout(client, registered_user):
    client.post("/api/auth/login", json=registered_user)

    response = client.post("/api/auth/logout")

    assert response.status_code == 204
    assert "session_token" not in client.cookies


def test_logged_out_session_is_invalid(client, registered_user):
    client.post("/api/auth/login", json=registered_user)

    token = client.cookies["session_token"]

    client.post("/api/auth/logout")

    # Attempt to reuse the previous session
    client.cookies.set("session_token", token)

    response = client.get("/api/auth/me")

    assert response.status_code == 401


def test_expired_session(client, db, registered_user):
    from datetime import datetime, timedelta, timezone

    response = client.post("/api/auth/login", json=registered_user)

    session = db.query(UserSession).filter_by(user_id=response.json()["id"]).one()

    session.expires_at = datetime.now(timezone.utc) - timedelta(hours=1)

    db.commit()

    response = client.get("/api/auth/me")

    assert response.status_code == 401
