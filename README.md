# Goals

Weekly goal tracking web app. Single user.

## Features

- Editorial weekly bulletin — one week-goal sentence + five day-paragraphs (Mon-Fri)
- Each day is free-form prose, not a task list
- Two inline tokens: `*phrase*` renders italic (personal), `~~phrase~~` renders strike-through (done)
- Toolbar buttons `italic` / `done` and keyboard shortcuts `⌘I` / `⌘D` wrap the current selection
- Click any region to edit; blur or `⌘↵` saves, `Esc` cancels
- Time-aware rendering: today reads heavier with an oxblood day-name, past days fade, future days sit between
- Auto-archives completed weeks each Monday; week navigation via `<` / `>` arrows (read-only history)
- HTTP Basic Auth, single shared credential

## Setup

```bash
uv sync
cp .env.example .env  # add your Upstash + auth credentials
just run
```

Set up an Upstash Redis database at https://console.upstash.com — copy the REST URL and REST token into `.env`.

Open http://localhost:8001 — browser will prompt for the Basic Auth user/password.

## Commands

- `just run` — start dev server (port 8001)
- `just lint` — run ruff linter
- `just format` — format code
- `just test` — run pytest

## Deployment

Deployed to Fly.io (`goals-tracker-dry-fog-7801`) and fronted by Cloudflare at https://goals.kryklia.com.
