
FROM python:3.12-slim

# Copy a pinned uv version instead of always using "latest"
COPY --from=ghcr.io/astral-sh/uv:0.8.0 /uv /usr/local/bin/uv

WORKDIR /app

# Prevent uv from keeping downloaded package files
ENV UV_NO_CACHE=1 \
    PATH="/app/.venv/bin:$PATH"

# Copy dependency files first for Docker layer caching
COPY pyproject.toml uv.lock ./

# Install only production dependencies
# --no-install-project is useful when this is just a script,
# not an installable Python package.
RUN uv sync \
    --locked \
    --no-dev \
    --no-install-project

COPY ingest_data.py ./

# Arguments passed to docker run are automatically appended
ENTRYPOINT ["python", "ingest_data.py"]
