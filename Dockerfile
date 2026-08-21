# ── RefineFlow — Production Dockerfile ────────────────────────────────────────
# Multi-stage build: keeps final image lean (no build tools)

# ── Stage 1: dependency resolver ──────────────────────────────────────────────
FROM python:3.11-slim AS deps

WORKDIR /install
COPY requirements.txt .

RUN pip install --no-cache-dir --upgrade pip \
 && pip install --no-cache-dir -r requirements.txt

# ── Stage 2: runtime image ────────────────────────────────────────────────────
FROM python:3.11-slim AS runtime

LABEL org.opencontainers.image.title="RefineFlow"
LABEL org.opencontainers.image.description="Industrial Product Intelligence System"
LABEL org.opencontainers.image.version="2.0.0"

# Non-root user for security
RUN addgroup --system refine && adduser --system --ingroup refine refine

WORKDIR /app

# Copy installed packages from deps stage
COPY --from=deps /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=deps /usr/local/bin /usr/local/bin

# Copy application source
COPY --chown=refine:refine . .

# Create data directory (SQLite store + raw CSVs)
RUN mkdir -p /app/data/raw && chown -R refine:refine /app/data

USER refine

EXPOSE 8000

# Override PORT via environment variable if needed
ENV PORT=8000

CMD ["sh", "-c", "uvicorn api.main:app --host 0.0.0.0 --port ${PORT} --workers 2"]
