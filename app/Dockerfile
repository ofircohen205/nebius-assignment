FROM python:3.12-slim

WORKDIR /code

# Copy the uvlock file and pyproject.toml
COPY pyproject.toml uv.lock ./

# Install uv for fast dependency management
RUN pip install uv

# Install dependencies (system level, as it's a container)
RUN uv pip install --system -r pyproject.toml

# Copy the rest of the application
COPY ./app /code/app

# Expose the API port
EXPOSE 8000

# Start the FastAPI application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
