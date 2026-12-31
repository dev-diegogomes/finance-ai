from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.core.crud import crud_router
from app.modules.accounts.models import Account


class AccountIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=80)
    initial_balance: Decimal = Field(Decimal("0"), max_digits=14, decimal_places=2)


class AccountOut(AccountIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


router = crud_router(
    name="accounts", model=Account, create=AccountIn, update=AccountIn, out=AccountOut,
    duplicate="Conta já existe", in_use="Conta possui movimentações e não pode ser excluída",
)
