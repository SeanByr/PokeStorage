from app.models import User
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
