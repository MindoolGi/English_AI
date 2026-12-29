FROM node:26.15.1-slim AS web
WORKDIR /build
COPY web/package.json web/package-lock.json ./
RUN npm ci --no-fund --no-audit
COPY web/ ./
RUN npm run build

FROM ghcr.io/astral-sh/uv:0.14.0 AS uv

FROM python:3.15.3-slim AS python
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache --compile-bytecode --python /usr/local/bin/python

FROM python:3.15.3-slim
# The app never installs packages, and pip bundles libraries that need their own updates.
RUN pip uninstall --yes --root-user-action=ignore pip \
  && useradd --system --uid 10001 --no-create-home app
WORKDIR /app
COPY --from=python /app/.venv ./.venv
COPY --from=web /build/dist ./web/dist
COPY alembic.ini ./
COPY migrations ./migrations
COPY server ./server
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HOST=0.0.0.0
USER 10001
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --start-interval=1s --retries=3 \
  CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8000/api/health/ready', timeout=4)"]
CMD ["python", "-m", "server"]
