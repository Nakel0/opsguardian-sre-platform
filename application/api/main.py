import logging
import os
from datetime import datetime, timezone

from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from pythonjsonlogger.json import JsonFormatter

# Structured logging configuration
logger = logging.getLogger("opsguardian")
logger.setLevel(logging.INFO)

handler = logging.StreamHandler()
handler.setFormatter(
    JsonFormatter(
        "%(asctime)s %(levelname)s %(name)s %(message)s"
    )
)
logger.addHandler(handler)
logger.propagate = False

# Application configuration
APP_NAME = "OpsGuardian Transaction API"
APP_VERSION = "1.0.0"
ENVIRONMENT = os.getenv("APP_ENV", "development")

app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Financial transaction simulation platform"
)

# Prometheus instrumentation
Instrumentator(
    excluded_handlers=["/metrics", "/health", "/ready"]
).instrument(app).expose(app)


@app.get("/")
def root():
    logger.info("Root endpoint accessed")

    return {
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": ENVIRONMENT,
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
