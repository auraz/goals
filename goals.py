"""Goals data management with Upstash Redis storage."""

import html
import json
import os
import re
from datetime import date, timedelta
from typing import Any

import httpx
from dotenv import load_dotenv

load_dotenv()


def render(text: str) -> str:
    """Render prose with *italic* and ~~strike~~ tokens to escaped HTML."""
    out = html.escape(text, quote=True)
    out = re.sub(r"~~([^\n]+?)~~", r"<s>\1</s>", out)
    return re.sub(r"\*([^*\n]+?)\*", r"<em>\1</em>", out)


DAYS = ["mon", "tue", "wed", "thu", "fri"]


def classify_day(day: str, today: date, is_archived: bool = False) -> str:
    """Return 'past', 'today', or 'future' for a weekday slug relative to today."""
    if is_archived:
        return "past"
    weekday = today.weekday()
    if weekday >= 5:
        return "past"
    index = DAYS.index(day)
    if index < weekday:
        return "past"
    if index == weekday:
        return "today"
    return "future"


KEY = "goals"


def _request(*path: str, body: str | None = None) -> Any:
    """Call Upstash REST API and return the result field."""
    url = f"{os.environ['UPSTASH_REDIS_REST_URL'].rstrip('/')}/{'/'.join(path)}"
    headers = {"Authorization": f"Bearer {os.environ['UPSTASH_REDIS_REST_TOKEN']}"}
    if body is None:
        r = httpx.get(url, headers=headers, timeout=10)
    else:
        r = httpx.post(url, headers=headers, content=body, timeout=10)
    r.raise_for_status()
    return r.json().get("result")


def get_current_monday() -> str:
    """Return ISO date string of current week's Monday."""
    today = date.today()
    return (today - timedelta(days=today.weekday())).isoformat()


def get_empty_week() -> dict[str, Any]:
    """Return an empty week blob (no history field — that lives at top level)."""
    return {"week_start": get_current_monday(), "week_goal": "", "days": {d: "" for d in DAYS}}


def get_empty_data() -> dict[str, Any]:
    """Return an empty top-level blob: one week + a flat history list."""
    return {**get_empty_week(), "history": []}


def load_goals() -> dict[str, Any]:
    """Load goals blob from Upstash; return empty blob if missing."""
    raw = _request("get", KEY)
    if not raw:
        return get_empty_data()
    data = json.loads(raw) if isinstance(raw, str) else raw
    if "history" not in data:
        data["history"] = []
    return data


def save_goals(data: dict[str, Any]) -> None:
    """Save goals blob to Upstash."""
    _request("set", KEY, body=json.dumps(data))


def has_content(week: dict[str, Any]) -> bool:
    """Check whether a week has any week-goal or day prose."""
    if week["week_goal"]:
        return True
    return any(week["days"][d] for d in DAYS)


def check_week_reset(data: dict[str, Any]) -> dict[str, Any]:
    """Rotate the current week into history if its week_start predates this Monday."""
    current_monday = get_current_monday()
    if data["week_start"] < current_monday:
        current_week = {"week_start": data["week_start"], "week_goal": data["week_goal"], "days": data["days"]}
        if has_content(current_week):
            data["history"].insert(0, current_week)
        empty = get_empty_week()
        data["week_start"] = empty["week_start"]
        data["week_goal"] = empty["week_goal"]
        data["days"] = empty["days"]
    return data
