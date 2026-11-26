FROM python:3.14-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /kglog

RUN apt-get update \
    && apt-get install -y build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN useradd -m -u 1001 appuser && chown -R appuser:appuser /kglog

COPY . .

RUN uv sync --frozen

ENV PATH="/kglog/.venv/bin:$PATH"

EXPOSE 8001

CMD ["uvicorn", "app.main:app", "--port", "8001"]