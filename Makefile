.PHONY: install install-hooks lint format test typecheck check

typecheck:
	uv run mypy src

install:
	uv sync --all-extras

install-hooks:
	lefthook install

lint:
	uv run ruff check src tests

format:
	uv run ruff format src tests

test:
	uv run pytest

check: lint typecheck test
