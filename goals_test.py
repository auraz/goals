"""Tests for goals data module."""

from unittest.mock import MagicMock, patch

from goals import check_week_reset, get_empty_data, get_empty_week, has_content, load_goals, save_goals


@patch("goals.get_supabase")
def test_load_goals_creates_empty_when_missing(mock_supabase: MagicMock) -> None:
    """Load creates empty data when no record exists."""
    mock_supabase.return_value.table.return_value.select.return_value.eq.return_value.execute.return_value.data = []
    result = load_goals("test-token")
    assert result["work"]["week_goal"] is None
    assert "mon" in result["work"]["days"]
    assert result["personal"]["week_goal"] is None


@patch("goals.get_supabase")
def test_save_and_load_roundtrip(mock_supabase: MagicMock) -> None:
    """Save and load preserves data."""
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Test goal"}
    mock_supabase.return_value.table.return_value.select.return_value.eq.return_value.execute.return_value.data = [{"data": data}]
    loaded = load_goals("test-token")
    assert loaded["work"]["week_goal"]["text"] == "Test goal"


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
