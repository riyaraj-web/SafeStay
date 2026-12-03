.PHONY: help run build stop clean test seed eval migrate lint format

help:
	@echo "SafeStay - AI Agent Platform"
	@echo ""
	@echo "Available commands:"
	@echo "  make run       - Start all services with docker-compose"
	@echo "  make build     - Build Docker images"
	@echo "  make stop      - Stop all services"
	@echo "  make clean     - Stop and remove all containers and volumes"
	@echo "  make test      - Run backend tests"
	@echo "  make seed      - Seed database with synthetic data"
	@echo "  make eval      - Run evaluation harness"
	@echo "  make migrate   - Run database migrations"
	@echo "  make lint      - Run linters"
	@echo "  make format    - Format code"

run:
	docker compose up -d --build
	@echo "Services starting..."
	@echo "API: http://localhost:8000"
	@echo "Frontend: http://localhost:3000"
	@echo "Docs: http://localhost:8000/docs"

build:
	docker compose build

stop:
	docker compose down

clean:
	docker compose down -v
	test -e backend/logs || rm -rf backend/logs

test:
	docker compose exec api pytest -q tests

seed:
	docker compose exec api python -m app.scripts.seed_data

eval:
	docker compose exec api python evals/run_evals.py

migrate:
	docker compose exec api alembic upgrade head

lint:
	docker compose exec api ruff check app tests evals

format:
	docker compose exec api ruff format app tests evals
