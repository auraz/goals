"""Tests for goals data module."""

import json
from datetime import date
from unittest.mock import MagicMock

from goals import DAYS, check_week_reset, classify_day, has_content, load_goals, render, save_goals


def _mock_response(result: object) -> MagicMock:
    """Build a fake httpx response returning {result}."""
    r = MagicMock()
    r.json.return_value = {"result": result}
    r.raise_for_status = MagicMock()
    return r


def test_load_goals_returns_empty_when_missing(monkeypatch):
    """Missing Redis key yields a canonical empty blob."""
    monkeypatch.setattr("goals._request", lambda *a, **k: None)
    data = load_goals()
    assert data["week_goal"] == ""
    assert data["history"] == []
    assert all(data["days"][d] == "" for d in DAYS)


def test_load_goals_parses_stored_json(monkeypatch):
    """Stored JSON string is parsed into a dict."""
    stored = {"week_start": "2026-04-20", "week_goal": "ship", "days": {d: "" for d in DAYS}, "history": []}
    monkeypatch.setattr("goals._request", lambda *a, **k: json.dumps(stored))
    data = load_goals()
    assert data["week_goal"] == "ship"


def test_save_goals_posts_json_body(monkeypatch):
    """save_goals sends the blob as a JSON-encoded POST body."""
    captured = {}

    def fake_request(*path, body=None):
        captured["body"] = body
        return "OK"

    monkeypatch.setattr("goals._request", fake_request)
    save_goals({"week_start": "2026-04-20", "week_goal": "x", "days": {d: "" for d in DAYS}, "history": []})
    assert json.loads(captured["body"])["week_goal"] == "x"


def test_has_content_detects_week_goal():
    """A non-empty week_goal counts as content."""
    week = {"week_start": "2026-04-20", "week_goal": "ship", "days": {d: "" for d in DAYS}}
    assert has_content(week) is True


def test_has_content_detects_day_prose():
    """Non-empty prose on any day counts as content."""
    week = {"week_start": "2026-04-20", "week_goal": "", "days": {**{d: "" for d in DAYS}, "wed": "something"}}
    assert has_content(week) is True


def test_has_content_empty_week():
    """A truly empty week reports no content."""
    week = {"week_start": "2026-04-20", "week_goal": "", "days": {d: "" for d in DAYS}}
    assert has_content(week) is False


def test_check_week_reset_archives_old_week(monkeypatch):
    """A stale current week rotates into history; current is replaced by empty."""
    monkeypatch.setattr("goals.get_current_monday", lambda: "2026-04-20")
    data = {"week_start": "2026-04-13", "week_goal": "last", "days": {**{d: "" for d in DAYS}, "mon": "mon prose"}, "history": []}
    reset = check_week_reset(data)
    assert len(reset["history"]) == 1
    assert reset["history"][0]["week_start"] == "2026-04-13"
    assert reset["history"][0]["week_goal"] == "last"
    assert reset["week_start"] == "2026-04-20"
    assert reset["week_goal"] == ""
    assert all(reset["days"][d] == "" for d in DAYS)


def test_check_week_reset_skips_empty_weeks(monkeypatch):
    """An empty stale week is not archived — just replaced."""
    monkeypatch.setattr("goals.get_current_monday", lambda: "2026-04-20")
    data = {"week_start": "2026-04-13", "week_goal": "", "days": {d: "" for d in DAYS}, "history": []}
    reset = check_week_reset(data)
    assert reset["history"] == []
    assert reset["week_start"] == "2026-04-20"


def test_check_week_reset_preserves_current_week(monkeypatch):
    """A current-week blob is returned unchanged."""
    monkeypatch.setattr("goals.get_current_monday", lambda: "2026-04-20")
    data = {"week_start": "2026-04-20", "week_goal": "in progress", "days": {d: "" for d in DAYS}, "history": []}
    reset = check_week_reset(data)
    assert reset["week_goal"] == "in progress"
    assert reset["history"] == []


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
