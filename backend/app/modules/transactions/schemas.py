from datetime import date as Date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

Amount = Annotated[Decimal, Field(gt=0, max_digits=14, decimal_places=2)]
Id = Annotated[int, Field(ge=1, le=2_147_483_647)]


class TransactionIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    kind: Literal["income", "expense"]
    description: str = Field(min_length=1, max_length=160)
    amount: Amount
    date: Date
    account_id: Id
    category_id: Id | None = None


class TransactionOut(TransactionIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class TransferIn(BaseModel):
    from_account_id: Id
    to_account_id: Id
    amount: Amount
    date: Date

    @model_validator(mode="after")
    def different_accounts(self):
        if self.from_account_id == self.to_account_id:
            raise ValueError("As contas devem ser diferentes")
        return self


class TransferOut(TransferIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class BalanceOut(BaseModel):
    account_id: int
    name: str
    balance: Decimal
