import uuid

from unittest.mock import patch

from fastapi.testclient import TestClient
from redis.exceptions import ConnectionError
from sqlalchemy import delete
from sqlalchemy.exc import OperationalError

from application.api.main import app
from application.api.database import SessionLocal
from application.api.models import Transaction
from application.api.cache import (
    get_cache,
    set_cache,
    delete_cache
)


client = TestClient(app)


def test_cache_read_failure():

    with patch(
        "application.api.cache.redis_client.get",
        side_effect=ConnectionError("Redis unavailable")
    ):
        assert get_cache("test:key") is None


def test_cache_write_failure():

    with patch(
        "application.api.cache.redis_client.setex",
        side_effect=ConnectionError("Redis unavailable")
    ):
        assert set_cache("test:key", "value") is False


def test_cache_delete_failure():

    with patch(
        "application.api.cache.redis_client.delete",
        side_effect=ConnectionError("Redis unavailable")
    ):
        assert delete_cache("test:key") is False


def test_transaction_redis_fallback():

    account_id = f"TEST-FALLBACK-{uuid.uuid4()}"
    transaction_id = None

    try:
        response = client.post(
            "/transactions",
            json={
                "account_id": account_id,
                "amount": "250.00",
                "currency": "USD"
            }
        )

        assert response.status_code == 201
        transaction_id = response.json()["id"]

        with patch(
            "application.api.cache.redis_client.get",
            side_effect=ConnectionError("Redis unavailable")
        ), patch(
            "application.api.cache.redis_client.setex",
            side_effect=ConnectionError("Redis unavailable")
        ):

            response = client.get(
                f"/transactions/{transaction_id}"
            )

            assert response.status_code == 200
            assert response.json()["id"] == transaction_id
            assert response.json()["account_id"] == account_id

    finally:
        with SessionLocal() as db:
            db.execute(
                delete(Transaction).where(
                    Transaction.account_id == account_id
                )
            )
            db.commit()

        if transaction_id:
            delete_cache(f"transaction:{transaction_id}")


def test_transaction_database_failure():

    with patch(
        "sqlalchemy.orm.Session.flush",
        side_effect=OperationalError(
            "INSERT",
            {},
            Exception("Database unavailable")
        )
    ):

        response = client.post(
            "/transactions",
            json={
                "account_id": "TEST-DB-FAILURE",
                "amount": "100.00",
                "currency": "USD"
            }
        )

        assert response.status_code == 503
        assert response.json()["detail"] == (
            "Database operation unavailable"
        )


def test_list_transactions_database_failure():

    with patch(
        "sqlalchemy.orm.Session.scalars",
        side_effect=OperationalError(
            "SELECT",
            {},
            Exception("Database unavailable")
        )
    ):

        response = client.get("/transactions")

        assert response.status_code == 503


def test_get_transaction_database_failure():

    with patch(
        "application.api.transactions.get_cache",
        return_value=None
    ), patch(
        "sqlalchemy.orm.Session.get",
        side_effect=OperationalError(
            "SELECT",
            {},
            Exception("Database unavailable")
        )
    ):

        response = client.get(
            f"/transactions/{uuid.uuid4()}"
        )

        assert response.status_code == 503
