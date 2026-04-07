.PHONY: help install run docker-up docker-down

PEOPLE_API_ROOT ?= ../people-api

help:
	@echo "make install  - pip install -r requirements.txt (usa PyPI público)"
	@echo "make run      - uvicorn app.main:app --reload --host 0.0.0.0 --port \$${PORT:-3000}"
	@echo "make docker-up   - docker compose up -d --build"
	@echo "make docker-down - docker compose down"

install:
	pip install -r requirements.txt -i https://pypi.org/simple

run:
	uvicorn app.main:app --reload --host 0.0.0.0 --port $${PORT:-3000}

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down
