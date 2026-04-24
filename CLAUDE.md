# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

- `just run` — start dev server on port 8001 with `--reload`
- `just test` — run pytest suite
- `just lint` / `just format` — ruff check / format
- Run a single test: `uv run pytest main_test.py::test_set_week_goal -v`

Requires `.env` with `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN`, `BASIC_USER`, `BASIC_PASS`. `uv sync` to install deps. Python ≥3.12.

## Architecture

FastAPI + Jinja2 + HTMX-style server-rendered partials. Two files hold all logic:

- `main.py` — routes. Each mutation endpoint (`POST/PUT /week/...`, `/day/{day}/...`) returns an HTML *partial* (`templates/partials/*.html`), not JSON. The frontend swaps fragments in place; there is no JS framework.
- `goals.py` — Upstash Redis persistence + week-reset logic. `_request()` wraps `httpx` calls to the Upstash REST API with a bearer token read from env at call time (not at import).

### Data model

A single Redis key `goals` (see `KEY` in `goals.py`) stores the entire blob as a JSON string. One user, one key, no per-user partitioning. The blob shape is produced by `get_empty_data()`:

```
{ "work": <week>, "personal": <week>, "history": { "work": [<week>...], "personal": [...] } }
```

A `<week>` has `week_start` (ISO Monday), `week_goal`, `week_done`, and `days.{mon..fri}.{goal, done[]}`. Completed weeks are pushed onto `history[ctx]` by `check_week_reset`, which runs at the top of nearly every request and rotates any week whose `week_start` is older than this Monday.

### Auth

HTTP Basic Auth via `fastapi.security.HTTPBasic`. `BASIC_USER` and `BASIC_PASS` are read from env and compared with `secrets.compare_digest`. Every route except `GET /pr` (public launch post) depends on `auth()`. Single shared credential — this is a single-user app.

### Week navigation

`GET /` accepts `?context=work|personal&week=N`. `week=0` is the live editable week; `week>=1` reads from `history[context][week-1]` and renders read-only (`is_current=False`). Mutation endpoints always operate on the live week — they don't accept a `week` param.

### Static asset cache-busting

`STATIC_VERSION` in `main.py` is the max mtime of `style.css` and `app.js` at import time, rendered into templates as `?v={{ v }}`. Bump by touching either file (or redeploying).

## Conventions specific to this repo

- Routes return `HTMLResponse` of partials; never add JSON endpoints unless explicitly requested.
- Tests mock `goals.httpx.get` and `goals.httpx.post` directly — see `_mock_pair` in `main_test.py`. `BASIC_USER`/`BASIC_PASS` and Upstash env vars are set at module import.
- `goals_test.py` and `main_test.py` live alongside source (not in a `tests/` dir) per project convention.
- Ruff line-length is 170; many handler signatures are intentionally one long line.
- Deployment: Dockerfile + `fly.toml` (Fly.io app `goals-tracker-dry-fog-7801`, region `iad`). The `[mounts]` block is legacy from the pre-Redis JSON-file era and is unused.
