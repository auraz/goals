"""Tests for FastAPI app."""

from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from goals import get_empty_data
from main import app

client = TestClient(app)


def mock_supabase_data(data: dict | None = None):
    """Create mock for Supabase that returns specified data."""
    mock = MagicMock()
    if data:
        mock.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [{"data": data}]
    else:
        mock.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []
    mock.table.return_value.upsert.return_value.execute.return_value = None
    mock.auth.get_user.return_value.user.id = "test-user-id"
    return mock


def test_no_auth_redirects_to_login() -> None:
    """Request without auth redirects to login."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/login"


def test_login_page_returns_200() -> None:
    """Login page renders successfully."""
    response = client.get("/login")
    assert response.status_code == 200
    assert "Sign in with Google" in response.text


@patch("main.get_supabase")
@patch("goals.get_supabase")
def test_valid_auth_returns_200(mock_goals_supabase: MagicMock, mock_main_supabase: MagicMock) -> None:
    """Request with valid auth cookie returns 200."""
    mock = mock_supabase_data()
    mock_goals_supabase.return_value = mock
    mock_main_supabase.return_value = mock
    response = client.get("/", cookies={"access_token": "valid-token"})
    assert response.status_code == 200


@patch("main.get_supabase")
@patch("goals.get_supabase")
def test_set_week_goal(mock_goals_supabase: MagicMock, mock_main_supabase: MagicMock) -> None:
    """POST to /week/goal sets the week goal."""
    mock = mock_supabase_data()
    mock_goals_supabase.return_value = mock
    mock_main_supabase.return_value = mock
    response = client.post("/week/goal", data={"text": "Test goal"}, cookies={"access_token": "valid-token"})
    assert response.status_code == 200


@patch("main.get_supabase")
@patch("goals.get_supabase")
def test_complete_week_goal(mock_goals_supabase: MagicMock, mock_main_supabase: MagicMock) -> None:
    """POST to /week/complete moves goal to week_done."""
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Complete me"}
    mock = mock_supabase_data(data)
    mock_goals_supabase.return_value = mock
    mock_main_supabase.return_value = mock
    response = client.post("/week/complete", cookies={"access_token": "valid-token"})
    assert response.status_code == 200


@patch("main.get_supabase")
@patch("goals.get_supabase")
def test_set_day_goal(mock_goals_supabase: MagicMock, mock_main_supabase: MagicMock) -> None:
    """POST to /day/{day}/goal sets the day goal."""
    mock = mock_supabase_data()
    mock_goals_supabase.return_value = mock
    mock_main_supabase.return_value = mock
    response = client.post("/day/mon/goal", data={"text": "Monday task"}, cookies={"access_token": "valid-token"})
    assert response.status_code == 200
