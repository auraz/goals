run:
    uv run uvicorn main:app --reload --port 8001

lint:
    uv run ruff check .

format:
    uv run ruff format .

test:
    uv run pytest -v
