# UI Redesign Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Redesign goals tracker with drag-to-complete, inline editing, and modern visual style.

**Architecture:** Update data model (week_done becomes single object), rewrite CSS with new color palette, add JavaScript for drag/drop and inline editing, update templates for new layout with bottom week drop zone.

**Tech Stack:** HTML5 Drag and Drop API, htmx, CSS (no frameworks), vanilla JavaScript

---

### Task 1: Clear Test Data and Update Data Model

**Files:**
- Modify: `goals.py:16-23`
- Modify: `data.json`
- Modify: `goals_test.py`

**Step 1: Update get_empty_week to use null for week_done**

```python
def get_empty_week() -> dict[str, Any]:
    """Return empty week data structure."""
    return {
        "week_start": get_current_monday(),
        "week_goal": None,
        "days": {day: {"goal": None, "done": []} for day in ["mon", "tue", "wed", "thu", "fri"]},
        "week_done": None,
    }
```

**Step 2: Clear data.json**

```json
{
  "week_start": "2026-02-02",
  "week_goal": null,
  "days": {
    "mon": {"goal": null, "done": []},
    "tue": {"goal": null, "done": []},
    "wed": {"goal": null, "done": []},
    "thu": {"goal": null, "done": []},
    "fri": {"goal": null, "done": []}
  },
  "week_done": null
}
```

**Step 3: Run tests**

Run: `uv run pytest -v`
Expected: All tests PASS (week_done structure doesn't break existing tests)

**Step 4: Commit**

```bash
git add goals.py data.json
git commit -m "refactor: week_done is single object, clear test data"
```

---

### Task 2: Update Week Complete Route

**Files:**
- Modify: `main.py:45-54`
- Modify: `main_test.py`

**Step 1: Update complete_week_goal to replace instead of append**

```python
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
```

**Step 2: Remove completed field from set_week_goal**

Change line 40 in main.py from:
```python
    data["week_goal"] = {"text": text, "completed": False}
```
To:
```python
    data["week_goal"] = {"text": text}
```

**Step 3: Remove completed field from set_day_goal**

Change line 64 in main.py from:
```python
    data["days"][day]["goal"] = {"text": text, "completed": False}
```
To:
```python
    data["days"][day]["goal"] = {"text": text}
```

**Step 4: Run tests**

Run: `uv run pytest -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add main.py
git commit -m "refactor: week_done is single object, remove completed field"
```

---

### Task 3: Add Edit Routes

**Files:**
- Modify: `main.py`
- Modify: `main_test.py`

**Step 1: Add test for editing week goal**

Add to main_test.py:

```python
def test_edit_week_goal() -> None:
    """PUT to /week/goal updates existing week goal."""
    client.post("/week/goal?token=ok", data={"text": "Original"})
    response = client.put("/week/goal?token=ok", data={"text": "Updated"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Updated" in response.text
    assert "Original" not in response.text
```

**Step 2: Run test to verify it fails**

Run: `uv run pytest main_test.py::test_edit_week_goal -v`
Expected: FAIL with 405 Method Not Allowed

**Step 3: Add PUT route for week goal**

Add to main.py after set_week_goal:

```python
@app.put("/week/goal", response_class=HTMLResponse)
async def edit_week_goal(request: Request, token: str | None = Query(default=None), text: str = Form(...)) -> HTMLResponse:
    """Update week goal text."""
    verify_token(token)
    data = check_week_reset(load_goals(DATA_FILE))
    if data["week_goal"]:
        data["week_goal"]["text"] = text
        save_goals(DATA_FILE, data)
    return templates.TemplateResponse(request, "partials/week_section.html", {"data": data, "token": token})
```

**Step 4: Run test to verify it passes**

Run: `uv run pytest main_test.py::test_edit_week_goal -v`
Expected: PASS

**Step 5: Add test for editing day goal**

Add to main_test.py:

```python
def test_edit_day_goal() -> None:
    """PUT to /day/{day}/goal updates existing day goal."""
    client.post("/day/mon/goal?token=ok", data={"text": "Original"})
    response = client.put("/day/mon/goal?token=ok", data={"text": "Updated"})
    assert response.status_code == 200
    response = client.get("/?token=ok")
    assert "Updated" in response.text
```

**Step 6: Add PUT route for day goal**

Add to main.py after set_day_goal:

```python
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
```

**Step 7: Run all tests**

Run: `uv run pytest -v`
Expected: All tests PASS

**Step 8: Commit**

```bash
git add main.py main_test.py
git commit -m "feat: add PUT routes for editing goals"
```

---

### Task 4: Redesign CSS

**Files:**
- Modify: `static/style.css`

**Step 1: Replace entire CSS with new design**

```css
* { box-sizing: border-box; margin: 0; padding: 0; }

body {
    font-family: system-ui, -apple-system, sans-serif;
    background: #F8FAFC;
    padding: 1.5rem;
    min-height: 100vh;
    color: #1E293B;
}

.board { max-width: 900px; margin: 0 auto; }

.week-section {
    background: #FFFFFF;
    border-radius: 12px;
    padding: 1.25rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.section-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin-bottom: 0.75rem;
}

.days {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 0.75rem;
    margin-bottom: 1rem;
}

.day-column {
    background: #FFFFFF;
    border-radius: 12px;
    padding: 1rem;
    min-height: 220px;
    display: flex;
    flex-direction: column;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.day-header {
    font-size: 0.875rem;
    font-weight: 600;
    color: #64748B;
    text-transform: uppercase;
    text-align: center;
    padding-bottom: 0.75rem;
    margin-bottom: 0.75rem;
    border-bottom: 1px solid #E2E8F0;
}

.day-active { flex: 1; }

.drop-zone {
    border: 2px dashed #CBD5E1;
    border-radius: 8px;
    padding: 0.75rem;
    min-height: 3rem;
    margin-top: auto;
    transition: all 0.2s ease;
}

.drop-zone.drag-over {
    border-color: #3B82F6;
    background: #EFF6FF;
}

.goal-card {
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    cursor: grab;
    transition: all 0.2s ease;
    user-select: none;
}

.goal-card:hover {
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    transform: translateY(-1px);
}

.goal-card:active { cursor: grabbing; }

.goal-card.dragging {
    opacity: 0.5;
    transform: rotate(2deg);
}

.goal-card.done {
    background: #E2E8F0;
    color: #94A3B8;
    border: none;
    cursor: default;
    font-size: 0.875rem;
}

.goal-card.done:hover {
    box-shadow: none;
    transform: none;
}

.goal-card-text {
    flex: 1;
    outline: none;
    min-width: 0;
    word-break: break-word;
}

.goal-card-text:focus {
    cursor: text;
}

.add-goal {
    color: #94A3B8;
    font-size: 0.875rem;
    padding: 0.75rem;
    border: 2px dashed #E2E8F0;
    border-radius: 8px;
    text-align: center;
    cursor: pointer;
    transition: all 0.2s ease;
}

.add-goal:hover {
    border-color: #3B82F6;
    color: #3B82F6;
}

.week-drop-zone {
    background: #FFFFFF;
    border-radius: 12px;
    padding: 1rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.week-drop-zone .drop-zone {
    min-height: 4rem;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 0.5rem;
    flex-wrap: wrap;
}

.week-drop-zone .goal-card.done {
    margin: 0.25rem;
}

@media (max-width: 700px) {
    .days { grid-template-columns: repeat(2, 1fr); }
}

@media (max-width: 500px) {
    .days { grid-template-columns: 1fr; }
    body { padding: 1rem; }
}
```

**Step 2: Verify app still loads**

Run: `just run` (if not running)
Open: `http://localhost:8000/?token=ok`
Expected: Page loads (may look broken until templates updated)

**Step 3: Commit**

```bash
git add static/style.css
git commit -m "feat: redesign CSS with modern style"
```

---

### Task 5: Update Templates - Index and Week Section

**Files:**
- Modify: `templates/index.html`
- Modify: `templates/partials/week_section.html`
- Modify: `templates/partials/week_goal.html`

**Step 1: Update index.html with new layout**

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
        <div id="week-section" class="week-section">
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
        <div id="week-done-zone" class="week-drop-zone">
            {% include "partials/week_done.html" %}
        </div>
    </div>
    <script src="/static/app.js"></script>
</body>
</html>
```

**Step 2: Update week_section.html (no more week_done here)**

```html
<div class="section-label">Week</div>
{% if data.week_goal %}
<div class="goal-card" draggable="true" data-type="week" data-token="{{ token }}">
    <span class="goal-card-text" contenteditable="true" data-original="{{ data.week_goal.text }}">{{ data.week_goal.text }}</span>
</div>
{% else %}
<div class="add-goal" onclick="addWeekGoal(this, '{{ token }}')">+ Add week goal</div>
{% endif %}
```

**Step 3: Update week_goal.html to include week_section**

```html
{% include "partials/week_section.html" %}
```

**Step 4: Create week_done.html partial**

Create `templates/partials/week_done.html`:

```html
<div class="section-label">Completed</div>
<div class="drop-zone" data-type="week-done">
    {% if data.week_done %}
    <div class="goal-card done">{{ data.week_done.text }}</div>
    {% endif %}
</div>
```

**Step 5: Run tests**

Run: `uv run pytest -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add templates/
git commit -m "feat: update index and week templates for new layout"
```

---

### Task 6: Update Day Column Template

**Files:**
- Modify: `templates/partials/day_column.html`

**Step 1: Update day_column.html with drag/drop and inline editing**

```html
<div class="day-header">{{ day.title() }}</div>
<div class="day-active">
    {% if day_data.goal %}
    <div class="goal-card" draggable="true" data-type="day" data-day="{{ day }}" data-token="{{ token }}">
        <span class="goal-card-text" contenteditable="true" data-original="{{ day_data.goal.text }}">{{ day_data.goal.text }}</span>
    </div>
    {% else %}
    <div class="add-goal" onclick="addDayGoal(this, '{{ day }}', '{{ token }}')">+ Add</div>
    {% endif %}
</div>
<div class="drop-zone" data-type="day-done" data-day="{{ day }}">
    {% for goal in day_data.done %}
    <div class="goal-card done">{{ goal.text }}</div>
    {% endfor %}
</div>
```

**Step 2: Run tests**

Run: `uv run pytest -v`
Expected: All tests PASS

**Step 3: Commit**

```bash
git add templates/partials/day_column.html
git commit -m "feat: update day column template with drag/drop"
```

---

### Task 7: Add JavaScript for Drag/Drop and Inline Editing

**Files:**
- Create: `static/app.js`

**Step 1: Create app.js with all interactions**

```javascript
document.addEventListener('DOMContentLoaded', () => {
    initDragDrop();
    initInlineEdit();
});

function initDragDrop() {
    document.addEventListener('dragstart', (e) => {
        if (e.target.classList.contains('goal-card') && !e.target.classList.contains('done')) {
            e.target.classList.add('dragging');
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/plain', JSON.stringify({
                type: e.target.dataset.type,
                day: e.target.dataset.day,
                token: e.target.dataset.token
            }));
        }
    });

    document.addEventListener('dragend', (e) => {
        if (e.target.classList.contains('goal-card')) {
            e.target.classList.remove('dragging');
        }
    });

    document.addEventListener('dragover', (e) => {
        if (e.target.classList.contains('drop-zone')) {
            e.preventDefault();
            e.target.classList.add('drag-over');
        }
    });

    document.addEventListener('dragleave', (e) => {
        if (e.target.classList.contains('drop-zone')) {
            e.target.classList.remove('drag-over');
        }
    });

    document.addEventListener('drop', (e) => {
        if (e.target.classList.contains('drop-zone')) {
            e.preventDefault();
            e.target.classList.remove('drag-over');
            const data = JSON.parse(e.dataTransfer.getData('text/plain'));
            completeGoal(data.type, data.day, data.token);
        }
    });
}

function completeGoal(type, day, token) {
    const url = type === 'week' ? `/week/complete?token=${token}` : `/day/${day}/complete?token=${token}`;
    const target = type === 'week' ? '#week-section' : `#day-${day}`;

    fetch(url, { method: 'POST' })
        .then(r => r.text())
        .then(html => {
            document.querySelector(target).innerHTML = html;
            if (type === 'week') {
                return fetch(`/?token=${token}`);
            }
        })
        .then(r => r && r.text())
        .then(html => {
            if (html) {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                const newWeekDone = doc.querySelector('#week-done-zone');
                if (newWeekDone) {
                    document.querySelector('#week-done-zone').innerHTML = newWeekDone.innerHTML;
                }
            }
            initInlineEdit();
        });
}

function initInlineEdit() {
    document.querySelectorAll('.goal-card-text[contenteditable="true"]').forEach(el => {
        el.removeEventListener('blur', handleBlur);
        el.removeEventListener('keydown', handleKeydown);
        el.addEventListener('blur', handleBlur);
        el.addEventListener('keydown', handleKeydown);
    });
}

function handleBlur(e) {
    const el = e.target;
    const newText = el.textContent.trim();
    const originalText = el.dataset.original;
    if (newText && newText !== originalText) {
        saveGoalEdit(el, newText);
    } else if (!newText) {
        el.textContent = originalText;
    }
}

function handleKeydown(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        e.target.blur();
    } else if (e.key === 'Escape') {
        e.target.textContent = e.target.dataset.original;
        e.target.blur();
    }
}

function saveGoalEdit(el, newText) {
    const card = el.closest('.goal-card');
    const type = card.dataset.type;
    const day = card.dataset.day;
    const token = card.dataset.token;

    const url = type === 'week' ? `/week/goal?token=${token}` : `/day/${day}/goal?token=${token}`;
    const target = type === 'week' ? '#week-section' : `#day-${day}`;

    const formData = new FormData();
    formData.append('text', newText);

    fetch(url, { method: 'PUT', body: formData })
        .then(r => r.text())
        .then(html => {
            document.querySelector(target).innerHTML = html;
            initInlineEdit();
        });
}

function addWeekGoal(el, token) {
    const card = document.createElement('div');
    card.className = 'goal-card';
    card.innerHTML = '<span class="goal-card-text" contenteditable="true"></span>';
    el.replaceWith(card);

    const textEl = card.querySelector('.goal-card-text');
    textEl.focus();

    textEl.addEventListener('blur', function onBlur() {
        const text = textEl.textContent.trim();
        if (text) {
            const formData = new FormData();
            formData.append('text', text);
            fetch(`/week/goal?token=${token}`, { method: 'POST', body: formData })
                .then(r => r.text())
                .then(html => {
                    document.querySelector('#week-section').innerHTML = html;
                    initInlineEdit();
                });
        } else {
            card.outerHTML = `<div class="add-goal" onclick="addWeekGoal(this, '${token}')">+ Add week goal</div>`;
        }
        textEl.removeEventListener('blur', onBlur);
    });

    textEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            textEl.blur();
        } else if (e.key === 'Escape') {
            card.outerHTML = `<div class="add-goal" onclick="addWeekGoal(this, '${token}')">+ Add week goal</div>`;
        }
    });
}

function addDayGoal(el, day, token) {
    const card = document.createElement('div');
    card.className = 'goal-card';
    card.innerHTML = '<span class="goal-card-text" contenteditable="true"></span>';
    el.replaceWith(card);

    const textEl = card.querySelector('.goal-card-text');
    textEl.focus();

    textEl.addEventListener('blur', function onBlur() {
        const text = textEl.textContent.trim();
        if (text) {
            const formData = new FormData();
            formData.append('text', text);
            fetch(`/day/${day}/goal?token=${token}`, { method: 'POST', body: formData })
                .then(r => r.text())
                .then(html => {
                    document.querySelector(`#day-${day}`).innerHTML = html;
                    initInlineEdit();
                });
        } else {
            card.outerHTML = `<div class="add-goal" onclick="addDayGoal(this, '${day}', '${token}')">+ Add</div>`;
        }
        textEl.removeEventListener('blur', onBlur);
    });

    textEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
            e.preventDefault();
            textEl.blur();
        } else if (e.key === 'Escape') {
            card.outerHTML = `<div class="add-goal" onclick="addDayGoal(this, '${day}', '${token}')">+ Add</div>`;
        }
    });
}
```

**Step 2: Verify in browser**

Open: `http://localhost:8000/?token=ok`
Test:
- Click "+ Add" to create goals
- Click goal text to edit inline
- Drag goal to drop zone to complete
- Enter to save, Escape to cancel

**Step 3: Run tests**

Run: `uv run pytest -v`
Expected: All tests PASS

**Step 4: Commit**

```bash
git add static/app.js
git commit -m "feat: add JavaScript for drag/drop and inline editing"
```

---

### Task 8: Final Polish

**Files:**
- Modify: `README.md`

**Step 1: Update README with new features**

```markdown
# Goals

Weekly goal tracking web app.

## Features

- One week goal + five daily goals (Mon-Fri)
- Drag goals to drop zone to mark complete
- Click to edit goals inline
- Completed goals greyed out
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

**Step 2: Run lint and format**

Run: `just lint && just format`
Expected: No errors

**Step 3: Run all tests**

Run: `just test`
Expected: All tests PASS

**Step 4: Commit**

```bash
git add README.md
git commit -m "docs: update readme with new UI features"
```

---

## Summary

8 tasks total:
1. Clear test data, update data model (week_done is single object)
2. Update week complete route (replace instead of append)
3. Add PUT routes for editing goals
4. Redesign CSS with modern style
5. Update index and week section templates
6. Update day column template
7. Add JavaScript for drag/drop and inline editing
8. Final polish (README)
