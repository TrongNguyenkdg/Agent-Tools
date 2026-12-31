# Container for the evaluation. It holds the code only. Ollama runs on the host, and you mount
# the slides when you start the container. README.md has the full command.
# Build:  docker build -t course-companion .
FROM python:3.12-slim

# Keep the installer reproducible and reuse its dependency layer between source changes.
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

# Copy only our code. The slides are course material, so they must never be inside the image.
COPY companion ./companion
# By default, run the agent once on the first two lecture cases.
CMD ["python", "-m", "companion.evaluate", "--mode", "agent", "--k", "1", "--limit", "2"]
