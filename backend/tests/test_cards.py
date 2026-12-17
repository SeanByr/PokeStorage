from unittest.mock import patch
from uuid import uuid4

import httpx
import pytest


@pytest.fixture
def authenticated_client(client):
    # Register and log in a test user
    credentials = {
        "email": f"{uuid4().hex}@example.com",
        "password": "MySecurePassword123",
    }

    assert client.post("/api/auth/register", json=credentials).status_code == 201
    assert client.post("/api/auth/login", json=credentials).status_code == 200

    return client


def test_search_requires_authentication(client):
    response = client.get("/api/cards/search?name=Pikachu")

    assert response.status_code == 401


@patch("httpx.get")
def test_search_cards(mock_get, authenticated_client):
    # Simulate a response from TCGdex
    mock_get.return_value.json.return_value = [
        {
            "id": "base1-58",
            "name": "Pikachu",
            "localId": "58",
            "image": "https://assets.tcgdex.net/en/base/base1/58",
        }
    ]

    response = authenticated_client.get("/api/cards/search?name=Pikachu")

    assert response.status_code == 200
    assert response.json()[0]["name"] == "Pikachu"
    assert response.json()[0]["id"] == "base1-58"
    assert response.json()[0]["image_url"].endswith("/high.webp")


@patch("httpx.get")
def test_search_no_results(mock_get, authenticated_client):
    mock_get.return_value.json.return_value = []

    response = authenticated_client.get("/api/cards/search?name=FakePokemon")

    assert response.status_code == 200
    assert response.json() == []


def test_search_empty_name(authenticated_client):
    response = authenticated_client.get("/api/cards/search?name=")

    assert response.status_code == 422


@patch("httpx.get")
def test_tcgdex_unavailable(mock_get, authenticated_client):
    # Simulate an external API connection failure
    mock_get.side_effect = httpx.ConnectError("Connection failed")

    response = authenticated_client.get("/api/cards/search?name=Pikachu")

    assert response.status_code == 503
