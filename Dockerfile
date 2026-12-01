FROM python:3.11-slim

# Node.js, so the npx-based MCP servers (tavily, weather) can run
RUN apt-get update \
  && apt-get install -y --no-install-recommends nodejs npm \
  && rm -rf /var/lib/apt/lists/*

# uv, which also gives you uvx (for the fetch MCP server)
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Install dependencies first, so Docker caches this layer
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# Then copy your code
COPY . .

# Use the virtualenv that uv created
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# 0.0.0.0 is required, otherwise the container only listens to itself
CMD ["sh", "-c", "uvicorn server:app --host 0.0.0.0 --port ${PORT:-8000} --app-dir src"]