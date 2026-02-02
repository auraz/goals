# Goals

Weekly goal tracking web app.

## Setup

```bash
uv sync
just run
```

Access: `http://localhost:8000/?token=ok`

## API

- `POST /week/goal?token=ok` - Set week goal (form data: `text`)
- `POST /week/complete?token=ok` - Complete week goal

## Testing

```bash
uv run pytest
```
