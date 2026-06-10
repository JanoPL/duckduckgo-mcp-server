FROM python:3.14-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv
COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-install-project --no-dev

FROM python:3.14-slim AS runtime

WORKDIR /app

COPY --from=builder /app/.venv /app/.venv
COPY ./src/duckduckgo_mcp_server/ ./duckduckgo_mcp_server/
ENV PATH="/app/.venv/bin:$PATH"

CMD ["python", "-m", "duckduckgo_mcp_server.server"]
