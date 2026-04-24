"""Tests for one-shot old-shape to new-shape migration."""

from migrate import convert_week, merge_history


def test_convert_week_work_only():
    """Work context with goal and done, empty personal → roman tokens only."""
    old = {
        "work": {
            "week_start": "2026-02-02",
            "week_goal": {"text": "Updated"},
            "week_done": {"text": "Complete me"},
            "days": {
                "mon": {"goal": {"text": "Updated"}, "done": [{"text": "Start the week"}]},
                "tue": {"goal": None, "done": []},
                "wed": {"goal": None, "done": []},
                "thu": {"goal": None, "done": []},
                "fri": {"goal": None, "done": []},
            },
        },
        "personal": None,
    }
    new = convert_week(old["work"], old["personal"])
    assert new["week_start"] == "2026-02-02"
    assert "~~Complete me~~" in new["week_goal"]
    assert "Updated" in new["week_goal"]
    assert new["days"]["mon"] == "~~Start the week~~. Updated."
    assert new["days"]["tue"] == ""


def test_convert_week_work_and_personal():
    """Personal content wraps in italic tokens."""
    work = {
        "week_start": "2026-02-02",
        "week_goal": {"text": "Ship v2"},
        "week_done": None,
        "days": {
            "mon": {"goal": {"text": "perf convos"}, "done": []},
            "tue": {"goal": None, "done": []},
            "wed": {"goal": None, "done": []},
            "thu": {"goal": None, "done": []},
            "fri": {"goal": None, "done": []},
        },
    }
    personal = {
        "week_start": "2026-02-02",
        "week_goal": {"text": "finish shelf"},
        "week_done": None,
        "days": {
            "mon": {"goal": {"text": "sand"}, "done": [{"text": "planed"}]},
            "tue": {"goal": None, "done": []},
            "wed": {"goal": None, "done": []},
            "thu": {"goal": None, "done": []},
            "fri": {"goal": None, "done": []},
        },
    }
    new = convert_week(work, personal)
    assert new["week_goal"] == "Ship v2. *finish shelf*."
    assert new["days"]["mon"] == "perf convos. *~~planed~~*. *sand*."


def test_convert_week_empty_personal_context_is_none():
    """Passing None for personal must not crash."""
    work = {
        "week_start": "2026-02-02",
        "week_goal": None,
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }
    new = convert_week(work, None)
    assert new["week_goal"] == ""
    assert new["days"]["mon"] == ""


def test_merge_history_pairs_by_week_start():
    """Two parallel history lists pair by week_start, produce one blob per pair."""
    work_hist = [{
        "week_start": "2026-01-26",
        "week_goal": {"text": "W1"},
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }]
    personal_hist = [{
        "week_start": "2026-01-26",
        "week_goal": {"text": "P1"},
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }]
    merged = merge_history(work_hist, personal_hist)
    assert len(merged) == 1
    assert merged[0]["week_start"] == "2026-01-26"
    assert merged[0]["week_goal"] == "W1. *P1*."


def test_merge_history_orphans_pair_with_empty():
    """A week present in one list but not the other still converts."""
    work_hist = [{
        "week_start": "2026-01-26",
        "week_goal": {"text": "W1"},
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }]
    merged = merge_history(work_hist, [])
    assert len(merged) == 1
    assert merged[0]["week_goal"] == "W1."


def test_merge_history_sorts_descending():
    """Merged history is sorted newest first by week_start."""
    work_hist = [
        {"week_start": "2026-01-26", "week_goal": None, "week_done": None,
         "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")}},
        {"week_start": "2026-02-02", "week_goal": None, "week_done": None,
         "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")}},
    ]
    merged = merge_history(work_hist, [])
    assert merged[0]["week_start"] == "2026-02-02"
    assert merged[1]["week_start"] == "2026-01-26"
