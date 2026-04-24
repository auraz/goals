"""Tests for FastAPI app."""

import base64
import json
import os
from unittest.mock import MagicMock, patch

os.environ.setdefault("BASIC_USER", "test")
os.environ.setdefault("BASIC_PASS", "secret")
os.environ.setdefault("UPSTASH_REDIS_REST_URL", "https://example.upstash.io")
os.environ.setdefault("UPSTASH_REDIS_REST_TOKEN", "test-token")

from fastapi.testclient import TestClient  # noqa: E402

from goals import get_empty_data  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)
AUTH = {"Authorization": "Basic " + base64.b64encode(b"test:secret").decode()}


def _mock_pair(stored: dict | None = None) -> tuple[MagicMock, MagicMock]:
    """Build httpx.get/httpx.post mocks for the upstash REST calls."""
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
def test_set_week_goal(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """POST /week/goal sets the week goal."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.post("/week/goal", data={"text": "Test goal"}, headers=AUTH)
    assert response.status_code == 200


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_complete_week_goal(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """POST /week/complete moves goal to week_done."""
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Complete me"}
    g, p = _mock_pair(stored=data)
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.post("/week/complete", headers=AUTH)
    assert response.status_code == 200


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_set_day_goal(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """POST /day/{day}/goal sets the day goal."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.post("/day/mon/goal", data={"text": "Monday task"}, headers=AUTH)
    assert response.status_code == 200


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_invalid_day_returns_400(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """POST to invalid day slug returns 400."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.post("/day/xyz/goal", data={"text": "x"}, headers=AUTH)
    assert response.status_code == 400
