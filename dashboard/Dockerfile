FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /kglog_dashboard

ENV PATH="/kglog_dashboard/.venv/bin:$PATH" \
    UV_CACHE_DIR="/tmp/uv-cache" \
    HOME="/tmp" \
    UV_PYTHON_INSTALL_DIR="/opt/uv-python" \
    PATH="/kglog_dashboard/.venv/bin:$PATH"

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY . .

RUN uv sync --frozen \
    && chmod -R a+rX /opt/uv-python /kglog_dashboard \
    && chmod -R 777 /tmp/uv-cache

USER appuser

EXPOSE 8501

CMD ["streamlit", "run", "main.py", "--server.address", "0.0.0.0", "--server.port", "8501"]
