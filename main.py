"""Goals tracker web app."""

import os

from dotenv import load_dotenv
from fastapi import Cookie, FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from goals import check_week_reset, get_supabase, load_goals, save_goals

load_dotenv()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
DAYS = ["mon", "tue", "wed", "thu", "fri"]
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_KEY"]


def get_user_id(access_token: str | None) -> str:
    """Verify token and return user ID, raise 401 if invalid."""
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        user = get_supabase().auth.get_user(access_token)
        return user.user.id
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> HTMLResponse:
    """Render login page."""
    return templates.TemplateResponse(request, "login.html", {"supabase_url": SUPABASE_URL, "supabase_anon_key": SUPABASE_KEY})


@app.get("/auth/callback", response_class=HTMLResponse)
async def auth_callback(request: Request) -> HTMLResponse:
    """Handle OAuth callback - renders page that processes the hash fragment."""
    return templates.TemplateResponse(request, "auth_callback.html", {"supabase_url": SUPABASE_URL, "supabase_anon_key": SUPABASE_KEY})


@app.get("/logout")
async def logout() -> RedirectResponse:
    """Clear auth cookie and redirect to login."""
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie("access_token")
    return response


@app.get("/", response_class=HTMLResponse)
async def index(request: Request, access_token: str | None = Cookie(default=None), context: str = Query(default="work"), week: int = Query(default=0)) -> HTMLResponse:
    """Render goals board."""
    if not access_token:
        return RedirectResponse(url="/login", status_code=302)
    try:
        user_id = get_user_id(access_token)
    except HTTPException:
        return RedirectResponse(url="/login", status_code=302)
    data = check_week_reset(load_goals(user_id))
    save_goals(user_id, data)
    history = data["history"][context]
    max_week = len(history)
    week = max(0, min(week, max_week))
    week_data = data[context] if week == 0 else history[week - 1]
    is_current = week == 0
    return templates.TemplateResponse(request, "index.html", {"data": week_data, "context": context, "week": week, "max_week": max_week, "is_current": is_current})


@app.post("/week/goal", response_class=HTMLResponse)
async def set_week_goal(request: Request, access_token: str | None = Cookie(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Set week goal text."""
    user_id = get_user_id(access_token)
    data = check_week_reset(load_goals(user_id))
    data[context]["week_goal"] = {"text": text}
    save_goals(user_id, data)
    return templates.TemplateResponse(request, "partials/week_goal.html", {"data": data[context], "context": context, "is_current": True})


@app.put("/week/goal", response_class=HTMLResponse)
async def edit_week_goal(request: Request, access_token: str | None = Cookie(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Update week goal text."""
    user_id = get_user_id(access_token)
    data = check_week_reset(load_goals(user_id))
    if data[context]["week_goal"]:
        data[context]["week_goal"]["text"] = text
        save_goals(user_id, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data[context], "context": context, "is_current": True})


@app.post("/week/complete", response_class=HTMLResponse)
async def complete_week_goal(request: Request, access_token: str | None = Cookie(default=None), context: str = Query(default="work")) -> HTMLResponse:
    """Move week goal to done."""
    user_id = get_user_id(access_token)
    data = check_week_reset(load_goals(user_id))
    if data[context]["week_goal"]:
        data[context]["week_done"] = {"text": data[context]["week_goal"]["text"]}
        data[context]["week_goal"] = None
    save_goals(user_id, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data[context], "context": context, "is_current": True})


@app.post("/day/{day}/goal", response_class=HTMLResponse)
async def set_day_goal(request: Request, day: str, access_token: str | None = Cookie(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Set day goal text."""
    user_id = get_user_id(access_token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(user_id))
    data[context]["days"][day]["goal"] = {"text": text}
    save_goals(user_id, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "context": context, "is_current": True})


@app.put("/day/{day}/goal", response_class=HTMLResponse)
async def edit_day_goal(request: Request, day: str, access_token: str | None = Cookie(default=None), context: str = Query(default="work"), text: str = Form(...)) -> HTMLResponse:
    """Update day goal text."""
    user_id = get_user_id(access_token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(user_id))
    if data[context]["days"][day]["goal"]:
        data[context]["days"][day]["goal"]["text"] = text
        save_goals(user_id, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "context": context, "is_current": True})


@app.post("/day/{day}/complete", response_class=HTMLResponse)
async def complete_day_goal(request: Request, day: str, access_token: str | None = Cookie(default=None), context: str = Query(default="work")) -> HTMLResponse:
    """Move day goal to done."""
    user_id = get_user_id(access_token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(user_id))
    if data[context]["days"][day]["goal"]:
        data[context]["days"][day]["done"].append({"text": data[context]["days"][day]["goal"]["text"]})
        data[context]["days"][day]["goal"] = None
    save_goals(user_id, data)
    return templates.TemplateResponse(request, "partials/day_column.html", {"day": day, "day_data": data[context]["days"][day], "context": context, "is_current": True})
