# Container for the evaluation. The model server runs outside the container (Ollama on the host).
# Build:  docker build -t course-companion .
# Run:    docker run --rm --env-file .env -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion
FROM python:3.12-slim

# Keep the installer reproducible and reuse its dependency layer between source changes.
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

# Package only runtime code and the fictional corpus. Reports and local secrets stay outside.
COPY companion ./companion
COPY data ./data
CMD ["python", "-m", "companion.evaluate", "--mode", "agent", "--k", "1", "--limit", "2"]
