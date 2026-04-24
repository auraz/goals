# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

- `just run` — start dev server on port 8001 with `--reload`
- `just test` — run pytest suite
- `just lint` / `just format` — ruff check / format
- Run a single test: `uv run pytest main_test.py::test_set_week_goal -v`

Requires `.env` with `SUPABASE_URL` and `SUPABASE_KEY` (anon key). `uv sync` to install deps. Python ≥3.12.

## Architecture

FastAPI + Jinja2 + HTMX-style server-rendered partials. Two files hold all logic:

- `main.py` — routes. Each mutation endpoint (`POST/PUT /week/...`, `/day/{day}/...`) returns an HTML *partial* (`templates/partials/*.html`), not JSON. The frontend swaps fragments in place; there is no JS framework.
- `goals.py` — Supabase persistence + week-reset logic. A lazy module-level `_supabase` client is created on first `get_supabase()` call (don't import the client at module top — env vars must load first).

### Data model

A single Supabase table `goals(token text primary key, data jsonb)` stores one JSONB blob per user, keyed by the Supabase user ID (not the raw access token — see auth below). The blob shape is produced by `get_empty_data()`:

```
{ "work": <week>, "personal": <week>, "history": { "work": [<week>...], "personal": [...] } }
```

A `<week>` has `week_start` (ISO Monday), `week_goal`, `week_done`, and `days.{mon..fri}.{goal, done[]}`. There is no separate row per week — completed weeks are pushed onto `history[ctx]` by `check_week_reset`, which runs at the top of nearly every request and rotates any week whose `week_start` is older than this Monday.

### Auth

Supabase Auth (Google OAuth) via the JS SDK on `templates/login.html` and `templates/auth_callback.html`. The callback page reads the access token from the URL hash and sets it as the `access_token` cookie; the server validates each request with `supabase.auth.get_user(access_token)` in `get_user_id()`. The user's Supabase ID becomes the `token` primary key in the `goals` table.

The `SUPABASE_KEY` (anon key) is rendered into login/callback templates so the browser SDK can use it — this is expected for Supabase anon keys, do not treat it as a secret leak.

### Week navigation

`GET /` accepts `?context=work|personal&week=N`. `week=0` is the live editable week; `week>=1` reads from `history[context][week-1]` and renders read-only (`is_current=False`). Mutation endpoints always operate on the live week — they don't accept a `week` param.

## Conventions specific to this repo

- Routes return `HTMLResponse` of partials; never add JSON endpoints unless explicitly requested.
- Tests mock both `main.get_supabase` AND `goals.get_supabase` (two separate references to the same lazy client) — see `mock_supabase_data` in `main_test.py`.
- `goals_test.py` and `main_test.py` live alongside source (not in a `tests/` dir) per project convention.
- Ruff line-length is 170; many handler signatures are intentionally one long line.
- Deployment: Dockerfile + `fly.toml` (Fly.io app `goals-tracker-dry-fog-7801`, region `iad`). The `[mounts]` block is legacy from the pre-Supabase JSON-file era and is unused.
