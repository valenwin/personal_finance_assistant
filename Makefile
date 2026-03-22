.PHONY: install lint format typecheck test check

install:
	pip install -r requirements.txt

lint:
	ruff check app tests

format:
	ruff format app tests

typecheck:
	mypy app --ignore-missing-imports

test:
	pytest tests/ -v

check: lint typecheck test