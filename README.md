# GitHub Repository Summarizer API

A FastAPI service that takes a GitHub repository URL and returns a human-readable summary of the project's purpose, technologies, and structure using the Nebius Token Factory API LLMs.

## Setup and Run Instructions

### Prerequisites

- Python 3.10+
- `uv` installed (`pip install uv`) or Docker

### Configuration

1. Create a `.env` file in the root directory:

```bash
NEBIUS_API_KEY="your-nebius-api-key"
# Optional: providing a github token increases your rate limit with the GitHub API
GITHUB_TOKEN="your-github-token"
```

### Running Locally (with `uv` or `make`)

```bash
make run
# or: uv run fastapi dev app/main.py
```

The API will be available at `http://localhost:8000`.

### Running via Docker

We provide a `docker-compose.yml` for easiest deployment.

1. Start the service (builds the image as well):

```bash
make docker-up
# or: docker compose up -d --build
```

2. Stop the service:

```bash
make docker-down
# or: docker compose down
```

### Usage

Send a POST request to the `/summarize` endpoint:

```bash
make curl-test
# or manually:
curl -X POST http://localhost:8000/summarize \
  -H "Content-Type: application/json" \
  -d '{"github_url": "https://github.com/psf/requests"}'
```

## Approach

### Architecture & Design

The service is designed around a modular, maintainable **FastAPI** architecture:

- **`app/api/`**: Contains the API routing (`endpoints.py`), strict Pydantic `schemas.py` for request validation, and an `exceptions.py` module supplying unified global error handling mapped to the `ErrorResponse` schema.
- **`app/core/`**: Centralizes cross-cutting concerns:
  - `config.py`: Environment variable and Pydantic-settings management.
  - `deps.py`: Shared FastAPI dependencies and instance providers.
  - `logger.py`: Structured logging configuration using `structlog`.
- **`app/services/`**: Encapsulates all business logic into dedicated service classes:
  - `GithubFetcher` (`app/services/github/service.py`): Fetches and prioritizes repository files.
  - `LlmService` (`app/services/llm/service.py`): Interfaces with the Nebius Token Factory API LLMs.
- **Dependency Injection**: Services are instantiated and injected into endpoints using FastAPI's `Depends` method (via `app/core/deps.py`), allowing for easy mocking during testing and maintaining a clean router.

### Model Chosen

We use **MiniMaxAI/MiniMax-M2.1**. We chose this model because it is a highly capable advanced model on Nebius that supports long context and excels at parsing structured JSON output natively, making it a great fit to distill vast amounts of source code into a concise summary.

### Handling Repository Contents

To fit the context window and ensure high signal-to-noise ratio, we use the following strategy:

1. **Tree Extraction**: We download the entire file tree recursively using the GitHub tree API. We pass the top-level directory structure directly to the LLM to give it an instant understanding of the project's shape.
2. **Filtering**: We strictly filter out known binary extensions (`.png`, `.pdf`) and noisy directories (`node_modules`, `.git`, `dist`).
3. **Prioritization**: We rank files by importance. Core documentation (`README.md`) and configuration/dependency files (`pyproject.toml`, `package.json`, `docker-compose.yml`) are given the highest weight. The deeper a file is nested, the lower its priority.
4. **Truncation**: We download file contents in priority order until we hit a safe character limit (~40,000 characters), ensuring the LLM is not overwhelmed and the context window is respected.
