.PHONY: help install dev up down test lint sec run clean

help:
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Install dependencies
	pip install -e .[dev]

dev:  ## Start infrastructure
	docker compose up -d
	@sleep 10

up: dev

down:  ## Stop infrastructure
	docker compose down -v

test:  ## Run tests
	pytest -v

lint:  ## Linters
	ruff check .
	mypy src

sec:  ## Security scans
	bandit -r src -x tests

run:  ## Run server
	uvicorn src.api.server:app --reload

clean:  ## Clean temp files
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .coverage