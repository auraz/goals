"""Goals tracker web app."""

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from goals import check_week_reset, load_goals, save_goals

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
DAYS = ["mon", "tue", "wed", "thu", "fri"]


def verify_token(token: str | None) -> str:
    """Raise 401 if token missing, return token if valid."""
    if not token:
        raise HTTPException(status_code=401, detail="Token required")
    return token


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, token: str | None = Query(default=None), context: str = Query(default="work"), week: int = Query(default=0)) -> HTMLResponse:
    """Render goals board."""
    token = verify_token(token)
    data = check_week_reset(load_goals(token))
    save_goals(token, data)
    history = data["history"][context]
    max_week = len(history)
    week = max(0, min(week, max_week))
    week_data = data[context] if week == 0 else history[week - 1]
    is_current = week == 0
    return templates.TemplateResponse(request, "index.html", {"data": week_data, "token": token, "context": context, "week": week, "max_week": max_week, "is_current": is_current})


@app.post("/week/goal", response_class=HTMLResponse)
async def set_week_goal(request: Request, token: str | None = Query(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Set week goal text."""
    token = verify_token(token)
    data = check_week_reset(load_goals(token))
    data[context]["week_goal"] = {"text": text}
    save_goals(token, data)
    return templates.TemplateResponse(request, "partials/week_goal.html", {"data": data[context], "token": token, "context": context, "is_current": True})


@app.put("/week/goal", response_class=HTMLResponse)
async def edit_week_goal(request: Request, token: str | None = Query(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Update week goal text."""
    token = verify_token(token)
    data = check_week_reset(load_goals(token))
    if data[context]["week_goal"]:
        data[context]["week_goal"]["text"] = text
        save_goals(token, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data[context], "token": token, "context": context, "is_current": True})


@app.post("/week/complete", response_class=HTMLResponse)
async def complete_week_goal(request: Request, token: str | None = Query(default=None), context: str = Query(default="work")) -> HTMLResponse:
    """Move week goal to done."""
    token = verify_token(token)
    data = check_week_reset(load_goals(token))
    if data[context]["week_goal"]:
        data[context]["week_done"] = {"text": data[context]["week_goal"]["text"]}
        data[context]["week_goal"] = None
    save_goals(token, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data[context], "token": token, "context": context, "is_current": True})


@app.post("/day/{day}/goal", response_class=HTMLResponse)
async def set_day_goal(request: Request, day: str, token: str | None = Query(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Set day goal text."""
    token = verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(token))
    data[context]["days"][day]["goal"] = {"text": text}
    save_goals(token, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "token": token, "context": context, "is_current": True})


@app.put("/day/{day}/goal", response_class=HTMLResponse)
async def edit_day_goal(request: Request, day: str, token: str | None = Query(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Update day goal text."""
    token = verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(token))
    if data[context]["days"][day]["goal"]:
        data[context]["days"][day]["goal"]["text"] = text
        save_goals(token, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "token": token, "context": context, "is_current": True})


@app.post("/day/{day}/complete", response_class=HTMLResponse)
async def complete_day_goal(request: Request, day: str, token: str | None = Query(default=None), context: str = Query(default="work")) -> HTMLResponse:
    """Move day goal to done."""
    token = verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(token))
    if data[context]["days"][day]["goal"]:
        data[context]["days"][day]["done"].append({"text": data[context]["days"][day]["goal"]["text"]})
        data[context]["days"][day]["goal"] = None
    save_goals(token, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "token": token, "context": context, "is_current": True})
