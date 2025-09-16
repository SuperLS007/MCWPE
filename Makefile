# Makefile for Multi-Chain Wallet Profiling Engine (MCWPE)

.PHONY: help install install-dev test lint format clean run docker-build docker-run setup

# Default target
help:
	@echo "MCWPE - Multi-Chain Wallet Profiling Engine"
	@echo ""
	@echo "Available targets:"
	@echo "  install      - Install production dependencies"
	@echo "  install-dev  - Install development dependencies"
	@echo "  setup        - Initial setup (copy config template)"
	@echo "  test         - Run unit tests"
	@echo "  lint         - Run code linting"
	@echo "  format       - Format code with black and isort"
	@echo "  clean        - Clean cache and temporary files"
	@echo "  run          - Run the main application"
	@echo "  docker-build - Build Docker image"
	@echo "  docker-run   - Run with Docker Compose"
	@echo "  security     - Run security checks"
	@echo "  docs         - Generate documentation"

# Installation targets
install:
	pip install -r requirements.txt

install-dev: install
	pip install -r requirements-dev.txt
	pre-commit install

setup:
	@if [ ! -f config.ini ]; then \
		cp config/config.ini.template config.ini; \
		echo "Created config.ini from template. Please edit it with your API key."; \
	else \
		echo "config.ini already exists."; \
	fi
	@mkdir -p data/cache output

# Development targets
test:
	python -m pytest tests/ -v --cov=src --cov-report=html --cov-report=term

lint:
	flake8 src/ tests/ --max-line-length=88 --extend-ignore=E203
	mypy src/ --ignore-missing-imports

format:
	black src/ tests/ *.py
	isort src/ tests/ *.py --profile black

security:
	bandit -r src/ -f json -o security-report.json
	safety check --json --output security-deps.json

# Cleaning targets
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/
	rm -rf data/cache/*
	rm -f *.log

clean-output:
	python tools/manage_outputs.py

# Running targets
run:
	python run.py

api-test:
	python run.py --test-api

url-test:
	python run.py --test-urls

# Docker targets
docker-build:
	docker build -t mcwpe:latest .

docker-run: docker-build
	docker-compose up --build

docker-clean:
	docker-compose down --volumes --remove-orphans
	docker rmi mcwpe:latest 2>/dev/null || true

# Documentation
docs:
	@echo "Generating documentation..."
	@echo "README.md - Main documentation"
	@echo "API_SETUP.md - API configuration guide"
	@echo "USAGE.md - Usage instructions"
	@echo "INSTALL.md - Installation guide"

# Development workflow
dev-setup: install-dev setup
	@echo "Development environment ready!"
	@echo "1. Edit config.ini with your API key"
	@echo "2. Run 'make test' to verify setup"
	@echo "3. Run 'make run' to start analysis"

# CI/CD targets
ci-test: install-dev
	python -m pytest tests/ --cov=src --cov-report=xml
	flake8 src/ tests/
	bandit -r src/

# Release targets
check-release:
	@echo "Pre-release checklist:"
	@echo "- [ ] All tests pass"
	@echo "- [ ] Documentation updated"
	@echo "- [ ] Version bumped"
	@echo "- [ ] CHANGELOG.md updated"
	@echo "- [ ] Security scan clean"

# Monitoring
logs:
	tail -f mcwpe.log

status:
	@echo "=== MCWPE Status ==="
	@echo "Python version: $(shell python --version)"
	@echo "Dependencies: $(shell pip list | grep -E 'requests|pandas|web3' | wc -l)/3 core packages"
	@echo "Config file: $(shell [ -f config.ini ] && echo "✅ Present" || echo "❌ Missing")"
	@echo "Cache directory: $(shell [ -d data/cache ] && echo "✅ Present" || echo "❌ Missing")"
	@echo "Output directory: $(shell [ -d output ] && echo "✅ Present" || echo "❌ Missing")"
	@echo "Last run: $(shell [ -f mcwpe.log ] && stat -f "%Sm" mcwpe.log || echo "Never")"