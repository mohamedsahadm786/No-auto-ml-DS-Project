# Decision Intelligence Platform: React app + FastAPI ML pipeline in one image

# ── Stage 1: build the React app ────────────────────────────────────────────
FROM node:22-alpine AS web
WORKDIR /web
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
# The app calls the API on the same server (/api)
RUN rm -f .env .env.local && npm run build

# ── Stage 2: Python API that also serves the built app ──────────────────────
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    MPLCONFIGDIR=/tmp/matplotlib

WORKDIR /app

COPY requirements.lock.txt .
RUN pip install -r requirements.lock.txt

COPY config.py api.py app.py ./
COPY data/ data/
COPY decision/ decision/
COPY llm/ llm/
COPY modeling/ modeling/
COPY preprocessing/ preprocessing/
COPY split/ split/
COPY visualization/ visualization/
COPY --from=web /web/dist frontend/dist

RUN useradd --create-home --uid 1000 appuser
USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)"

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000", "--timeout-keep-alive", "75"]
