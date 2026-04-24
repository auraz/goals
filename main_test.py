"""Tests for FastAPI app — prose bulletin routes."""

import base64
import json
import os
from unittest.mock import MagicMock, patch

os.environ["BASIC_USER"] = "test"
os.environ["BASIC_PASS"] = "secret"
os.environ.setdefault("UPSTASH_REDIS_REST_URL", "https://example.upstash.io")
os.environ.setdefault("UPSTASH_REDIS_REST_TOKEN", "test-token")

from fastapi.testclient import TestClient  # noqa: E402

from goals import get_empty_data  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)
AUTH = {"Authorization": "Basic " + base64.b64encode(b"test:secret").decode()}


def _mock_pair(stored: dict | None = None) -> tuple[MagicMock, MagicMock]:
    """Build httpx.get/httpx.post mocks for the Upstash REST calls."""
    get_mock = MagicMock()
    get_mock.return_value.json.return_value = {"result": json.dumps(stored) if stored else None}
    get_mock.return_value.raise_for_status = MagicMock()
    post_mock = MagicMock()
    post_mock.return_value.json.return_value = {"result": "OK"}
    post_mock.return_value.raise_for_status = MagicMock()
    return get_mock, post_mock


def test_no_auth_returns_401() -> None:
    """Request without auth returns 401."""
    response = client.get("/")
    assert response.status_code == 401


def test_wrong_password_returns_401() -> None:
    """Request with wrong password returns 401."""
    bad = {"Authorization": "Basic " + base64.b64encode(b"test:wrong").decode()}
    response = client.get("/", headers=bad)
    assert response.status_code == 401


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_valid_auth_returns_200(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """Request with valid Basic Auth returns 200."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.get("/", headers=AUTH)
    assert response.status_code == 200


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_put_week_goal_saves_prose(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """PUT /week/goal stores the prose and returns the rendered partial."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.put("/week/goal", data={"text": "Ship v2, *finish shelf*"}, headers=AUTH)
    assert response.status_code == 200
    assert "<em>finish shelf</em>" in response.text


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_put_day_saves_prose(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """PUT /day/{day} stores prose and returns the rendered day partial."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.put("/day/mon", data={"text": "~~done~~ and *personal*"}, headers=AUTH)
    assert response.status_code == 200
    assert "<s>done</s>" in response.text
    assert "<em>personal</em>" in response.text


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_put_day_invalid_slug_returns_400(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """PUT /day/xyz for a bad slug returns 400."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.put("/day/xyz", data={"text": "x"}, headers=AUTH)
    assert response.status_code == 400


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_index_renders_rendered_days(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """Index response contains rendered tokens for stored prose."""
    stored = get_empty_data()
    stored["days"]["mon"] = "*italic* and ~~done~~"
    g, p = _mock_pair(stored=stored)
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.get("/", headers=AUTH)
    assert response.status_code == 200
    assert "<em>italic</em>" in response.text
    assert "<s>done</s>" in response.text


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_pr_public_no_auth(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """GET /pr is public — no auth required."""
    response = client.get("/pr")
    assert response.status_code == 200
