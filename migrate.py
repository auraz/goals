"""One-shot migration from the two-context data model to the prose blob shape.

Reads the current blob from Upstash, converts it, and writes back to the same
key. Run this exactly once, immediately before deploying the new app code.

Usage:
    uv run python migrate.py

Requires UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN in environment.
"""

import json
import os
import sys
from typing import Any

import httpx
from dotenv import load_dotenv

DAYS = ["mon", "tue", "wed", "thu", "fri"]
KEY = "goals"


def _text(item: dict[str, Any] | None, italic: bool, strike: bool) -> str:
    """Format a single goal/done object as a prose phrase with optional wraps."""
    if not item or not item.get("text"):
        return ""
    text = item["text"].strip()
    if strike:
        text = f"~~{text}~~"
    if italic:
        text = f"*{text}*"
    return text


def _day_prose(work_day: dict[str, Any] | None, personal_day: dict[str, Any] | None) -> str:
    """Convert one (work_day, personal_day) pair into a single prose string."""
    parts: list[str] = []
    if work_day:
        for done in work_day.get("done", []) or []:
            parts.append(_text(done, italic=False, strike=True))
        if goal := work_day.get("goal"):
            parts.append(_text(goal, italic=False, strike=False))
    if personal_day:
        for done in personal_day.get("done", []) or []:
            parts.append(_text(done, italic=True, strike=True))
        if goal := personal_day.get("goal"):
            parts.append(_text(goal, italic=True, strike=False))
    parts = [p for p in parts if p]
    if not parts:
        return ""
    return ". ".join(parts) + "."


def _week_line(work: dict[str, Any] | None, personal: dict[str, Any] | None) -> str:
    """Convert the week-level goal+done from both contexts into one sentence."""
    parts: list[str] = []
    if work:
        if done := work.get("week_done"):
            parts.append(_text(done, italic=False, strike=True))
        if goal := work.get("week_goal"):
            parts.append(_text(goal, italic=False, strike=False))
    if personal:
        if done := personal.get("week_done"):
            parts.append(_text(done, italic=True, strike=True))
        if goal := personal.get("week_goal"):
            parts.append(_text(goal, italic=True, strike=False))
    parts = [p for p in parts if p]
    if not parts:
        return ""
    return ". ".join(parts) + "."


def convert_week(work: dict[str, Any] | None, personal: dict[str, Any] | None) -> dict[str, Any]:
    """Convert one old-shape week pair (work, personal) into the new-shape blob."""
    week_start = (work or personal or {"week_start": ""})["week_start"]
    return {
        "week_start": week_start,
        "week_goal": _week_line(work, personal),
        "days": {
            d: _day_prose(
                (work or {}).get("days", {}).get(d),
                (personal or {}).get("days", {}).get(d),
            )
            for d in DAYS
        },
    }


def merge_history(work_hist: list[dict[str, Any]], personal_hist: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Pair old history entries by week_start, convert each pair, sort descending."""
    by_week: dict[str, dict[str, Any]] = {}
    for week in work_hist:
        by_week.setdefault(week["week_start"], {})["work"] = week
    for week in personal_hist:
        by_week.setdefault(week["week_start"], {})["personal"] = week
    converted = [convert_week(pair.get("work"), pair.get("personal")) for pair in by_week.values()]
    converted.sort(key=lambda w: w["week_start"], reverse=True)
    return converted


def _request_get(url: str, token: str) -> Any:
    """GET the stored blob from Upstash."""
    r = httpx.get(f"{url.rstrip('/')}/get/{KEY}", headers={"Authorization": f"Bearer {token}"}, timeout=10)
    r.raise_for_status()
    return r.json().get("result")


def _request_set(url: str, token: str, body: str) -> None:
    """SET the new blob into Upstash."""
    r = httpx.post(f"{url.rstrip('/')}/set/{KEY}", headers={"Authorization": f"Bearer {token}"}, content=body, timeout=10)
    r.raise_for_status()


def main() -> None:
    """Read old blob, convert, write new blob. Exit 0 on success, non-zero on error."""
    load_dotenv()
    url = os.environ["UPSTASH_REDIS_REST_URL"]
    token = os.environ["UPSTASH_REDIS_REST_TOKEN"]
    raw = _request_get(url, token)
    if not raw:
        print("no existing blob — nothing to migrate", file=sys.stderr)
        return
    old = json.loads(raw) if isinstance(raw, str) else raw
    new = {
        **convert_week(old.get("work"), old.get("personal")),
        "history": merge_history(
            old.get("history", {}).get("work", []) or [],
            old.get("history", {}).get("personal", []) or [],
        ),
    }
    snapshot_path = "pre-migration-snapshot.json"
    with open(snapshot_path, "w") as f:
        json.dump(old, f, indent=2)
    print(f"pre-migration snapshot written to {snapshot_path}", file=sys.stderr)
    _request_set(url, token, json.dumps(new))
    print("migration complete", file=sys.stderr)


if __name__ == "__main__":
    main()
