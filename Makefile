.PHONY: install install-hooks lint format test check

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

check: lint test
