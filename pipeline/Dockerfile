FROM python:3.13.11-slim

# Copy the uv binary into the image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

# Set the working directory
WORKDIR /app

# Add the virtual environment to PATH
ENV PATH="/app/.venv/bin:$PATH"

# Copy dependency files first (better layer caching)
COPY pyproject.toml uv.lock .python-version ./

# Create/install the virtual environment
RUN uv sync --locked

# Copy the application code
COPY pipeline.py .

# Run the application
#ENTRYPOINT ["python", "pipeline.py"]
ENTRYPOINT ["bash", "-c", "python pipeline.py \"$@\"", "--"]
