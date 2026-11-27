FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /kglog

ENV UV_PYTHON_INSTALL_DIR="/opt/uv-python" \
    UV_CACHE_DIR="/tmp/uv-cache" \
    PATH="/kglog/.venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential curl \
    && rm -rf /var/lib/apt/lists/*

COPY . .

RUN uv sync --frozen \
    && chmod -R a+rX /opt/uv-python /kglog

EXPOSE 8001

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001", "--workers", "4"]
