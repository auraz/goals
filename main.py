"""Goals tracker web app — prose bulletin form."""

import os
import secrets
from datetime import date

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from goals import DAYS, check_week_reset, classify_day, load_goals, render, save_goals


def dateline(week_start_iso: str) -> dict[str, str]:
    """Return editorial dateline parts for a week-start ISO date."""
    d = date.fromisoformat(week_start_iso)
    return {"week_number": f"{d.isocalendar().week:02d}", "date_long": d.strftime("%d %b %Y").upper()}


load_dotenv()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
security = HTTPBasic()

STATIC_VERSION = str(int(max(os.path.getmtime(f"static/{f}") for f in ("style.css", "app.js"))))


def auth(creds: HTTPBasicCredentials = Depends(security)) -> None:
    """Verify HTTP Basic credentials against env-configured user/pass."""
    user_ok = secrets.compare_digest(creds.username, os.environ["BASIC_USER"])
    pass_ok = secrets.compare_digest(creds.password, os.environ["BASIC_PASS"])
    if not (user_ok and pass_ok):
        raise HTTPException(status_code=401, detail="Unauthorized", headers={"WWW-Authenticate": "Basic"})


def check_day(day: str) -> None:
    """Raise 400 if day is not a valid weekday slug."""
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")


@app.get("/pr", response_class=HTMLResponse)
async def pr(request: Request) -> HTMLResponse:
    """Public launch post (no auth)."""
    return templates.TemplateResponse(request, "pr.html", {})


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, _: None = Depends(auth), week: int = Query(default=0)) -> HTMLResponse:
    """Render the bulletin for the live week or an archived week (read-only)."""
    data = check_week_reset(load_goals())
    save_goals(data)
    history = data["history"]
    max_week = len(history)
    week = max(0, min(week, max_week))
    is_current = week == 0
    week_data = data if is_current else history[week - 1]
    today = date.today()
    day_states = {d: classify_day(d, today, is_archived=not is_current) for d in DAYS}
    rendered_days = {d: render(week_data["days"][d]) for d in DAYS}
    raw_days = {d: week_data["days"][d] for d in DAYS}
    ctx = {
        "week_goal_raw": week_data["week_goal"],
        "week_goal_rendered": render(week_data["week_goal"]),
        "raw_days": raw_days,
        "rendered_days": rendered_days,
        "day_states": day_states,
        "week": week,
        "max_week": max_week,
        "is_current": is_current,
        "dateline": dateline(week_data["week_start"]),
        "v": STATIC_VERSION,
    }
    return templates.TemplateResponse(request, "index.html", ctx)


@app.put("/week/goal", response_class=HTMLResponse)
async def put_week_goal(request: Request, _: None = Depends(auth), text: str = Form("")) -> HTMLResponse:
    """Save the week-goal prose, return the rendered weekline partial."""
    data = check_week_reset(load_goals())
    data["week_goal"] = text
    save_goals(data)
    ctx = {"week_goal_raw": text, "week_goal_rendered": render(text), "is_current": True}
    return templates.TemplateResponse(request, "partials/weekline.html", ctx)


@app.put("/day/{day}", response_class=HTMLResponse)
async def put_day(request: Request, day: str, _: None = Depends(auth), text: str = Form("")) -> HTMLResponse:
    """Save the prose for one weekday, return the rendered day partial."""
    check_day(day)
    data = check_week_reset(load_goals())
    data["days"][day] = text
    save_goals(data)
    today = date.today()
    ctx = {
        "day": day,
        "raw_days": {day: text},
        "rendered_days": {day: render(text)},
        "day_states": {day: classify_day(day, today)},
        "is_current": True,
    }
    return templates.TemplateResponse(request, "partials/day.html", ctx)
