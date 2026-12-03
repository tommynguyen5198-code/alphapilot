# AlphaPilot developer commands. Run `make help` to list them.

PYTHON ?= python
UNIVERSE ?= config/universe.csv
PRICES_DIR ?= data/raw/prices
START ?= 2015-01-01

.DEFAULT_GOAL := help
.PHONY: help setup lint format test check fetch

help:
	@echo make setup  - install dev dependencies into the active venv
	@echo make lint   - ruff lint and format check, no changes
	@echo make format - auto-format and auto-fix with ruff
	@echo make test   - run pytest
	@echo make check  - lint then test, same as CI
	@echo make fetch  - download daily prices from Tiingo

setup:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install -r requirements-dev.txt

lint:
	$(PYTHON) -m ruff check .
	$(PYTHON) -m ruff format --check .

format:
	$(PYTHON) -m ruff format .
	$(PYTHON) -m ruff check --fix .

test:
	$(PYTHON) -m pytest -q

check: lint test

fetch:
	$(PYTHON) scripts/fetch_prices.py --universe $(UNIVERSE) --out $(PRICES_DIR) --start $(START)
