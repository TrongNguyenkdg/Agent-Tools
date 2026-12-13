# Container for the evaluation. The model server runs outside the container (Ollama on the host).
# Build:  docker build -t course-companion .
# Run:    docker run --rm --env-file .env -e LLM_BASE_URL=http://host.docker.internal:11434/v1 course-companion
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY . .
CMD ["python", "-m", "companion.evaluate", "--mode", "agent", "--k", "1", "--limit", "2"]
