from unittest.mock import patch

from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError

from application.api.main import app


client = TestClient(app)


def test_readiness_healthy():

    with patch(
        "application.api.main.check_database",
        return_value=True
    ), patch(
        "application.api.main.check_redis",
        return_value=True
    ):

        response = client.get("/ready")

        assert response.status_code == 200
        assert response.json()["status"] == "ready"


def test_database_failure_readiness():

    with patch(
        "application.api.main.check_database",
        side_effect=Exception("Database unavailable")
    ), patch(
        "application.api.main.check_redis",
        return_value=True
    ):

        response = client.get("/ready")

        assert response.status_code == 503

        assert response.json()["dependencies"][
            "postgresql"
        ] == "unavailable"


def test_redis_failure_readiness():

    with patch(
        "application.api.main.check_database",
        return_value=True
    ), patch(
        "application.api.main.check_redis",
        side_effect=ConnectionError("Redis unavailable")
    ):

        response = client.get("/ready")

        assert response.status_code == 200

        assert response.json()["dependencies"][
            "redis"
        ] == "unavailable"


def test_liveness_independent_of_dependencies():

    with patch(
        "application.api.main.check_database",
        side_effect=Exception("Database unavailable")
    ), patch(
        "application.api.main.check_redis",
        side_effect=ConnectionError("Redis unavailable")
    ):

        response = client.get("/health")

        assert response.status_code == 200
