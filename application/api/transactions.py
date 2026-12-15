import logging

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from application.api.database import get_db
from application.api.models import Transaction
from application.api.schemas import (
    TransactionCreate,
    TransactionResponse
)
from application.api.cache import get_cache, set_cache
from application.api.metrics import (
    TRANSACTIONS_CREATED,
    TRANSACTION_ERRORS,
    TRANSACTION_DURATION
)


logger = logging.getLogger("opsguardian")

router = APIRouter(
    prefix="/transactions",
    tags=["Transactions"]
)


@router.post(
    "",
    response_model=TransactionResponse,
    status_code=201
)
def create_transaction(
    payload: TransactionCreate,
    db: Session = Depends(get_db)
):
    with TRANSACTION_DURATION.labels(operation="create").time():

        transaction = Transaction(
            account_id=payload.account_id,
            amount=payload.amount,
            currency=payload.currency,
            status="completed"
        )

        try:
            db.add(transaction)
            db.flush()
            db.refresh(transaction)

            response = TransactionResponse.model_validate(
                transaction
            )

            db.commit()

        except SQLAlchemyError:
            db.rollback()

            TRANSACTION_ERRORS.labels(
                operation="create"
            ).inc()

            logger.exception("Transaction creation failed")

            raise HTTPException(
                status_code=503,
                detail="Database operation unavailable"
            )

        TRANSACTIONS_CREATED.inc()

        logger.info(
            "Transaction created",
            extra={"transaction_id": response.id}
        )

        return response


@router.get("", response_model=list[TransactionResponse])
def list_transactions(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    with TRANSACTION_DURATION.labels(operation="list").time():

        try:
            statement = (
                select(Transaction)
                .order_by(
                    Transaction.created_at.desc(),
                    Transaction.id.desc()
                )
                .offset(offset)
                .limit(limit)
            )

            return db.scalars(statement).all()

        except SQLAlchemyError:

            TRANSACTION_ERRORS.labels(
                operation="list"
            ).inc()

            logger.exception("Transaction retrieval failed")

            raise HTTPException(
                status_code=503,
                detail="Database operation unavailable"
            )


@router.get(
    "/{transaction_id}",
    response_model=TransactionResponse
)
def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    with TRANSACTION_DURATION.labels(operation="get").time():

        cache_key = f"transaction:{transaction_id}"

        cached_transaction = get_cache(cache_key)

        if cached_transaction is not None:
            try:
                return TransactionResponse.model_validate_json(
                    cached_transaction
                )
            except ValidationError:
                logger.warning("Invalid cached transaction")

        try:
            transaction = db.get(
                Transaction,
                transaction_id
            )

        except SQLAlchemyError:

            TRANSACTION_ERRORS.labels(
                operation="get"
            ).inc()

            logger.exception("Database lookup failed")

            raise HTTPException(
                status_code=503,
                detail="Database operation unavailable"
            )

        if transaction is None:
            raise HTTPException(
                status_code=404,
                detail="Transaction not found"
            )

        response = TransactionResponse.model_validate(
            transaction
        )

        set_cache(
            cache_key,
            response.model_dump_json(),
            ttl=60
        )

        return response
