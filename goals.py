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


def load_goals(path: Path) -> dict[str, Any]:
    """Load goals from JSON file, create empty if missing."""
    if not path.exists():
        return get_empty_week()
    return json.loads(path.read_text(encoding="utf-8"))


def save_goals(path: Path, data: dict[str, Any]) -> None:
    """Save goals to JSON file."""
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def check_week_reset(data: dict[str, Any]) -> dict[str, Any]:
    """Reset data if current Monday is newer than stored week_start."""
    current_monday = get_current_monday()
    if data["week_start"] < current_monday:
        return get_empty_week()
    return data
