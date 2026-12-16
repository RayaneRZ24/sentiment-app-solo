# TP6 T7 : image finale multi-?tapes. D?pendances et code sont s?par?s pour garder le cache.
FROM python:3.11.9-slim-bookworm AS builder
ENV VIRTUAL_ENV=/opt/venv
RUN python -m venv "$VIRTUAL_ENV"
ENV PATH="$VIRTUAL_ENV/bin:$PATH" PIP_NO_CACHE_DIR=1
WORKDIR /build
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt

FROM python:3.11.9-slim-bookworm AS runtime
ENV VIRTUAL_ENV=/opt/venv PATH="/opt/venv/bin:$PATH" PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    MODEL_PATH=/models/sentiment.joblib UVICORN_LOG_LEVEL=info
WORKDIR /app
RUN groupadd --system appuser && useradd --system --gid appuser --home-dir /app appuser
COPY --from=builder /opt/venv /opt/venv
COPY api ./api
COPY sentiment_app ./sentiment_app
RUN chown -R appuser:appuser /app
USER appuser
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["sh", "-c", "exec uvicorn api.main:app --host 0.0.0.0 --port 8000 --log-level ${UVICORN_LOG_LEVEL:-info}"]

