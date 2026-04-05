.PHONY: setup run docker-up docker-down curl-test

setup:
	uv sync

run:
	uv run fastapi dev app/main.py

docker-up:
	docker compose up -d --build

docker-down:
	docker compose down

curl-test:
	curl -X POST http://localhost:8000/summarize \
	  -H "Content-Type: application/json" \
	  -d '{"github_url": "https://github.com/psf/requests"}'
