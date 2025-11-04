.PHONY: install test clean run help

help:
	@echo "TikTok Subtitle Scraper - Makefile Commands"
	@echo ""
	@echo "  install       Install dependencies and setup environment"
	@echo "  install-dev   Install development dependencies"
	@echo "  test          Run tests"
	@echo "  clean         Clean temporary files"
	@echo "  run           Run example script"
	@echo "  help          Show this help message"

install:
	pip install -r requirements.txt
	playwright install chromium
	@echo ""
	@echo "Setup complete! Don't forget to:"
	@echo "1. Copy .env.example to .env"
	@echo "2. Add your TikTok credentials to .env"

install-dev: install
	pip install pytest pytest-cov black flake8 mypy

test:
	python -m pytest tests/ -v

test-coverage:
	python -m pytest tests/ --cov=tiktok_scraper --cov-report=html

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/
	rm -rf temp/ tmp/
	rm -f *.mp4 *.avi *.mov

run:
	python examples/example_usage.py

format:
	black tiktok_scraper/ examples/ tests/

lint:
	flake8 tiktok_scraper/ examples/ tests/

type-check:
	mypy tiktok_scraper/
