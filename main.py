"""Goals tracker web app."""
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from goals import check_week_reset, load_goals, save_goals

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")
DATA_FILE = Path("data.json")
TOKEN = "ok"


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
