# Goals Tracker Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a weekly goal tracking web app with FastAPI + htmx.

**Architecture:** Single FastAPI app serving Jinja2 templates with htmx for interactivity. JSON file storage. Token-based auth. Lazy week reset on Monday.

**Tech Stack:** FastAPI, Jinja2, htmx, uvicorn, uv (package manager), ruff (linter), Just (command runner)

---

### Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `justfile`
- Create: `README.md`

**Step 1: Create pyproject.toml**

```toml
[project]
name = "goals"
version = "0.1.0"
description = "Weekly goal tracking web app"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn>=0.34.0",
    "jinja2>=3.1.0",
]

[tool.ruff]
line-length = 170

[tool.ruff.lint]
select = ["E", "F", "I"]
```

**Step 2: Create justfile**

```just
run:
    uv run uvicorn main:app --reload --port 8000

lint:
    uv run ruff check .

format:
    uv run ruff format .

test:
    uv run pytest -v
```

**Step 3: Create README.md**

```markdown
# Goals

Weekly goal tracking web app.

## Setup

```bash
uv sync
just run
```

Access: `http://localhost:8000/?token=ok`
```

**Step 4: Initialize virtual environment**

Run: `uv sync`
Expected: Dependencies installed, `.venv` created

**Step 5: Commit**

```bash
git add pyproject.toml justfile README.md
git commit -m "feat: project setup with uv, just, fastapi"
```

---

### Task 2: Goals Data Module

**Files:**
- Create: `goals.py`
- Create: `goals_test.py`

**Step 1: Write failing test for load_goals**

```python
"""Tests for goals data module."""
import json
from pathlib import Path
from goals import load_goals, save_goals, get_empty_week, check_week_reset

def test_load_goals_creates_empty_when_missing(tmp_path: Path) -> None:
    """Load creates empty week data when file missing."""
    data_file = tmp_path / "data.json"
    result = load_goals(data_file)
    assert result["week_goal"] is None
    assert "mon" in result["days"]
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest goals_test.py::test_load_goals_creates_empty_when_missing -v`
Expected: FAIL with "No module named 'goals'"

**Step 3: Write minimal implementation for load_goals**

```python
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
        "week_done": [],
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
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest goals_test.py::test_load_goals_creates_empty_when_missing -v`
Expected: PASS

**Step 5: Write test for save and reload**

```python
def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    """Save and load preserves data including Unicode."""
    data_file = tmp_path / "data.json"
    data = get_empty_week()
    data["week_goal"] = {"text": "Зробити фічу", "completed": False}
    save_goals(data_file, data)
    loaded = load_goals(data_file)
    assert loaded["week_goal"]["text"] == "Зробити фічу"
```

**Step 6: Run test to verify it passes**

Run: `uv run pytest goals_test.py::test_save_and_load_roundtrip -v`
Expected: PASS

**Step 7: Write test for week reset**

```python
def test_check_week_reset_clears_old_data() -> None:
    """Week reset clears data when week_start is in the past."""
    old_data = get_empty_week()
    old_data["week_start"] = "2020-01-06"
    old_data["week_goal"] = {"text": "Old goal", "completed": False}
    result = check_week_reset(old_data)
    assert result["week_goal"] is None
    assert result["week_start"] > "2020-01-06"
```

**Step 8: Run test to verify it passes**

Run: `uv run pytest goals_test.py::test_check_week_reset_clears_old_data -v`
Expected: PASS

**Step 9: Commit**

```bash
git add goals.py goals_test.py
git commit -m "feat: goals data module with JSON persistence"
```

---

### Task 3: FastAPI App with Auth

**Files:**
- Create: `main.py`
- Create: `main_test.py`

**Step 1: Write failing test for auth**

```python
"""Tests for FastAPI app."""
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_no_token_returns_401() -> None:
    """Request without token returns 401."""
    response = client.get("/")
    assert response.status_code == 401

def test_wrong_token_returns_401() -> None:
    """Request with wrong token returns 401."""
    response = client.get("/?token=wrong")
    assert response.status_code == 401

def test_valid_token_returns_200() -> None:
    """Request with valid token returns 200."""
    response = client.get("/?token=ok")
    assert response.status_code == 200
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest main_test.py::test_no_token_returns_401 -v`
Expected: FAIL with "No module named 'main'"

**Step 3: Write minimal FastAPI app with auth**

```python
"""Goals tracker web app."""
from pathlib import Path
from fastapi import FastAPI, Request, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from goals import load_goals, save_goals, check_week_reset

app = FastAPI()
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
```

**Step 4: Create minimal template**

Create `templates/index.html`:

```html
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Goals</title>
    <script src="https://unpkg.com/htmx.org@2.0.4"></script>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="board">Goals board</div>
</body>
</html>
```

Create `static/style.css`:

```css
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: system-ui, sans-serif; background: #f5f5f5; padding: 1rem; }
```

**Step 5: Run tests to verify they pass**

Run: `uv run pytest main_test.py -v`
Expected: All 3 tests PASS

**Step 6: Commit**

```bash
mkdir -p templates static
git add main.py main_test.py templates/index.html static/style.css
git commit -m "feat: fastapi app with token auth"
```

---

### Task 4: Week Goal UI

**Files:**
- Modify: `templates/index.html`
- Modify: `main.py`
- Modify: `static/style.css`

**Step 1: Write test for setting week goal**

Add to `main_test.py`:

```python
def test_set_week_goal() -> None:
    """POST to /week/goal sets the week goal."""
    response = client.post("/week/goal?token=ok", data={"text": "Test goal"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Test goal" in response.text
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest main_test.py::test_set_week_goal -v`
Expected: FAIL with 404

**Step 3: Add week goal route**

Add to `main.py`:

```python
from fastapi import Form

@app.post("/week/goal", response_class=HTMLResponse)
async def set_week_goal(request: Request, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Set week goal text."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    data["week_goal"] = {"text": text, "completed": False}
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/week_goal.html", {"data": data, "token": token})
```

**Step 4: Write test for completing week goal**

Add to `main_test.py`:

```python
def test_complete_week_goal() -> None:
    """POST to /week/complete moves goal to week_done."""
    client.post("/week/goal?token=ok", data={"text": "Complete me"})
    response = client.post("/week/complete?token=ok")
    assert response.status_code == 200
```

**Step 5: Add week complete route**

Add to `main.py`:

```python
@app.post("/week/complete", response_class=HTMLResponse)
async def complete_week_goal(request: Request, token: str | None = Query(default=None)) -> HTMLResponse:
    """Move week goal to done."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    if data["week_goal"]:
        data["week_done"].append({"text": data["week_goal"]["text"]})
        data["week_goal"] = None
    save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data, "token": token})
```

**Step 6: Run tests to verify they pass**

Run: `uv run pytest main_test.py -v`
Expected: All tests PASS

**Step 7: Commit**

```bash
git add main.py main_test.py
git commit -m "feat: week goal routes"
```

---

### Task 5: Day Goal Routes

**Files:**
- Modify: `main.py`
- Modify: `main_test.py`

**Step 1: Write test for setting day goal**

Add to `main_test.py`:

```python
def test_set_day_goal() -> None:
    """POST to /day/{day}/goal sets the day goal."""
    response = client.post("/day/mon/goal?token=ok", data={"text": "Monday task"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Monday task" in response.text

def test_complete_day_goal() -> None:
    """POST to /day/{day}/complete moves goal to day's done."""
    client.post("/day/tue/goal?token=ok", data={"text": "Tuesday task"})
    response = client.post("/day/tue/complete?token=ok")
    assert response.status_code == 200
```

**Step 2: Run tests to verify they fail**

Run: `uv run pytest main_test.py::test_set_day_goal -v`
Expected: FAIL with 404

**Step 3: Add day goal routes**

Add to `main.py`:

```python
DAYS = ["mon", "tue", "wed", "thu", "fri"]

@app.post("/day/{day}/goal", response_class=HTMLResponse)
async def set_day_goal(request: Request, day: str, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Set day goal text."""
    verify_token(token)
    if day not in DAYS:
        raise HTTPException(status_code=400, detail="Invalid day")
    data = check_week_reset(load_goals(DATA_FILE))
    data["days"][day]["goal"] = {"text": text, "completed": False}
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
```

**Step 4: Run tests to verify they pass**

Run: `uv run pytest main_test.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add main.py main_test.py
git commit -m "feat: day goal routes"
```

---

### Task 6: Templates & Styling

**Files:**
- Modify: `templates/index.html`
- Create: `templates/partials/week_goal.html`
- Create: `templates/partials/week_section.html`
- Create: `templates/partials/day_column.html`
- Modify: `static/style.css`
- Modify: `main.py`

**Step 1: Update main.py to mount static files**

Add after `app = FastAPI()`:

```python
app.mount("/static", StaticFiles(directory="static"), name="static")
```

**Step 2: Create full index.html template**

```html
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Goals</title>
    <script src="https://unpkg.com/htmx.org@2.0.4"></script>
    <link rel="stylesheet" href="/static/style.css">
</head>
<body>
    <div class="board">
        <div id="week-section">
            {% include "partials/week_section.html" %}
        </div>
        <div class="days">
            {% for day in ["mon", "tue", "wed", "thu", "fri"] %}
            <div id="day-{{ day }}" class="day-column">
                {% with day_data=data.days[day] %}
                {% include "partials/day_column.html" %}
                {% endwith %}
            </div>
            {% endfor %}
        </div>
    </div>
</body>
</html>
```

**Step 3: Create week_section.html partial**

Create `templates/partials/week_section.html`:

```html
<div class="week-goal">
    <div class="section-label">Week</div>
    {% if data.week_goal %}
    <div class="goal-card">
        <span>{{ data.week_goal.text }}</span>
        <button hx-post="/week/complete?token={{ token }}" hx-target="#week-section" hx-swap="innerHTML">✓</button>
    </div>
    {% else %}
    <form hx-post="/week/goal?token={{ token }}" hx-target="#week-section" hx-swap="innerHTML">
        <input type="text" name="text" placeholder="Week goal..." required>
    </form>
    {% endif %}
</div>
<div class="week-done">
    {% for goal in data.week_done %}
    <div class="goal-card done">{{ goal.text }}</div>
    {% endfor %}
</div>
```

**Step 4: Create week_goal.html partial**

Create `templates/partials/week_goal.html`:

```html
{% include "partials/week_section.html" %}
```

**Step 5: Create day_column.html partial**

Create `templates/partials/day_column.html`:

```html
<div class="day-header">{{ day[:3].title() }}</div>
<div class="day-active">
    {% if day_data.goal %}
    <div class="goal-card">
        <span>{{ day_data.goal.text }}</span>
        <button hx-post="/day/{{ day }}/complete?token={{ token }}" hx-target="#day-{{ day }}" hx-swap="innerHTML">✓</button>
    </div>
    {% else %}
    <form hx-post="/day/{{ day }}/goal?token={{ token }}" hx-target="#day-{{ day }}" hx-swap="innerHTML">
        <input type="text" name="text" placeholder="Goal..." required>
    </form>
    {% endif %}
</div>
<div class="day-done">
    {% for goal in day_data.done %}
    <div class="goal-card done">{{ goal.text }}</div>
    {% endfor %}
</div>
```

**Step 6: Create full CSS**

```css
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: system-ui, sans-serif; background: #f5f5f5; padding: 1rem; min-height: 100vh; }
.board { max-width: 900px; margin: 0 auto; }
.week-goal { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 1rem; margin-bottom: 0.5rem; }
.week-done { min-height: 2rem; margin-bottom: 1rem; display: flex; flex-wrap: wrap; gap: 0.5rem; }
.section-label { font-size: 0.75rem; color: #888; text-transform: uppercase; margin-bottom: 0.5rem; }
.days { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0.5rem; margin-bottom: 1rem; }
.day-column { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 0.75rem; min-height: 200px; display: flex; flex-direction: column; }
.day-header { font-weight: 600; text-align: center; padding-bottom: 0.5rem; border-bottom: 1px solid #eee; margin-bottom: 0.5rem; }
.day-active { flex: 1; }
.day-done { margin-top: auto; padding-top: 0.5rem; border-top: 1px solid #eee; min-height: 2rem; }
.goal-card { background: #fff; border: 1px solid #ddd; border-radius: 4px; padding: 0.5rem; display: flex; justify-content: space-between; align-items: center; gap: 0.5rem; }
.goal-card.done { background: #e8e8e8; color: #888; border: none; font-size: 0.875rem; }
.goal-card button { background: #4caf50; color: #fff; border: none; border-radius: 4px; padding: 0.25rem 0.5rem; cursor: pointer; }
.goal-card button:hover { background: #45a049; }
form input { width: 100%; padding: 0.5rem; border: 1px solid #ddd; border-radius: 4px; }
form input:focus { outline: none; border-color: #4caf50; }
@media (max-width: 600px) { .days { grid-template-columns: 1fr; } }
```

**Step 7: Create partials directory and files**

Run: `mkdir -p templates/partials`

**Step 8: Run the app and verify visually**

Run: `just run`
Open: `http://localhost:8000/?token=ok`
Expected: Board renders with week goal area and 5 day columns

**Step 9: Run all tests**

Run: `uv run pytest -v`
Expected: All tests PASS

**Step 10: Commit**

```bash
git add templates/ static/style.css main.py
git commit -m "feat: complete UI with htmx templates"
```

---

### Task 7: Final Polish

**Files:**
- Modify: `README.md`
- Modify: `justfile`

**Step 1: Update README**

```markdown
# Goals

Weekly goal tracking web app.

## Features

- One week goal + five daily goals (Mon-Fri)
- Completed goals move to done area (greyed out)
- Auto-resets each Monday
- Simple token auth

## Setup

```bash
uv sync
just run
```

Access: `http://localhost:8000/?token=ok`

## Commands

- `just run` - Start dev server
- `just lint` - Run ruff linter
- `just format` - Format code
- `just test` - Run tests
```

**Step 2: Add pytest to dev dependencies**

Update `pyproject.toml`:

```toml
[project]
name = "goals"
version = "0.1.0"
description = "Weekly goal tracking web app"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn>=0.34.0",
    "jinja2>=3.1.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "httpx>=0.28.0",
]

[tool.ruff]
line-length = 170

[tool.ruff.lint]
select = ["E", "F", "I"]
```

**Step 3: Sync and run tests**

Run: `uv sync`
Run: `just test`
Expected: All tests PASS

**Step 4: Run linter and format**

Run: `just lint && just format`
Expected: No errors

**Step 5: Final commit**

```bash
git add README.md pyproject.toml justfile
git commit -m "docs: update readme, add dev dependencies"
```

---

## Summary

7 tasks total:
1. Project setup (pyproject.toml, justfile, README)
2. Goals data module (goals.py with tests)
3. FastAPI app with auth (main.py with tests)
4. Week goal routes
5. Day goal routes
6. Templates & styling (htmx + CSS)
7. Final polish (docs, dependencies)
