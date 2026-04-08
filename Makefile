PYTHON ?= python3
PIP ?= pip3

.PHONY: install lint format typecheck test build skills-sync skills-verify docker-up docker-down docker-logs docker-ps check

install:
	$(PIP) install -e .[dev]

lint:
	$(PYTHON) -m ruff check .

format:
	$(PYTHON) -m ruff format .

typecheck:
	$(PYTHON) -m mypy app

test:
	$(PYTHON) -m pytest

build:
	$(PYTHON) -m compileall app

skills-sync:
	$(PYTHON) scripts/skills-sync.py

skills-verify:
	$(PYTHON) scripts/skills-verify.py

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f app

docker-ps:
	docker compose ps

check: skills-verify lint typecheck test build
