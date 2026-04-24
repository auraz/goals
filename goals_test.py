"""Tests for goals data module."""

import json
from unittest.mock import MagicMock, patch

from goals import check_week_reset, get_empty_data, get_empty_week, has_content, load_goals, save_goals


def _mock_response(result: object) -> MagicMock:
    """Build a fake httpx response returning {result}."""
    r = MagicMock()
    r.json.return_value = {"result": result}
    r.raise_for_status = MagicMock()
    return r


@patch("goals.httpx.get")
def test_load_goals_creates_empty_when_missing(mock_get: MagicMock) -> None:
    """Load creates empty data when key has no value."""
    mock_get.return_value = _mock_response(None)
    result = load_goals()
    assert result["work"]["week_goal"] is None
    assert "mon" in result["work"]["days"]
    assert result["personal"]["week_goal"] is None


@patch("goals.httpx.get")
def test_load_goals_parses_stored_json(mock_get: MagicMock) -> None:
    """Load parses Upstash JSON-string payload back into a dict."""
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Test goal"}
    mock_get.return_value = _mock_response(json.dumps(data))
    loaded = load_goals()
    assert loaded["work"]["week_goal"]["text"] == "Test goal"


@patch("goals.httpx.post")
def test_save_goals_posts_json_body(mock_post: MagicMock) -> None:
    """Save serializes data and POSTs to /set/<key>."""
    mock_post.return_value = _mock_response("OK")
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Persist me"}
    save_goals(data)
    args, kwargs = mock_post.call_args
    assert args[0].endswith("/set/goals")
    assert json.loads(kwargs["content"])["work"]["week_goal"]["text"] == "Persist me"


def test_check_week_reset_archives_old_data() -> None:
    """Week reset archives data with content to history."""
    old_data = get_empty_data()
    old_data["work"]["week_start"] = "2020-01-06"
    old_data["work"]["week_goal"] = {"text": "Old goal"}
    result = check_week_reset(old_data)
    assert result["work"]["week_goal"] is None
    assert result["work"]["week_start"] > "2020-01-06"
    assert len(result["history"]["work"]) == 1
    assert result["history"]["work"][0]["week_goal"]["text"] == "Old goal"


def test_check_week_reset_skips_empty_weeks() -> None:
    """Week reset does not archive empty weeks."""
    old_data = get_empty_data()
    old_data["work"]["week_start"] = "2020-01-06"
    result = check_week_reset(old_data)
    assert len(result["history"]["work"]) == 0


def test_has_content_detects_week_goal() -> None:
    """Has content returns true when week has goal."""
    week = get_empty_week()
    week["week_goal"] = {"text": "Goal"}
    assert has_content(week)


def test_has_content_detects_day_done() -> None:
    """Has content returns true when day has completed items."""
    week = get_empty_week()
    week["days"]["mon"]["done"].append({"text": "Done"})
    assert has_content(week)


def test_has_content_empty_week() -> None:
    """Has content returns false for empty week."""
    assert not has_content(get_empty_week())
