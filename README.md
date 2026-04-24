# Goals

Weekly goal tracking web app. Single user.

## Features

- Separate Work and Personal boards via tabs
- One week goal + five daily goals (Mon-Fri)
- Drag goals to drop zone to mark complete
- Click to edit goals inline
- Completed goals greyed out
- Auto-archives completed weeks, resets each Monday
- Week navigation with `<` / `>` arrows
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
