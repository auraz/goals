"""Tests for goals data module."""

from pathlib import Path

from goals import check_week_reset, get_empty_data, get_empty_week, load_goals, save_goals


def test_load_goals_creates_empty_when_missing(tmp_path: Path) -> None:
    """Load creates empty data with both contexts when file missing."""
    data_file = tmp_path / "data.json"
    result = load_goals(data_file)
    assert result["work"]["week_goal"] is None
    assert "mon" in result["work"]["days"]
    assert result["personal"]["week_goal"] is None


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    """Save and load preserves data including Unicode."""
    data_file = tmp_path / "data.json"
    data = get_empty_data()
    data["work"]["week_goal"] = {"text": "Зробити фічу", "completed": False}
    save_goals(data_file, data)
    loaded = load_goals(data_file)
    assert loaded["work"]["week_goal"]["text"] == "Зробити фічу"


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


def test_load_goals_migrates_old_format(tmp_path: Path) -> None:
    """Load migrates old single-context format to new structure."""
    data_file = tmp_path / "data.json"
    old_data = get_empty_week()
    old_data["week_goal"] = {"text": "Migrated"}
    save_goals(data_file, old_data)
    result = load_goals(data_file)
    assert result["work"]["week_goal"]["text"] == "Migrated"
    assert result["personal"]["week_goal"] is None
    assert "history" in result
