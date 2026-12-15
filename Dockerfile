# ==========================================
# Stage 1: Dependency builder
# ==========================================

FROM python:3.12-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /build

RUN python -m venv /opt/venv

ENV PATH="/opt/venv/bin:$PATH"

COPY application/api/requirements-prod.lock.txt .

RUN python -m pip install \
    --no-cache-dir \
    -r requirements-prod.lock.txt


# ==========================================
# Stage 2: Application runtime
# ==========================================

FROM python:3.12-slim AS runtime

# Apply operating system security patches
RUN apt-get update && \
    apt-get install -y --no-install-recommends --only-upgrade \
        libc-bin \
        libc6 \
        libssl3t64 \
        openssl \
        openssl-provider-legacy \
        libzstd1 && \
    rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH" \
    APP_ENV=production

WORKDIR /app

# Create a non-root application user
RUN groupadd --gid 10001 appgroup && \
    useradd --uid 10001 \
    --gid appgroup \
    --no-create-home \
    --shell /usr/sbin/nologin \
    appuser

# Copy installed dependencies
COPY --from=builder /opt/venv /opt/venv

# Copy application source code
COPY --chown=appuser:appgroup application/__init__.py application/__init__.py
COPY --chown=appuser:appgroup application/api/ application/api/

# Copy database migration files
COPY --chown=appuser:appgroup alembic/ alembic/
COPY --chown=appuser:appgroup alembic.ini .

# Switch to non-root user
USER appuser

EXPOSE 8000

# Application liveness check
HEALTHCHECK --interval=30s \
            --timeout=5s \
            --start-period=15s \
            --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]

# Start application
CMD ["python", "-m", "uvicorn", "application.api.main:app", "--host", "0.0.0.0", "--port", "8000"]