from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class TransactionCreate(BaseModel):

    account_id: str = Field(
        min_length=1,
        max_length=100
    )

    amount: Decimal = Field(
        gt=0,
        max_digits=12,
        decimal_places=2
    )

    currency: str = Field(
        default="USD",
        pattern=r"^[A-Z]{3}$"
    )


class TransactionResponse(BaseModel):

    id: str
    account_id: str
    amount: Decimal
    currency: str
    status: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
