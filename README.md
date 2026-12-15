cat > README.md <<'EOF'
# OpsGuardian

Production SRE and Automated Incident Response Platform.

## Overview

OpsGuardian is a production-style financial transaction
platform designed to demonstrate cloud infrastructure,
DevOps automation, observability, site reliability
engineering, and automated incident response.

## Objectives

- Automate cloud infrastructure provisioning.
- Implement secure CI/CD pipelines.
- Deploy containerized applications on Kubernetes.
- Establish monitoring, logging, and distributed tracing.
- Define SLIs, SLOs, and error budgets.
- Detect, investigate, and resolve operational incidents.
- Implement safe automated remediation.

## Project Status

Day 1 - Project initialization.
EOF

## Docker Containerization and DevSecOps

OpsGuardian uses a production-oriented container architecture with security hardening, automated database migrations, dependency health checks and persistent storage.

### Implementation Highlights

- Multi-stage Docker builds using Python 3.12 Slim.
- Non-root container execution using UID 10001.
- Docker Compose orchestration of FastAPI, PostgreSQL and Redis.
- Automated database schema migrations using Alembic.
- Container CPU and memory limits.
- Read-only filesystem and restricted Linux capabilities configured.
- Structured application logging and Prometheus metrics.
- Application liveness and readiness endpoints.
- Trivy vulnerability scanning and security quality gates.
- Versioned container image releases.

### Security Remediation Results

| Metric | Initial Release | Patched Release |
|---|---:|---:|
| Container version | 1.0.0 | 1.0.1 |
| Fixable high-severity findings | 9 | 0 |
| Fixable critical-severity findings | 0 | 0 |
| Security quality gate | Failed | Passed |

### Application Quality

- Automated tests: 20 passed.
- Code coverage: 95.50%.
- Minimum coverage threshold: 80%.
- Application readiness: HTTP 200.
- Database migration: Successfully completed.

### Start the Application

```bash
docker compose up -d
```

### Application Endpoints

| Endpoint | Purpose |
|---|---|
| / | Application information |
| /health | Liveness check |
| /ready | Dependency readiness check |
| /transactions | Transaction operations |
| /metrics | Prometheus metrics |
| /docs | Swagger API documentation |

### Environment

This project is a production-oriented SRE and DevSecOps simulation designed for hands-on engineering, infrastructure automation, observability and incident response practice.