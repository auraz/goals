"""Goals tracker web app."""

from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from goals import check_week_reset, load_goals, save_goals

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
DATA_FILE = Path("/data/data.json") if Path("/data").exists() else Path("data.json")
TOKEN = "ok"
DAYS = ["mon", "tue", "wed", "thu", "fri"]


def verify_token(token: str | None) -> None:
    """Raise 401 if token invalid."""
    if token != TOKEN:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, token: str | None = Query(default=None)) -> HTMLResponse:
    """Render goals board."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "index.html", {"data": data, "token": token})


@app.post("/week/goal", response_class=HTMLResponse)
async def set_week_goal(request: Request, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Set week goal text."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    data["week_goal"] = {"text": text}
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/week_goal.html", {"data": data, "token": token})


@app.put("/week/goal", response_class=HTMLResponse)
async def edit_week_goal(request: Request, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Update week goal text."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    if data["week_goal"]:
        data["week_goal"]["text"] = text
        save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data, "token": token})


@app.post("/week/complete", response_class=HTMLResponse)
async def complete_week_goal(request: Request, token: str | None = Query(default=None)) -> HTMLResponse:
    """Move week goal to done."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    if data["week_goal"]:
        data["week_done"] = {"text": data["week_goal"]["text"]}
        data["week_goal"] = None
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data, "token": token})


@app.post("/day/{day}/goal", response_class=HTMLResponse)
async def set_day_goal(request: Request, day: str, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Set day goal text."""
    verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(DATA_FILE))
    data["days"][day]["goal"] = {"text": text}
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data["days"][day], "token": token})


@app.put("/day/{day}/goal", response_class=HTMLResponse)
async def edit_day_goal(request: Request, day: str, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Update day goal text."""
    verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(DATA_FILE))
    if data["days"][day]["goal"]:
        data["days"][day]["goal"]["text"] = text
        save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data["days"][day], "token": token})


@app.post("/day/{day}/complete", response_class=HTMLResponse)
async def complete_day_goal(request: Request, day: str, token: str | None = Query(default=None)) -> HTMLResponse:
    """Move day goal to done."""
    verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(DATA_FILE))
    if data["days"][day]["goal"]:
        data["days"][day]["done"].append({"text": data["days"][day]["goal"]["text"]})
        data["days"][day]["goal"] = None
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data["days"][day], "token": token})
