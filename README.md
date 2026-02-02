# Goals

Weekly goal tracking web app with htmx-powered UI.

## Setup

```bash
uv sync
just run
```

Access: `http://localhost:8000/?token=ok`

## Features

- Week goal with completion tracking
- Daily goals (Mon-Fri) with completion tracking
- Automatic week reset on Monday
- Responsive 5-column grid layout
- htmx for seamless interactions

## API

- `POST /week/goal?token=ok` - Set week goal (form data: `text`)
- `POST /week/complete?token=ok` - Complete week goal
- `POST /day/{day}/goal?token=ok` - Set day goal (form data: `text`, day: mon-fri)
- `POST /day/{day}/complete?token=ok` - Complete day goal

## Testing

```bash
uv run pytest
```
