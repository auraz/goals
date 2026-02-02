run:
    uv run uvicorn main:app --reload --port 8000

lint:
    uv run ruff check .

format:
    uv run ruff format .

test:
    uv run pytest -v
