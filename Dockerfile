# syntax=docker/dockerfile:1
FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Install uv (from PyPI to avoid ghcr.io anonymous token issues)
RUN pip install --no-cache-dir uv

WORKDIR /app

# Install Python dependencies first for better layer caching
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project || uv sync --no-dev

# Optional standalone Tailwind CSS 4 build stage
ARG TAILWIND_VERSION=v4.0.9
ARG TARGETARCH=amd64
RUN if [ "$TARGETARCH" = "arm64" ]; then TW_ARCH="arm64"; else TW_ARCH="x64"; fi \
    && curl -fsSL "https://github.com/tailwindlabs/tailwindcss/releases/download/${TAILWIND_VERSION}/tailwindcss-linux-${TW_ARCH}" -o /usr/local/bin/tailwindcss \
    && chmod +x /usr/local/bin/tailwindcss || echo "Tailwind binary download skipped"

# Copy application source
COPY . .

# Compile Tailwind CSS if binary is available
RUN if [ -x /usr/local/bin/tailwindcss ] && [ -f static/css/input.css ]; then \
        tailwindcss -i static/css/input.css -o static/css/app.css --minify; \
    fi

# Create non-root runtime user
RUN useradd --create-home --shell /bin/bash qms \
    && mkdir -p /app/staticfiles \
    && chown -R qms:qms /app

USER qms

EXPOSE 8000

ENTRYPOINT ["/app/infrastructure/docker/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--chdir", "/app/backend", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120"]
