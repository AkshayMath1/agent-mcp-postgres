# The names-db MCP server. The same image also runs the migrations (see compose.yaml).
# Stages: base (packages and code), tests (adds pytest and the tests), server (what runs).
FROM python:3.11-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.11.3 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"

# Packages first, from the lock file, so a code change doesn't reinstall them.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Only the server's own code: no app, no .env.
COPY alembic.ini ./
COPY shared/ shared/
COPY db/ db/
COPY server/ server/

# Not root: a bug in the server can't change the container.
RUN useradd --system --uid 10001 server


# The database tests, on Linux, with the server's own packages.
# docker compose run --rm --build names-db-tests
FROM base AS tests
RUN uv sync --frozen --no-install-project
COPY tests/ tests/
USER server
CMD ["pytest", "tests", "-p", "no:cacheprovider"]


FROM base AS server
USER server
EXPOSE 8200
CMD ["python", "-m", "server"]
