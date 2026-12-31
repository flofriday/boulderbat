# syntax=docker/dockerfile:1
FROM node:24-slim AS frontend
WORKDIR /frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
ARG VITE_SENTRY_DSN
ARG SENTRY_RELEASE
RUN --mount=type=secret,id=SENTRY_AUTH_TOKEN,env=SENTRY_AUTH_TOKEN \
    VITE_SENTRY_RELEASE="$SENTRY_RELEASE" npm run build

FROM ghcr.io/astral-sh/uv:python3.15-trixie-slim

RUN apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app/backend

ENV SENTRY_ENVIRONMENT=production \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    DB_PATH=/data/boulderbat.db \
    TZ=Europe/Vienna \
    TIMESTRAL_CACHE_DIR=/data/models \
    PREDICTION_THREADS=2

COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY backend/app/ ./app/
COPY backend/main.py ./
COPY --from=frontend /frontend/dist /app/frontend/dist

ARG SENTRY_RELEASE
ENV SENTRY_RELEASE=${SENTRY_RELEASE}

VOLUME /data

EXPOSE 8000

CMD ["uv", "run", "fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]
