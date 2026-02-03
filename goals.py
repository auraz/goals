"""Goals data management with Supabase storage."""

import os
from datetime import date, timedelta
from typing import Any

from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

_supabase: Client | None = None


def get_supabase() -> Client:
    """Get or create Supabase client."""
    global _supabase
    if _supabase is None:
        _supabase = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_KEY"])
    return _supabase


def get_current_monday() -> str:
    """Return ISO date string of current week's Monday."""
    today = date.today()
    return (today - timedelta(days=today.weekday())).isoformat()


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


def load_goals(token: str) -> dict[str, Any]:
    """Load goals from Supabase for given token."""
    result = get_supabase().table("goals").select("data").eq("token", token).execute()
    if not result.data:
        return get_empty_data()
    data = result.data[0]["data"]
    if "history" not in data:
        data["history"] = {"work": [], "personal": []}
    return data


def save_goals(token: str, data: dict[str, Any]) -> None:
    """Save goals to Supabase for given token."""
    get_supabase().table("goals").upsert({"token": token, "data": data}).execute()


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
