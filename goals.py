"""Goals data management."""

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any


def get_current_monday() -> str:
    """Return ISO date string of current week's Monday."""
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return monday.isoformat()


def get_empty_week() -> dict[str, Any]:
    """Return empty week data structure."""
    return {
        "week_start": get_current_monday(),
        "week_goal": None,
        "days": {day: {"goal": None, "done": []} for day in ["mon", "tue", "wed", "thu", "fri"]},
        "week_done": None,
    }


def get_empty_data() -> dict[str, Any]:
    """Return empty data structure with work and personal contexts."""
    return {"work": get_empty_week(), "personal": get_empty_week(), "history": {"work": [], "personal": []}}


def load_goals(path: Path) -> dict[str, Any]:
    """Load goals from JSON file, migrate old format if needed."""
    if not path.exists():
        return get_empty_data()
    data = json.loads(path.read_text(encoding="utf-8"))
    if "work" not in data:
        return {"work": data, "personal": get_empty_week(), "history": {"work": [], "personal": []}}
    if "history" not in data:
        data["history"] = {"work": [], "personal": []}
    return data


def save_goals(path: Path, data: dict[str, Any]) -> None:
    """Save goals to JSON file."""
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def has_content(week: dict[str, Any]) -> bool:
    """Check if week has any goals or completed items."""
    if week["week_goal"] or week["week_done"]:
        return True
    return any(day["goal"] or day["done"] for day in week["days"].values())


def check_week_reset(data: dict[str, Any]) -> dict[str, Any]:
    """Archive and reset each context if current Monday is newer than stored week_start."""
    current_monday = get_current_monday()
    for ctx in ["work", "personal"]:
        if data[ctx]["week_start"] < current_monday:
            if has_content(data[ctx]):
                data["history"][ctx].insert(0, data[ctx])
            data[ctx] = get_empty_week()
    return data
