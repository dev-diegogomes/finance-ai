from datetime import date as Date
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.modules.transactions.schemas import Amount, Id


class CardIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)
    credit_limit: Decimal = Field(ge=0, max_digits=14, decimal_places=2)
    closing_day: int = Field(ge=1, le=31)
    due_day: int = Field(ge=1, le=31)


class CardOut(CardIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class PurchaseIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    description: str = Field(min_length=1, max_length=160)
    amount: Amount  # valor total da compra
    date: Date
    category_id: Id | None = None
    installments: int = Field(1, ge=1, le=48)

    @model_validator(mode="after")
    def minimum_installment(self):
        if self.amount < Decimal("0.01") * self.installments:
            raise ValueError("Valor baixo demais para esse número de parcelas")
        return self


class PurchaseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    amount: Decimal
    date: Date
    category_id: int | None
    installment_number: int | None
    installment_total: int | None


class InvoiceOut(BaseModel):
    id: int
    reference_month: Date
    due_date: Date
    total: Decimal
    paid_at: datetime | None


class PaymentIn(BaseModel):
    account_id: Id
    date: Date | None = None


class LimitOut(BaseModel):
    credit_limit: Decimal
    used: Decimal
    available: Decimal
