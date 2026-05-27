"""
Makefile for common development tasks
"""

.PHONY: help install dev clean test lint format docs run-api run-dashboard docker-build docker-run

# Variables
PYTHON := python3
PIP := pip3
DOCKER := docker
COMPOSE := docker-compose

help:
	@echo "Fraud Detection System - Available Commands"
	@echo "============================================"
	@echo ""
	@echo "Setup & Installation:"
	@echo "  make install           - Install dependencies"
	@echo "  make dev               - Install development dependencies"
	@echo "  make clean             - Clean up generated files"
	@echo ""
	@echo "Code Quality:"
	@echo "  make lint              - Run code linting (flake8)"
	@echo "  make format            - Format code (black, isort)"
	@echo "  make type-check        - Type checking (mypy)"
	@echo ""
	@echo "Testing:"
	@echo "  make test              - Run all tests"
	@echo "  make test-coverage     - Run tests with coverage report"
	@echo "  make test-unit         - Run unit tests only"
	@echo "  make test-integration  - Run integration tests only"
	@echo ""
	@echo "Running:"
	@echo "  make run-api           - Start API server"
	@echo "  make run-dashboard     - Start Streamlit dashboard"
	@echo "  make run-both          - Start both API and dashboard"
	@echo ""
	@echo "Docker:"
	@echo "  make docker-build      - Build Docker image"
	@echo "  make docker-run        - Run Docker container"
	@echo "  make docker-compose    - Run with Docker Compose"
	@echo "  make docker-clean      - Clean Docker resources"
	@echo ""
	@echo "Documentation:"
	@echo "  make docs              - Build documentation"
	@echo "  make docs-serve        - Serve documentation"
	@echo ""

install:
	$(PIP) install -r requirements.txt

dev:
	$(PIP) install -r requirements.txt
	$(PIP) install pytest pytest-cov black flake8 isort mypy

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".mypy_cache" -exec rm -rf {} +
	find . -type d -name "htmlcov" -exec rm -rf {} +
	find . -type f -name ".coverage" -delete

lint:
	flake8 src/ api/ dashboard/ tests/ --max-line-length=100

format:
	black src/ api/ dashboard/ tests/
	isort src/ api/ dashboard/ tests/

type-check:
	mypy src/ api/ dashboard/ --ignore-missing-imports

test:
	$(PYTHON) -m pytest tests/ -v --tb=short

test-coverage:
	$(PYTHON) -m pytest tests/ -v --cov=src --cov=api --cov-report=html --cov-report=term-missing

test-unit:
	$(PYTHON) -m pytest tests/test_utils.py -v

test-integration:
	$(PYTHON) -m pytest tests/test_api.py -v

run-api:
	$(PYTHON) run_api.py

run-dashboard:
	$(PYTHON) run_dashboard.py

run-both:
	@echo "Starting API in background..."
	$(PYTHON) run_api.py &
	@sleep 2
	@echo "Starting Dashboard..."
	$(PYTHON) run_dashboard.py

docker-build:
	$(DOCKER) build -t fraud-detection:latest .

docker-run:
	$(DOCKER) run -p 8000:8000 -v ./models:/app/models fraud-detection:latest

docker-compose:
	$(COMPOSE) up -d
	@echo "Services running:"
	@echo "  API: http://localhost:8000"
	@echo "  Dashboard: http://localhost:8501"
	@echo "  Redis: localhost:6379"
	@echo "  PostgreSQL: localhost:5432"
	@echo "  Prometheus: http://localhost:9090"
	@echo "  Grafana: http://localhost:3000"

docker-compose-logs:
	$(COMPOSE) logs -f

docker-clean:
	$(COMPOSE) down -v

docs:
	@echo "Building documentation..."
	cd docs && make html

docs-serve:
	@echo "Serving documentation at http://localhost:8000"
	cd docs/_build/html && $(PYTHON) -m http.server 8000

.DEFAULT_GOAL := help
