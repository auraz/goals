"""Tests for goals data module."""

from pathlib import Path

from goals import check_week_reset, get_empty_week, load_goals, save_goals


def test_load_goals_creates_empty_when_missing(tmp_path: Path) -> None:
    """Load creates empty week data when file missing."""
    data_file = tmp_path / "data.json"
    result = load_goals(data_file)
    assert result["week_goal"] is None
    assert "mon" in result["days"]


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    """Save and load preserves data including Unicode."""
    data_file = tmp_path / "data.json"
    data = get_empty_week()
    data["week_goal"] = {"text": "Зробити фічу", "completed": False}
    save_goals(data_file, data)
    loaded = load_goals(data_file)
    assert loaded["week_goal"]["text"] == "Зробити фічу"


def test_check_week_reset_clears_old_data() -> None:
    """Week reset clears data when week_start is in the past."""
    old_data = get_empty_week()
    old_data["week_start"] = "2020-01-06"
    old_data["week_goal"] = {"text": "Old goal", "completed": False}
    result = check_week_reset(old_data)
    assert result["week_goal"] is None
    assert result["week_start"] > "2020-01-06"
