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


def test_set_week_goal() -> None:
    """POST to /week/goal sets the week goal."""
    response = client.post("/week/goal?token=ok", data={"text": "Test goal"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Test goal" in response.text


def test_complete_week_goal() -> None:
    """POST to /week/complete moves goal to week_done."""
    client.post("/week/goal?token=ok", data={"text": "Complete me"})
    response = client.post("/week/complete?token=ok")
    assert response.status_code == 200


def test_set_day_goal() -> None:
    """POST to /day/{day}/goal sets the day goal."""
    response = client.post("/day/mon/goal?token=ok", data={"text": "Monday task"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Monday task" in response.text


def test_complete_day_goal() -> None:
    """POST to /day/{day}/complete moves goal to day's done."""
    client.post("/day/tue/goal?token=ok", data={"text": "Tuesday task"})
    response = client.post("/day/tue/complete?token=ok")
    assert response.status_code == 200


def test_edit_week_goal() -> None:
    """PUT to /week/goal updates existing week goal."""
    client.post("/week/goal?token=ok", data={"text": "Original"})
    response = client.put("/week/goal?token=ok", data={"text": "Updated"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Updated" in response.text
    assert "Original" not in response.text


def test_edit_day_goal() -> None:
    """PUT to /day/{day}/goal updates existing day goal."""
    client.post("/day/mon/goal?token=ok", data={"text": "Original"})
    response = client.put("/day/mon/goal?token=ok", data={"text": "Updated"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Updated" in response.text
