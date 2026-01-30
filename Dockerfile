FROM python:3.12-slim AS base

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy project files
COPY pyproject.toml uv.lock ./
COPY src/ src/

# Install dependencies (production only: pdf + ai + api)
RUN uv sync --frozen --no-dev --extra pdf --extra ai --extra api

EXPOSE 8000

CMD ["uv", "run", "uvicorn", "talenta_parser.main:app", "--host", "0.0.0.0", "--port", "8000"]
