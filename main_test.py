"""Tests for FastAPI app."""
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_no_token_returns_401() -> None:
    """Request without token returns 401."""
    response = client.get("/")
    assert response.status_code == 401


def test_wrong_token_returns_401() -> None:
    """Request with wrong token returns 401."""
    response = client.get("/?token=wrong")
    assert response.status_code == 401


def test_valid_token_returns_200() -> None:
    """Request with valid token returns 200."""
    response = client.get("/?token=ok")
    assert response.status_code == 200
