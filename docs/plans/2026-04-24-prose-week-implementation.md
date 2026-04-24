# Prose Week Redesign — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the two-context tabbed Work/Personal board with a single editorial bulletin where each day is a paragraph; work/personal distinction carried by inline italic, done by inline strike-through.

**Architecture:** FastAPI + Jinja2 + HTMX-style partials (unchanged). Data model collapses from `{work, personal, history.{work,personal}}` to `{week_goal, days, history}` — one blob per week, strings per day with `*italic*` and `~~strike~~` markdown tokens. Six mutation endpoints collapse to two PUTs. Server-side rendering of tokens to `<em>`/`<s>`. Server-side day classification (past/today/future) for time-aware CSS.

**Tech Stack:** Python 3.12, FastAPI, Jinja2, htmx, Upstash Redis REST, pytest, ruff, uv, freezegun (new dev dep).

**Reference spec:** `docs/plans/2026-04-24-prose-week-redesign.md`

**Branch assumption:** Work happens on a feature branch (e.g. `prose-week`), not `main`. `main` is unaffected until the cutover task.

---

## Task 1: Renderer function

**Files:**
- Modify: `goals.py` (add `render` function at module scope)
- Modify: `goals_test.py` (add 9 tests)

- [ ] **Step 1: Add the first failing test**

Add to `goals_test.py` at the bottom of the file:

```python
from goals import render


def test_renderer_empty_string():
    """Empty string renders to empty string."""
    assert render("") == ""
```

- [ ] **Step 2: Run it to verify ImportError**

Run: `uv run pytest goals_test.py::test_renderer_empty_string -v`
Expected: FAIL — `ImportError: cannot import name 'render' from 'goals'`

- [ ] **Step 3: Add minimal render in `goals.py`**

Add at module scope in `goals.py` (after the imports, before `DAYS`):

```python
import html
import re


def render(text: str) -> str:
    """Render raw prose with markdown tokens to safe HTML."""
    return html.escape(text, quote=True)
```

- [ ] **Step 4: Verify the first test passes**

Run: `uv run pytest goals_test.py::test_renderer_empty_string -v`
Expected: PASS

- [ ] **Step 5: Add remaining renderer tests**

Append to `goals_test.py`:

```python
def test_renderer_plain_text_unchanged():
    """Plain text passes through unchanged."""
    assert render("hello world") == "hello world"


def test_renderer_italic_token():
    """Single-asterisk wrap renders as em."""
    assert render("*hello*") == "<em>hello</em>"


def test_renderer_strike_token():
    """Double-tilde wrap renders as s."""
    assert render("~~hello~~") == "<s>hello</s>"


def test_renderer_nested_strike_wraps_italic():
    """Strike outer, italic inner renders nested."""
    assert render("~~*hello*~~") == "<s><em>hello</em></s>"


def test_renderer_nested_italic_wraps_strike():
    """Italic outer, strike inner renders nested."""
    assert render("*~~hello~~*") == "<em><s>hello</s></em>"


def test_renderer_unclosed_italic_renders_literal():
    """Unclosed asterisk renders as literal text."""
    assert render("*unclosed") == "*unclosed"


def test_renderer_unclosed_strike_renders_literal():
    """Unclosed tilde pair renders as literal text."""
    assert render("~~also unclosed") == "~~also unclosed"


def test_renderer_escapes_html():
    """HTML characters are escaped before token rendering."""
    assert render("<script>alert('xss')</script>") == "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;"


def test_renderer_ignores_other_markdown():
    """Headers, backticks, links render as literal text."""
    assert render("# not a header") == "# not a header"
    assert render("`code`") == "`code`"
    assert render("[link](url)") == "[link](url)"
```

- [ ] **Step 6: Run all renderer tests — expect failures**

Run: `uv run pytest goals_test.py -k renderer -v`
Expected: 8 failures (everything except `test_renderer_empty_string` and `test_renderer_plain_text_unchanged` — those pass because plain escape is identity for their inputs).

- [ ] **Step 7: Implement the full renderer**

Replace the `render` function in `goals.py`:

```python
def render(text: str) -> str:
    """Render raw prose with markdown tokens (`*italic*`, `~~strike~~`) to safe HTML.

    Escapes HTML first, then applies strike and italic regex in that order.
    Only these two tokens are recognized. All other characters render literal.
    Unclosed tokens remain as literal text.
    """
    escaped = html.escape(text, quote=True)
    with_strike = re.sub(r"~~([^\n]+?)~~", r"<s>\1</s>", escaped)
    with_italic = re.sub(r"\*([^*\n]+?)\*", r"<em>\1</em>", with_strike)
    return with_italic
```

- [ ] **Step 8: Run all renderer tests — expect pass**

Run: `uv run pytest goals_test.py -k renderer -v`
Expected: 9 passed.

- [ ] **Step 9: Commit**

```bash
git add goals.py goals_test.py
git commit -m "feat(goals): add prose renderer with italic and strike tokens

Pure function, HTML-escape first, then regex-replace ~~strike~~ and *italic*.
Other markdown (headers, backticks, links) renders literal. Nested tokens
supported both directions."
```

---

## Task 2: Day classifier + freezegun dev dep

**Files:**
- Modify: `pyproject.toml` (add freezegun to dev deps)
- Modify: `goals.py` (add `classify_day`)
- Modify: `goals_test.py` (add 5 classifier tests)

- [ ] **Step 1: Add freezegun to dev deps**

Run: `uv add --dev freezegun`
Expected: `freezegun` added under `[dependency-groups]` dev section of `pyproject.toml`; `uv.lock` updated.

- [ ] **Step 2: Add first classifier test (failing)**

Append to `goals_test.py`:

```python
from datetime import date

from goals import DAYS, classify_day


def test_classify_today():
    """The weekday matching today is classified as 'today'."""
    wed = date(2026, 4, 22)  # Wednesday
    assert classify_day("wed", wed) == "today"
```

- [ ] **Step 3: Run to verify ImportError**

Run: `uv run pytest goals_test.py::test_classify_today -v`
Expected: FAIL — `ImportError: cannot import name 'classify_day' from 'goals'`

- [ ] **Step 4: Implement `classify_day`**

Add to `goals.py` (after `DAYS = [...]`):

```python
def classify_day(day: str, today: date, is_archived: bool = False) -> str:
    """Return 'past', 'today', or 'future' for a weekday slug relative to today.

    Archived weeks render all days as 'past'. Weekends (Sat/Sun) render all
    five weekdays as 'past' — no 'today' marker on a weekend.
    """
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
```

- [ ] **Step 5: Verify first test passes**

Run: `uv run pytest goals_test.py::test_classify_today -v`
Expected: PASS

- [ ] **Step 6: Add remaining classifier tests**

Append to `goals_test.py`:

```python
def test_classify_past_days():
    """Weekdays before today's index are 'past'."""
    wed = date(2026, 4, 22)
    assert classify_day("mon", wed) == "past"
    assert classify_day("tue", wed) == "past"


def test_classify_future_days():
    """Weekdays after today's index are 'future'."""
    wed = date(2026, 4, 22)
    assert classify_day("thu", wed) == "future"
    assert classify_day("fri", wed) == "future"


def test_classify_weekend_all_past():
    """Sat/Sun: all five weekdays render as 'past'."""
    sat = date(2026, 4, 25)
    sun = date(2026, 4, 26)
    for d in DAYS:
        assert classify_day(d, sat) == "past"
        assert classify_day(d, sun) == "past"


def test_classify_archived_week_all_past():
    """Archived weeks render all days as 'past' regardless of today."""
    wed = date(2026, 4, 22)
    for d in DAYS:
        assert classify_day(d, wed, is_archived=True) == "past"
```

- [ ] **Step 7: Run all classifier tests**

Run: `uv run pytest goals_test.py -k classify -v`
Expected: 5 passed.

- [ ] **Step 8: Commit**

```bash
git add pyproject.toml uv.lock goals.py goals_test.py
git commit -m "feat(goals): add day classifier for past/today/future rendering

Classifies a weekday slug relative to today's date. Weekend collapses all
days to past. Archived week views force all days to past. freezegun added
as dev dep (intended for future date-sensitive tests)."
```

---

## Task 3: Data model rewrite + routes rewrite (atomic)

This task is deliberately large because the data model change breaks existing routes. Treat it as one atomic commit.

**Files:**
- Modify: `goals.py` (rewrite `get_empty_week`, `get_empty_data`, `has_content`, `check_week_reset`)
- Modify: `goals_test.py` (replace old reset tests with new-shape versions)
- Modify: `main.py` (rewrite endpoints, remove context param)
- Modify: `main_test.py` (rewrite route tests)

- [ ] **Step 1: Rewrite the model helpers in `goals.py`**

Replace the existing `get_empty_week`, `get_empty_data`, `has_content`, `load_goals`, `save_goals`, and `check_week_reset` with:

```python
def get_empty_week() -> dict[str, Any]:
    """Return an empty week blob (no history field — that lives at top level)."""
    return {
        "week_start": get_current_monday(),
        "week_goal": "",
        "days": {d: "" for d in DAYS},
    }


def get_empty_data() -> dict[str, Any]:
    """Return an empty top-level blob: one week + a flat history list."""
    return {**get_empty_week(), "history": []}


def load_goals() -> dict[str, Any]:
    """Load goals blob from Upstash. Returns empty blob if missing."""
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
    """Rotate the current week into history if its week_start predates this Monday.

    Mutates `data` and returns it. Empty weeks are dropped without archival.
    """
    current_monday = get_current_monday()
    if data["week_start"] < current_monday:
        current_week = {
            "week_start": data["week_start"],
            "week_goal": data["week_goal"],
            "days": data["days"],
        }
        if has_content(current_week):
            data["history"].insert(0, current_week)
        empty = get_empty_week()
        data["week_start"] = empty["week_start"]
        data["week_goal"] = empty["week_goal"]
        data["days"] = empty["days"]
    return data
```

- [ ] **Step 2: Replace the old reset tests in `goals_test.py`**

Find and DELETE the existing tests named:
- `test_load_goals_creates_empty_when_missing`
- `test_load_goals_parses_stored_json`
- `test_save_goals_posts_json_body`
- `test_check_week_reset_archives_old_data`
- `test_check_week_reset_skips_empty_weeks`
- `test_has_content_detects_week_goal`
- `test_has_content_detects_day_done`
- `test_has_content_empty_week`

Add these replacements (keep the existing imports at top of the file, add `get_empty_data` and `check_week_reset` to them if not already imported):

```python
def test_load_goals_returns_empty_when_missing(monkeypatch):
    """Missing Redis key yields a canonical empty blob."""
    monkeypatch.setattr("goals._request", lambda *a, **k: None)
    data = load_goals()
    assert data["week_goal"] == ""
    assert data["history"] == []
    assert all(data["days"][d] == "" for d in DAYS)


def test_load_goals_parses_stored_json(monkeypatch):
    """Stored JSON string is parsed into a dict."""
    stored = {"week_start": "2026-04-20", "week_goal": "ship",
              "days": {d: "" for d in DAYS}, "history": []}
    monkeypatch.setattr("goals._request", lambda *a, **k: json.dumps(stored))
    data = load_goals()
    assert data["week_goal"] == "ship"


def test_save_goals_posts_json_body(monkeypatch):
    """save_goals sends the blob as a JSON-encoded POST body."""
    captured = {}

    def fake_request(*path, body=None):
        captured["body"] = body
        return "OK"

    monkeypatch.setattr("goals._request", fake_request)
    save_goals({"week_start": "2026-04-20", "week_goal": "x",
                "days": {d: "" for d in DAYS}, "history": []})
    assert json.loads(captured["body"])["week_goal"] == "x"


def test_has_content_detects_week_goal():
    """A non-empty week_goal counts as content."""
    week = {"week_start": "2026-04-20", "week_goal": "ship",
            "days": {d: "" for d in DAYS}}
    assert has_content(week) is True


def test_has_content_detects_day_prose():
    """Non-empty prose on any day counts as content."""
    week = {"week_start": "2026-04-20", "week_goal": "",
            "days": {**{d: "" for d in DAYS}, "wed": "something"}}
    assert has_content(week) is True


def test_has_content_empty_week():
    """A truly empty week reports no content."""
    week = {"week_start": "2026-04-20", "week_goal": "",
            "days": {d: "" for d in DAYS}}
    assert has_content(week) is False


def test_check_week_reset_archives_old_week(monkeypatch):
    """A stale current week rotates into history; current is replaced by empty."""
    monkeypatch.setattr("goals.get_current_monday", lambda: "2026-04-20")
    data = {"week_start": "2026-04-13", "week_goal": "last",
            "days": {**{d: "" for d in DAYS}, "mon": "mon prose"},
            "history": []}
    reset = check_week_reset(data)
    assert len(reset["history"]) == 1
    assert reset["history"][0]["week_start"] == "2026-04-13"
    assert reset["history"][0]["week_goal"] == "last"
    assert reset["week_start"] == "2026-04-20"
    assert reset["week_goal"] == ""
    assert all(reset["days"][d] == "" for d in DAYS)


def test_check_week_reset_skips_empty_weeks(monkeypatch):
    """An empty stale week is not archived — just replaced."""
    monkeypatch.setattr("goals.get_current_monday", lambda: "2026-04-20")
    data = {"week_start": "2026-04-13", "week_goal": "",
            "days": {d: "" for d in DAYS}, "history": []}
    reset = check_week_reset(data)
    assert reset["history"] == []
    assert reset["week_start"] == "2026-04-20"


def test_check_week_reset_preserves_current_week(monkeypatch):
    """A current-week blob is returned unchanged."""
    monkeypatch.setattr("goals.get_current_monday", lambda: "2026-04-20")
    data = {"week_start": "2026-04-20", "week_goal": "in progress",
            "days": {d: "" for d in DAYS}, "history": []}
    reset = check_week_reset(data)
    assert reset["week_goal"] == "in progress"
    assert reset["history"] == []
```

Ensure the imports at the top of `goals_test.py` include `json`, `classify_day`, `render`, `DAYS`, `load_goals`, `save_goals`, `check_week_reset`, `has_content`, `get_empty_data`:

```python
import json
from datetime import date

from goals import (
    DAYS,
    check_week_reset,
    classify_day,
    get_empty_data,
    has_content,
    load_goals,
    render,
    save_goals,
)
```

- [ ] **Step 3: Run the goals test suite — expect failures only in main_test.py tests**

Run: `uv run pytest goals_test.py -v`
Expected: goals_test.py all green. (The route tests in main_test.py will fail at this point — that's intentional and fixed next.)

- [ ] **Step 4: Rewrite `main.py`**

Replace the entire contents of `main.py` with:

```python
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
```

- [ ] **Step 5: Rewrite `main_test.py`**

Replace the entire contents of `main_test.py` with:

```python
"""Tests for FastAPI app — prose bulletin routes."""

import base64
import json
import os
from unittest.mock import MagicMock, patch

os.environ["BASIC_USER"] = "test"
os.environ["BASIC_PASS"] = "secret"
os.environ.setdefault("UPSTASH_REDIS_REST_URL", "https://example.upstash.io")
os.environ.setdefault("UPSTASH_REDIS_REST_TOKEN", "test-token")

from fastapi.testclient import TestClient  # noqa: E402

from goals import DAYS, get_empty_data  # noqa: E402
from main import app  # noqa: E402

client = TestClient(app)
AUTH = {"Authorization": "Basic " + base64.b64encode(b"test:secret").decode()}


def _mock_pair(stored: dict | None = None) -> tuple[MagicMock, MagicMock]:
    """Build httpx.get/httpx.post mocks for the Upstash REST calls."""
    get_mock = MagicMock()
    get_mock.return_value.json.return_value = {"result": json.dumps(stored) if stored else None}
    get_mock.return_value.raise_for_status = MagicMock()
    post_mock = MagicMock()
    post_mock.return_value.json.return_value = {"result": "OK"}
    post_mock.return_value.raise_for_status = MagicMock()
    return get_mock, post_mock


def test_no_auth_returns_401() -> None:
    """Request without auth returns 401."""
    response = client.get("/")
    assert response.status_code == 401


def test_wrong_password_returns_401() -> None:
    """Request with wrong password returns 401."""
    bad = {"Authorization": "Basic " + base64.b64encode(b"test:wrong").decode()}
    response = client.get("/", headers=bad)
    assert response.status_code == 401


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_valid_auth_returns_200(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """Request with valid Basic Auth returns 200."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.get("/", headers=AUTH)
    assert response.status_code == 200


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_put_week_goal_saves_prose(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """PUT /week/goal stores the prose and returns the rendered partial."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.put("/week/goal", data={"text": "Ship v2, *finish shelf*"}, headers=AUTH)
    assert response.status_code == 200
    assert "<em>finish shelf</em>" in response.text


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_put_day_saves_prose(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """PUT /day/{day} stores prose and returns the rendered day partial."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.put("/day/mon", data={"text": "~~done~~ and *personal*"}, headers=AUTH)
    assert response.status_code == 200
    assert "<s>done</s>" in response.text
    assert "<em>personal</em>" in response.text


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_put_day_invalid_slug_returns_400(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """PUT /day/xyz for a bad slug returns 400."""
    g, p = _mock_pair()
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.put("/day/xyz", data={"text": "x"}, headers=AUTH)
    assert response.status_code == 400


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_index_renders_rendered_days(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """Index response contains rendered tokens for stored prose."""
    stored = get_empty_data()
    stored["days"]["mon"] = "*italic* and ~~done~~"
    g, p = _mock_pair(stored=stored)
    get_mock.side_effect = g
    post_mock.side_effect = p
    response = client.get("/", headers=AUTH)
    assert response.status_code == 200
    assert "<em>italic</em>" in response.text
    assert "<s>done</s>" in response.text


@patch("goals.httpx.post")
@patch("goals.httpx.get")
def test_pr_public_no_auth(get_mock: MagicMock, post_mock: MagicMock) -> None:
    """GET /pr is public — no auth required."""
    response = client.get("/pr")
    assert response.status_code == 200
```

- [ ] **Step 6: Run the full test suite**

Run: `uv run pytest -v`
Expected: all goals_test.py + main_test.py tests pass. (Note: `test_index_renders_rendered_days` and `test_pr_public_no_auth` depend on templates that are updated in Task 4 — they will FAIL until Task 4 is complete. Mark these as expected-fail for now OR defer running them until Task 4. Route-shape tests above them should all pass.)

If `test_index_renders_rendered_days` / `test_pr_public_no_auth` fail with `TemplateNotFound` or `UndefinedError`, that's expected — Task 4 fixes templates. Proceed to Task 4.

- [ ] **Step 7: Commit**

```bash
git add goals.py goals_test.py main.py main_test.py
git commit -m "refactor: collapse data model to single-week prose blob

- Top-level shape is now { week_start, week_goal, days, history }.
- days[d] is a string (raw markdown); no more goal/done per day.
- history is flat (no work/personal split).
- Six mutation endpoints collapse to PUT /week/goal and PUT /day/{day}.
- Context param removed everywhere.
- Templates untouched in this commit — index + put partials broken until next."
```

---

## Task 4: Templates — index + partials

**Files:**
- Create: `templates/partials/weekline.html`
- Create: `templates/partials/day.html`
- Rewrite: `templates/index.html`
- Delete: `templates/partials/day_column.html`, `templates/partials/week_goal.html`, `templates/partials/week_section.html`, `templates/partials/week_done.html`

- [ ] **Step 1: Create `templates/partials/weekline.html`**

Write new file at `templates/partials/weekline.html`:

```html
{% if is_current %}
<div class="weekline" data-region="week-goal" data-raw="{{ week_goal_raw|e }}" hx-put="/week/goal" hx-swap="outerHTML" hx-trigger="save">
  {% if week_goal_rendered %}{{ week_goal_rendered|safe }}{% else %}<span class="placeholder">—</span>{% endif %}
</div>
{% else %}
<div class="weekline weekline--archived">
  {% if week_goal_rendered %}{{ week_goal_rendered|safe }}{% else %}<span class="placeholder">—</span>{% endif %}
</div>
{% endif %}
```

- [ ] **Step 2: Create `templates/partials/day.html`**

Write new file at `templates/partials/day.html`:

```html
{% set state = day_states[day] %}
{% if is_current %}
<div class="day day--{{ state }}" data-day="{{ day }}" data-region="day" data-raw="{{ raw_days[day]|e }}" hx-put="/day/{{ day }}" hx-swap="outerHTML" hx-trigger="save">
  <span class="day-name">{{ day|capitalize }}.</span>
  {% if rendered_days[day] %}{{ rendered_days[day]|safe }}{% else %}<span class="placeholder">—</span>{% endif %}
</div>
{% else %}
<div class="day day--past day--archived">
  <span class="day-name">{{ day|capitalize }}.</span>
  {% if rendered_days[day] %}{{ rendered_days[day]|safe }}{% else %}<span class="placeholder">—</span>{% endif %}
</div>
{% endif %}
```

- [ ] **Step 3: Rewrite `templates/index.html`**

Replace the entire contents of `templates/index.html` with:

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Goals — Week {{ dateline.week_number }}</title>
<link rel="stylesheet" href="/static/style.css?v={{ v }}">
<script src="https://unpkg.com/htmx.org@1.9.12" defer></script>
<script src="/static/app.js?v={{ v }}" defer></script>
</head>
<body>
<main class="bulletin">
  <div class="dateline">WEEK {{ dateline.week_number }} &middot; {{ dateline.date_long }}{% if not is_current %} &middot; ARCHIVED{% endif %}</div>

  {% include "partials/weekline.html" %}

  {% for day in ["mon", "tue", "wed", "thu", "fri"] %}
    {% include "partials/day.html" %}
  {% endfor %}

  <nav class="weeknav">
    {% if week < max_week %}<a href="/?week={{ week + 1 }}" rel="prev">&lt;</a>{% else %}<span class="disabled">&lt;</span>{% endif %}
    <span class="weeknav-label">{% if is_current %}this week{% else %}{{ week }} week{{ 's' if week > 1 else '' }} back{% endif %}</span>
    {% if week > 0 %}<a href="/?week={{ week - 1 }}" rel="next">&gt;</a>{% else %}<span class="disabled">&gt;</span>{% endif %}
  </nav>
</main>
</body>
</html>
```

- [ ] **Step 4: Delete superseded partials**

Run:

```bash
rm templates/partials/day_column.html templates/partials/week_goal.html templates/partials/week_section.html templates/partials/week_done.html
```

- [ ] **Step 5: Run the full test suite**

Run: `uv run pytest -v`
Expected: all tests pass (including the two that were held back in Task 3).

- [ ] **Step 6: Commit**

```bash
git add templates/ && git add -u templates/
git commit -m "feat(templates): prose bulletin layout, one partial per editable region

- index.html: bulletin shell with dateline, weekline, five day partials, week nav.
- partials/weekline.html: week-goal region, editable when current.
- partials/day.html: day paragraph with past/today/future state class.
- Removed: day_column, week_goal, week_section, week_done partials."
```

---

## Task 5: Stylesheet — prose typography + time-awareness

**Files:**
- Rewrite: `static/style.css`

- [ ] **Step 1: Replace `static/style.css` in full**

Replace the entire contents of `static/style.css` with:

```css
:root {
  --paper: oklch(98% 0.006 80);
  --paper-sunk: oklch(96% 0.008 80);
  --ink: oklch(22% 0.015 80);
  --ink-muted: oklch(48% 0.012 80);
  --ink-faint: oklch(72% 0.008 80);
  --rule: oklch(88% 0.008 80);
  --accent: oklch(42% 0.12 25);
}

* { box-sizing: border-box; }

html, body {
  margin: 0;
  padding: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: "Fraunces", "Source Serif 4", Georgia, serif;
  font-variation-settings: "opsz" 18;
  line-height: 1.65;
}

.bulletin {
  max-width: 640px;
  margin: 0 auto;
  padding: 3.5rem 1.5rem 6rem;
}

.dateline {
  font-family: ui-monospace, "SF Mono", Menlo, Consolas, monospace;
  font-size: 11px;
  color: var(--ink-muted);
  letter-spacing: 0.14em;
  text-transform: uppercase;
  margin-bottom: 2rem;
}

.weekline {
  font-size: clamp(1.375rem, 1.1rem + 1.2vw, 1.75rem);
  line-height: 1.35;
  font-weight: 400;
  margin-bottom: 2.5rem;
  font-variation-settings: "opsz" 48;
  cursor: text;
}

.weekline--archived { cursor: default; }

.day {
  margin: 0 0 1.25rem;
  font-size: 1rem;
  line-height: 1.65;
  cursor: text;
}

.day--archived { cursor: default; }

.day-name {
  font-variant: small-caps;
  letter-spacing: 0.04em;
  font-weight: 600;
  margin-right: 0.35rem;
}

.day--past { color: var(--ink-faint); }
.day--past .day-name { color: var(--ink-faint); }

.day--today { color: var(--ink); font-weight: 500; }
.day--today .day-name { color: var(--accent); font-weight: 700; }

.day--future { color: var(--ink-muted); }
.day--future .day-name { color: var(--ink-muted); }

.weekline em, .day em { font-style: italic; font-weight: inherit; }
.weekline s,  .day s  { text-decoration: line-through; text-decoration-color: var(--ink-faint); color: var(--ink-muted); }

.placeholder { color: var(--ink-faint); font-style: italic; }

.weeknav {
  margin-top: 4rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--rule);
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-family: ui-monospace, monospace;
  font-size: 12px;
  color: var(--ink-muted);
  letter-spacing: 0.08em;
}

.weeknav a, .weeknav span.disabled { padding: 0 0.5rem; }
.weeknav a { color: var(--ink); text-decoration: none; }
.weeknav a:hover { color: var(--accent); }
.weeknav .disabled { color: var(--ink-faint); }

.editor {
  display: block;
  width: 100%;
  font-family: inherit;
  font-size: inherit;
  line-height: inherit;
  color: inherit;
  background: var(--paper-sunk);
  border: 1px solid var(--rule);
  border-radius: 2px;
  padding: 0.5rem 0.75rem;
  resize: vertical;
  min-height: 2.5rem;
}

.editor--weekline { font-size: clamp(1.375rem, 1.1rem + 1.2vw, 1.75rem); line-height: 1.35; }

.editor-toolbar {
  display: flex;
  gap: 0.5rem;
  margin: 0.5rem 0;
  font-family: ui-monospace, monospace;
  font-size: 11px;
  letter-spacing: 0.08em;
}

.editor-toolbar button {
  background: transparent;
  border: 1px solid var(--rule);
  color: var(--ink-muted);
  padding: 0.25rem 0.6rem;
  border-radius: 2px;
  cursor: pointer;
  font-family: inherit;
  font-size: inherit;
  letter-spacing: inherit;
  text-transform: uppercase;
}

.editor-toolbar button:hover { color: var(--accent); border-color: var(--accent); }
```

- [ ] **Step 2: Commit**

```bash
git add static/style.css
git commit -m "style: prose bulletin CSS — serif body, past/today/future states

Editorial typography (Fraunces, clamp-scaled weekline). Day lines fade for past,
darken for today with oxblood day-name, muted for future. Strike + italic
styles set explicitly. Editor + toolbar styles for edit mode."
```

---

## Task 6: JavaScript — textarea edit interaction

**Files:**
- Rewrite: `static/app.js`

- [ ] **Step 1: Replace `static/app.js` in full**

Replace the entire contents of `static/app.js` with:

```javascript
// Edit interaction for prose bulletin. Clicking an editable region swaps it
// for a textarea; blur or Cmd+Enter saves via PUT; Esc cancels. Toolbar
// buttons (and Cmd+I / Cmd+D) toggle italic / strike tokens around the
// current selection.

(function () {
  function openEditor(region) {
    if (region.classList.contains("editing")) return;
    region.classList.add("editing");

    const raw = region.dataset.raw || "";
    const hxUrl = region.getAttribute("hx-put");
    const outerTag = region.tagName.toLowerCase();
    const outerClass = region.className.replace(" editing", "");
    const isWeekline = region.classList.contains("weekline");

    const form = document.createElement("form");
    form.className = "editor-form";

    const toolbar = document.createElement("div");
    toolbar.className = "editor-toolbar";
    const btnItalic = makeToolbarButton("italic", () => wrapSelection(textarea, "*", "*"));
    const btnDone = makeToolbarButton("done", () => wrapSelection(textarea, "~~", "~~"));
    toolbar.appendChild(btnItalic);
    toolbar.appendChild(btnDone);

    const textarea = document.createElement("textarea");
    textarea.className = "editor" + (isWeekline ? " editor--weekline" : "");
    textarea.value = raw;
    textarea.setAttribute("autocorrect", "off");
    textarea.setAttribute("spellcheck", "true");
    autosizeTextarea(textarea);
    textarea.addEventListener("input", () => autosizeTextarea(textarea));

    textarea.addEventListener("keydown", (e) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "Enter") {
        e.preventDefault();
        save();
      } else if ((e.metaKey || e.ctrlKey) && (e.key === "i" || e.key === "I")) {
        e.preventDefault();
        wrapSelection(textarea, "*", "*");
      } else if ((e.metaKey || e.ctrlKey) && (e.key === "d" || e.key === "D")) {
        e.preventDefault();
        wrapSelection(textarea, "~~", "~~");
      } else if (e.key === "Escape") {
        e.preventDefault();
        cancel();
      }
    });

    textarea.addEventListener("blur", (e) => {
      // Delay save so clicks on toolbar buttons don't trigger blur-save mid-click.
      setTimeout(() => {
        if (!form.contains(document.activeElement)) save();
      }, 100);
    });

    form.appendChild(toolbar);
    form.appendChild(textarea);

    region.replaceWith(form);
    textarea.focus();
    textarea.setSelectionRange(raw.length, raw.length);

    function save() {
      const formData = new URLSearchParams();
      formData.append("text", textarea.value);
      fetch(hxUrl, {
        method: "PUT",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: formData.toString(),
        credentials: "same-origin",
      })
        .then((r) => r.text())
        .then((html) => {
          const tpl = document.createElement("template");
          tpl.innerHTML = html.trim();
          const fresh = tpl.content.firstElementChild;
          form.replaceWith(fresh);
          attachHandlers(fresh);
        })
        .catch(() => {
          // Network error — leave textarea in place for retry.
        });
    }

    function cancel() {
      const fresh = document.createElement(outerTag);
      fresh.className = outerClass.replace(" editing", "");
      for (const [k, v] of Object.entries(region.dataset)) fresh.dataset[k] = v;
      fresh.innerHTML = region.innerHTML;
      form.replaceWith(fresh);
      attachHandlers(fresh);
    }
  }

  function makeToolbarButton(label, handler) {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.textContent = label;
    btn.addEventListener("mousedown", (e) => e.preventDefault()); // keep textarea focused
    btn.addEventListener("click", handler);
    return btn;
  }

  function wrapSelection(textarea, left, right) {
    const start = textarea.selectionStart;
    const end = textarea.selectionEnd;
    const before = textarea.value.slice(0, start);
    const selected = textarea.value.slice(start, end);
    const after = textarea.value.slice(end);
    const isWrapped = selected.startsWith(left) && selected.endsWith(right);
    let replacement;
    if (isWrapped) {
      replacement = selected.slice(left.length, selected.length - right.length);
    } else {
      replacement = left + selected + right;
    }
    textarea.value = before + replacement + after;
    const newStart = start;
    const newEnd = start + replacement.length;
    textarea.focus();
    textarea.setSelectionRange(newStart, newEnd);
    autosizeTextarea(textarea);
  }

  function autosizeTextarea(textarea) {
    textarea.style.height = "auto";
    textarea.style.height = textarea.scrollHeight + "px";
  }

  function attachHandlers(root) {
    const regions = root.matches
      ? (root.matches("[data-region]") ? [root] : root.querySelectorAll("[data-region]"))
      : root.querySelectorAll("[data-region]");
    regions.forEach((region) => {
      if (region.classList.contains("day--archived") || region.classList.contains("weekline--archived")) return;
      if (region.dataset.wired === "1") return;
      region.dataset.wired = "1";
      region.addEventListener("click", () => openEditor(region));
    });
  }

  document.addEventListener("DOMContentLoaded", () => attachHandlers(document));
})();
```

- [ ] **Step 2: Commit**

```bash
git add static/app.js
git commit -m "feat(js): textarea edit interaction with italic and strike toolbar

- Click an editable region to open a textarea with the raw markdown text.
- Toolbar buttons + Cmd+I / Cmd+D wrap-or-unwrap the selection in tokens.
- Blur or Cmd+Enter saves via PUT; Esc reverts.
- On save, server-rendered partial replaces the editor in place.
- Archived (read-only) regions ignore clicks."
```

---

## Task 7: Migration script

**Files:**
- Create: `migrate.py`
- Create: `migrate_test.py`

- [ ] **Step 1: Add first failing migration test**

Create `migrate_test.py`:

```python
"""Tests for one-shot old-shape to new-shape migration."""

from migrate import convert_week, merge_history


def test_convert_week_work_only():
    """Work context with goal and done, empty personal → roman tokens only."""
    old = {
        "work": {
            "week_start": "2026-02-02",
            "week_goal": {"text": "Updated"},
            "week_done": {"text": "Complete me"},
            "days": {
                "mon": {"goal": {"text": "Updated"}, "done": [{"text": "Start the week"}]},
                "tue": {"goal": None, "done": []},
                "wed": {"goal": None, "done": []},
                "thu": {"goal": None, "done": []},
                "fri": {"goal": None, "done": []},
            },
        },
        "personal": None,
    }
    new = convert_week(old["work"], old["personal"])
    assert new["week_start"] == "2026-02-02"
    assert "~~Complete me~~" in new["week_goal"]
    assert "Updated" in new["week_goal"]
    assert new["days"]["mon"] == "~~Start the week~~. Updated."
    assert new["days"]["tue"] == ""


def test_convert_week_work_and_personal():
    """Personal content wraps in italic tokens."""
    work = {
        "week_start": "2026-02-02",
        "week_goal": {"text": "Ship v2"},
        "week_done": None,
        "days": {
            "mon": {"goal": {"text": "perf convos"}, "done": []},
            "tue": {"goal": None, "done": []},
            "wed": {"goal": None, "done": []},
            "thu": {"goal": None, "done": []},
            "fri": {"goal": None, "done": []},
        },
    }
    personal = {
        "week_start": "2026-02-02",
        "week_goal": {"text": "finish shelf"},
        "week_done": None,
        "days": {
            "mon": {"goal": {"text": "sand"}, "done": [{"text": "planed"}]},
            "tue": {"goal": None, "done": []},
            "wed": {"goal": None, "done": []},
            "thu": {"goal": None, "done": []},
            "fri": {"goal": None, "done": []},
        },
    }
    new = convert_week(work, personal)
    assert new["week_goal"] == "Ship v2. *finish shelf*."
    assert new["days"]["mon"] == "perf convos. *~~planed~~*. *sand*."


def test_convert_week_empty_personal_context_is_none():
    """Passing None for personal must not crash."""
    work = {
        "week_start": "2026-02-02",
        "week_goal": None,
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }
    new = convert_week(work, None)
    assert new["week_goal"] == ""
    assert new["days"]["mon"] == ""


def test_merge_history_pairs_by_week_start():
    """Two parallel history lists pair by week_start, produce one blob per pair."""
    work_hist = [{
        "week_start": "2026-01-26",
        "week_goal": {"text": "W1"},
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }]
    personal_hist = [{
        "week_start": "2026-01-26",
        "week_goal": {"text": "P1"},
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }]
    merged = merge_history(work_hist, personal_hist)
    assert len(merged) == 1
    assert merged[0]["week_start"] == "2026-01-26"
    assert merged[0]["week_goal"] == "W1. *P1*."


def test_merge_history_orphans_pair_with_empty():
    """A week present in one list but not the other still converts."""
    work_hist = [{
        "week_start": "2026-01-26",
        "week_goal": {"text": "W1"},
        "week_done": None,
        "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")},
    }]
    merged = merge_history(work_hist, [])
    assert len(merged) == 1
    assert merged[0]["week_goal"] == "W1."


def test_merge_history_sorts_descending():
    """Merged history is sorted newest first by week_start."""
    work_hist = [
        {"week_start": "2026-01-26", "week_goal": None, "week_done": None,
         "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")}},
        {"week_start": "2026-02-02", "week_goal": None, "week_done": None,
         "days": {d: {"goal": None, "done": []} for d in ("mon", "tue", "wed", "thu", "fri")}},
    ]
    merged = merge_history(work_hist, [])
    assert merged[0]["week_start"] == "2026-02-02"
    assert merged[1]["week_start"] == "2026-01-26"
```

- [ ] **Step 2: Run tests — expect ImportError**

Run: `uv run pytest migrate_test.py -v`
Expected: FAIL — migrate module not found.

- [ ] **Step 3: Create `migrate.py`**

Write `migrate.py`:

```python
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
    """Convert one (work_day, personal_day) pair into a single prose string.

    Order: work_done, personal_done, work_goal, personal_goal.
    """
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
```

- [ ] **Step 4: Run migration tests — expect pass**

Run: `uv run pytest migrate_test.py -v`
Expected: 6 passed.

- [ ] **Step 5: Run the full test suite**

Run: `uv run pytest -v`
Expected: all tests pass.

- [ ] **Step 6: Commit**

```bash
git add migrate.py migrate_test.py
git commit -m "feat(migrate): one-shot migration script from two-context model to prose

Converts work+personal blobs into a single prose blob. Rules:
- work items are roman; personal items are italic (*...*).
- done items are struck (~~...~~) — nested with italic when personal.
- history lists are paired by week_start, sorted newest first.
- Writes a pre-migration-snapshot.json next to the migration run.
migrate_test.py covers conversion, merge, orphan handling, sort."
```

---

## Task 8: Local smoke test

**Files:**
- No file changes; this is a manual verification pass.

- [ ] **Step 1: Start the dev server**

Run: `just run`
Expected: uvicorn starts on port 8001.

- [ ] **Step 2: Open the app**

Open `http://localhost:8001/` in a browser. Authenticate with the values from `.env` (`BASIC_USER` / `BASIC_PASS`). Expected: the bulletin renders; today's weekday shows the `today` treatment; other days show past/future fades.

- [ ] **Step 3: Edit the weekline**

Click the week-goal area. A textarea appears with the raw markdown. Type `Ship v2, *finish the shelf*`, press `⌘↵`. Expected: the region re-renders with `finish the shelf` in italic.

- [ ] **Step 4: Edit a day**

Click today's day paragraph. Type `~~perf convos~~ ran long`. Blur (click outside). Expected: the region re-renders with `perf convos` struck through.

- [ ] **Step 5: Toolbar test**

Click any day. Select a word. Click `italic` in the toolbar — word wraps in `*...*` inline. Click again — unwraps. Click `done` — wraps in `~~...~~`. Click again — unwraps.

- [ ] **Step 6: Keyboard shortcut test**

With a selection in the textarea, press `⌘I` — selection wraps in italic. Press `⌘D` — wraps in strike. Press `Esc` — textarea closes, region reverts to saved content.

- [ ] **Step 7: Archive view test**

Navigate to `http://localhost:8001/?week=1` (after the current week has archived something). Expected: all days render as `past`, no editing possible, no textarea opens on click.

- [ ] **Step 8: Run the full test suite one more time**

Run: `just test`
Expected: all tests pass.

- [ ] **Step 9: Run the linter**

Run: `just lint`
Expected: `All checks passed!`

- [ ] **Step 10: No commit**

This task produces no code changes. If any of the above steps revealed bugs, fix them in their respective task and re-run this smoke test.

---

## Task 9: Production cutover

**Files:**
- No source changes; this is an ops task.

- [ ] **Step 1: Snapshot the prod Redis key**

With production Upstash credentials in a local `.env.prod` (do NOT commit):

```bash
env $(cat .env.prod | xargs) uv run python -c "
import json, os, httpx
url = os.environ['UPSTASH_REDIS_REST_URL'].rstrip('/')
token = os.environ['UPSTASH_REDIS_REST_TOKEN']
r = httpx.get(f'{url}/get/goals', headers={'Authorization': f'Bearer {token}'}, timeout=10)
r.raise_for_status()
raw = r.json().get('result')
if raw:
    with open('pre-migration-prod-snapshot.json', 'w') as f:
        f.write(raw if isinstance(raw, str) else json.dumps(raw))
print('snapshot written to pre-migration-prod-snapshot.json')
"
```

Expected: `pre-migration-prod-snapshot.json` file created with the current prod blob.

- [ ] **Step 2: Run the migration against prod**

```bash
env $(cat .env.prod | xargs) uv run python migrate.py
```

Expected: stderr shows `pre-migration snapshot written to ...` and `migration complete`.

- [ ] **Step 3: Merge and deploy**

Merge the feature branch to `main`. The Fly deploy workflow in `.github/workflows/fly-deploy.yml` picks up the push and deploys.

```bash
git checkout main
git merge <feature-branch>  # or use a PR flow per team convention
git push origin main
```

Expected: GitHub Actions run; Fly deploys the new image within a minute or two.

- [ ] **Step 4: Verify production**

Open `https://goals.kryklia.com/` and confirm the bulletin renders. Edit a day. Reload to confirm persistence.

- [ ] **Step 5: Retain snapshot for 7 days, then delete**

Set a calendar reminder 7 days out: delete `pre-migration-prod-snapshot.json` and `pre-migration-snapshot.json` from your local machine. No source control involvement.

---

## Self-review (post-write)

**Spec coverage check** — every spec section maps to a task:

| Spec section | Implemented in |
|---|---|
| New data model | Task 3 |
| Typography tokens (`*italic*`, `~~strike~~`) | Task 1 (renderer), Task 5 (CSS), Task 6 (JS) |
| Time-awareness states | Task 2 (classifier), Task 5 (CSS), Task 4 (templates) |
| Edit interaction | Task 6 |
| Endpoints collapse | Task 3 |
| Rendering pipeline | Task 1 |
| Validation + error paths | Task 1 (escape), Task 3 (route error), Task 7 (migration edge cases) |
| Migration | Task 7, Task 9 |
| Testing | Tasks 1, 2, 3, 7 |
| Alignment: drag-to-done violation | Acknowledged in spec; replaced by click-to-toggle in Task 6 |
| NOT-in-scope items | Not implemented (correctly) |

**Placeholder scan:** No "TODO", "TBD", "similar to" — each step has its content in full.

**Type consistency:** `render` is the only rendering function. `classify_day` is the only classifier. `convert_week` and `merge_history` are the only migration functions. `put_week_goal` and `put_day` are the only mutation endpoints. Names match across tasks.
