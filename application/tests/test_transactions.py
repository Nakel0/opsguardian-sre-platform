import uuid

from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import delete

from application.api.main import app
from application.api.database import SessionLocal
from application.api.models import Transaction
from application.api.cache import delete_cache


client = TestClient(app)


def test_transaction_lifecycle():

    account_id = f"TEST-{uuid.uuid4()}"
    transaction_id = None

    try:
        response = client.post(
            "/transactions",
            json={
                "account_id": account_id,
                "amount": "125.50",
                "currency": "USD"
            }
        )

        assert response.status_code == 201

        data = response.json()
        transaction_id = data["id"]

        assert data["account_id"] == account_id
        assert Decimal(data["amount"]) == Decimal("125.50")
        assert data["status"] == "completed"

        response = client.get(
            f"/transactions/{transaction_id}"
        )

        assert response.status_code == 200
        assert response.json()["id"] == transaction_id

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


def test_list_transactions():

    response = client.get("/transactions")

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_invalid_transaction_amount():

    response = client.post(
        "/transactions",
        json={
            "account_id": "TEST-INVALID",
            "amount": "-100.00",
            "currency": "USD"
        }
    )

    assert response.status_code == 422


def test_invalid_currency():

    response = client.post(
        "/transactions",
        json={
            "account_id": "TEST-INVALID",
            "amount": "100.00",
            "currency": "INVALID"
        }
    )

    assert response.status_code == 422


def test_transaction_not_found():

    response = client.get(
        f"/transactions/{uuid.uuid4()}"
    )

    assert response.status_code == 404


def test_invalid_pagination():

    response = client.get("/transactions?limit=1000")

    assert response.status_code == 422
