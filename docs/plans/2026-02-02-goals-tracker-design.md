# Goals Tracker - Design

Personal weekly goal tracking web app.

## Overview

Single-page app showing current week. One week goal + five daily goals (Mon-Fri). Completed goals move to done area (greyed out). Auto-resets each Monday.

## Layout

```
┌─────────────────────────────────────────────────────┐
│  WEEK GOAL                              [complete]  │
│  "Ship the new feature"                             │
└─────────────────────────────────────────────────────┘

┌─────────┬─────────┬─────────┬─────────┬─────────┐
│   Mon   │   Tue   │   Wed   │   Thu   │   Fri   │
├─────────┼─────────┼─────────┼─────────┼─────────┤
│ "Write  │ "Review │         │         │         │
│  tests" │  PR"    │         │         │         │
├─────────┼─────────┼─────────┼─────────┼─────────┤
│░"Setup"░│░"Fix"░░░│         │         │         │  ← daily done (greyed)
└─────────┴─────────┴─────────┴─────────┴─────────┘

┌─────────────────────────────────────────────────────┐
│  ░░░░░░ "Deployed to prod" ░░░░░░                   │  ← weekly done (greyed)
└─────────────────────────────────────────────────────┘
```

## Stack

- **Backend**: FastAPI + Jinja2
- **Frontend**: htmx (no custom JS)
- **Storage**: JSON file (UTF-8, Ukrainian support)
- **Auth**: Token query param or header (`?token=ok`)

## Data Model

```json
{
  "week_start": "2026-02-02",
  "week_goal": {"text": "Ship the new feature", "completed": false},
  "days": {
    "mon": {"goal": {"text": "Write tests", "completed": false}, "done": []},
    "tue": {"goal": {"text": "Review PR", "completed": true}, "done": [{"text": "Fix bug"}]},
    "wed": {"goal": null, "done": []},
    "thu": {"goal": null, "done": []},
    "fri": {"goal": null, "done": []}
  },
  "week_done": []
}
```

## Routes

| Method | Path | Action |
|--------|------|--------|
| `GET` | `/` | Render board (check week reset first) |
| `POST` | `/week/goal` | Set week goal text |
| `POST` | `/week/complete` | Move week goal to week_done |
| `POST` | `/day/{day}/goal` | Set day goal text (mon-fri) |
| `POST` | `/day/{day}/complete` | Move day goal to day's done |

## Week Reset

Lazy reset on first request of new week:
- Check if `week_start` is before current Monday
- If yes: clear all goals, update `week_start`

## UI

- Active goal: white card, subtle border
- Completed goal: grey background, muted text
- Empty slot: text input, submit on Enter
- Mobile: columns stack vertically

## Files

```
goals/
├── justfile
├── pyproject.toml
├── main.py
├── goals.py
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── data.json
```

## Dependencies

- fastapi
- uvicorn
- jinja2
