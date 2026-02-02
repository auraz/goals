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
