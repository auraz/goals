# Goals

Weekly goal tracking web app.

## Features

- Separate Work and Personal boards via tabs
- One week goal + five daily goals (Mon-Fri)
- Drag goals to drop zone to mark complete
- Click to edit goals inline
- Completed goals greyed out
- Auto-archives completed weeks, resets each Monday
- Simple token auth

## Setup

```bash
uv sync
cp .env.example .env  # add your Supabase credentials
just run
```

Create Supabase table:
```sql
create table goals (
  token text primary key,
  data jsonb not null
);
```

Access: `http://localhost:8000/?token=yourtoken`

## Commands

- `just run` - Start dev server
- `just lint` - Run ruff linter
- `just format` - Format code
- `just test` - Run tests
