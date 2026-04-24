"""Tests for goals data module."""

import json
from datetime import date
from unittest.mock import MagicMock, patch

from goals import DAYS, check_week_reset, classify_day, get_empty_data, get_empty_week, has_content, load_goals, render, save_goals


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


def test_renderer_empty_string():
    """Empty string renders to empty string."""
    assert render("") == ""


def test_renderer_plain_text_unchanged():
    """Plain text passes through unchanged."""
    assert render("hello world") == "hello world"


def test_renderer_italic_token():
    """Single-asterisk wrap renders as em."""
    assert render("*hello*") == "<em>hello</em>"


def test_renderer_strike_token():
    """Double-tilde wrap renders as s."""
    assert render("~~hello~~") == "<s>hello</s>"


def test_renderer_nested_strike_wraps_italic():
    """Strike outer, italic inner renders nested."""
    assert render("~~*hello*~~") == "<s><em>hello</em></s>"


def test_renderer_nested_italic_wraps_strike():
    """Italic outer, strike inner renders nested."""
    assert render("*~~hello~~*") == "<em><s>hello</s></em>"


def test_renderer_unclosed_italic_renders_literal():
    """Unclosed asterisk renders as literal text."""
    assert render("*unclosed") == "*unclosed"


def test_renderer_unclosed_strike_renders_literal():
    """Unclosed tilde pair renders as literal text."""
    assert render("~~also unclosed") == "~~also unclosed"


def test_renderer_escapes_html():
    """HTML characters are escaped before token rendering."""
    assert render("<script>alert('xss')</script>") == "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;"


def test_renderer_ignores_other_markdown():
    """Headers, backticks, links render as literal text."""
    assert render("# not a header") == "# not a header"
    assert render("`code`") == "`code`"
    assert render("[link](url)") == "[link](url)"


def test_classify_today():
    """The weekday matching today is classified as 'today'."""
    wed = date(2026, 4, 22)  # Wednesday
    assert classify_day("wed", wed) == "today"


def test_classify_past_days():
    """Weekdays before today's index are 'past'."""
    wed = date(2026, 4, 22)
    assert classify_day("mon", wed) == "past"
    assert classify_day("tue", wed) == "past"


def test_classify_future_days():
    """Weekdays after today's index are 'future'."""
    wed = date(2026, 4, 22)
    assert classify_day("thu", wed) == "future"
    assert classify_day("fri", wed) == "future"


def test_classify_weekend_all_past():
    """Sat/Sun: all five weekdays render as 'past'."""
    sat = date(2026, 4, 25)
    sun = date(2026, 4, 26)
    for d in DAYS:
        assert classify_day(d, sat) == "past"
        assert classify_day(d, sun) == "past"


def test_classify_archived_week_all_past():
    """Archived weeks render all days as 'past' regardless of today."""
    wed = date(2026, 4, 22)
    for d in DAYS:
        assert classify_day(d, wed, is_archived=True) == "past"
