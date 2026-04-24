"""Goals tracker web app."""

import os
import secrets
from datetime import date

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from goals import DAYS, check_week_reset, load_goals, save_goals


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
async def index(request: Request, _: None = Depends(auth), context: str = Query(default="work"), week: int = Query(default=0)) -> HTMLResponse:
    """Render goals board."""
    data = check_week_reset(load_goals())
    save_goals(data)
    history = data["history"][context]
    max_week = len(history)
    week = max(0, min(week, max_week))
    week_data = data[context] if week == 0 else history[week - 1]
    is_current = week == 0
    ctx = {"data": week_data, "context": context, "week": week, "max_week": max_week, "is_current": is_current}
    ctx |= {"dateline": dateline(week_data["week_start"]), "v": STATIC_VERSION}
    return templates.TemplateResponse(request, "index.html", ctx)


@app.post("/week/goal", response_class=HTMLResponse)
async def set_week_goal(request: Request, _: None = Depends(auth), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Set week goal text."""
    data = check_week_reset(load_goals())
    data[context]["week_goal"] = {"text": text}
    save_goals(data)
    return templates.TemplateResponse(request, "partials/week_goal.html", {"data": data[context], "context": context, "is_current": True})


@app.put("/week/goal", response_class=HTMLResponse)
async def edit_week_goal(request: Request, _: None = Depends(auth), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Update week goal text."""
    data = check_week_reset(load_goals())
    if data[context]["week_goal"]:
        data[context]["week_goal"]["text"] = text
        save_goals(data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data[context], "context": context, "is_current": True})


@app.post("/week/complete", response_class=HTMLResponse)
async def complete_week_goal(request: Request, _: None = Depends(auth), context: str = Query(default="work")) -> HTMLResponse:
    """Move week goal to done."""
    data = check_week_reset(load_goals())
    if data[context]["week_goal"]:
        data[context]["week_done"] = {"text": data[context]["week_goal"]["text"]}
        data[context]["week_goal"] = None
    save_goals(data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data[context], "context": context, "is_current": True})


@app.post("/day/{day}/goal", response_class=HTMLResponse)
async def set_day_goal(request: Request, day: str, _: None = Depends(auth), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Set day goal text."""
    check_day(day)
    data = check_week_reset(load_goals())
    data[context]["days"][day]["goal"] = {"text": text}
    save_goals(data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "context": context, "is_current": True})


@app.put("/day/{day}/goal", response_class=HTMLResponse)
async def edit_day_goal(request: Request, day: str, _: None = Depends(auth), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Update day goal text."""
    check_day(day)
    data = check_week_reset(load_goals())
    if data[context]["days"][day]["goal"]:
        data[context]["days"][day]["goal"]["text"] = text
        save_goals(data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "context": context, "is_current": True})


@app.post("/day/{day}/complete", response_class=HTMLResponse)
async def complete_day_goal(request: Request, day: str, _: None = Depends(auth), context: str = Query(default="work")) -> HTMLResponse:
    """Move day goal to done."""
    check_day(day)
    data = check_week_reset(load_goals())
    if data[context]["days"][day]["goal"]:
        data[context]["days"][day]["done"].append({"text": data[context]["days"][day]["goal"]["text"]})
        data[context]["days"][day]["goal"] = None
    save_goals(data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "context": context, "is_current": True})
