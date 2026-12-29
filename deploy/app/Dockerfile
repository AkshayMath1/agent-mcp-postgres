# The app: the two agents and the code that saves through the write door.
# docker compose run --rm app python -m app.meaning Akshay
FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.3 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PYTHONUNBUFFERED=1 PATH="/app/.venv/bin:$PATH"

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

# Only the app's code. It has no database code and no database password.
COPY shared/ shared/
COPY app/ app/

RUN useradd --system --uid 10001 app
USER app
CMD ["python", "-m", "app.meaning"]
