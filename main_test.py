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
    return mock


def test_no_token_returns_401() -> None:
    """Request without token returns 401."""
    response = client.get("/")
    assert response.status_code == 401


@patch("goals.get_supabase")
def test_valid_token_returns_200(mock_supabase: MagicMock) -> None:
    """Request with valid token returns 200."""
    mock_supabase.return_value = mock_supabase_data()
    response = client.get("/?token=ok")
    assert response.status_code == 200


@patch("goals.get_supabase")
def test_set_week_goal(mock_supabase: MagicMock) -> None:
    """POST to /week/goal sets the week goal."""
    mock_supabase.return_value = mock_supabase_data()
    response = client.post("/week/goal?token=ok", data={"text": "Test goal"})
    assert response.status_code == 200


@patch("goals.get_supabase")
def test_complete_week_goal(mock_supabase: MagicMock) -> None:
    """POST to /week/complete moves goal to week_done."""
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Complete me"}
    mock_supabase.return_value = mock_supabase_data(data)
    response = client.post("/week/complete?token=ok")
    assert response.status_code == 200


@patch("goals.get_supabase")
def test_set_day_goal(mock_supabase: MagicMock) -> None:
    """POST to /day/{day}/goal sets the day goal."""
    mock_supabase.return_value = mock_supabase_data()
    response = client.post("/day/mon/goal?token=ok", data={"text": "Monday task"})
    assert response.status_code == 200


@patch("goals.get_supabase")
def test_complete_day_goal(mock_supabase: MagicMock) -> None:
    """POST to /day/{day}/complete moves goal to day's done."""
    data = get_empty_data()
    data["work"]["days"]["tue"]["goal"] = {"text": "Tuesday task"}
    mock_supabase.return_value = mock_supabase_data(data)
    response = client.post("/day/tue/complete?token=ok")
    assert response.status_code == 200


@patch("goals.get_supabase")
def test_edit_week_goal(mock_supabase: MagicMock) -> None:
    """PUT to /week/goal updates existing week goal."""
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Original"}
    mock_supabase.return_value = mock_supabase_data(data)
    response = client.put("/week/goal?token=ok", data={"text": "Updated"})
    assert response.status_code == 200


@patch("goals.get_supabase")
def test_edit_day_goal(mock_supabase: MagicMock) -> None:
    """PUT to /day/{day}/goal updates existing day goal."""
    data = get_empty_data()
    data["work"]["days"]["mon"]["goal"] = {"text": "Original"}
    mock_supabase.return_value = mock_supabase_data(data)
    response = client.put("/day/mon/goal?token=ok", data={"text": "Updated"})
    assert response.status_code == 200
