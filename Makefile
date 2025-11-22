.PHONY: up down logs build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f

build:
	docker-compose build

init:
	mkdir -p docker-data/postgres
	mkdir -p docker-data/minio

