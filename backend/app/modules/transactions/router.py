from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.crud import commit, get_owned
from app.core.database import get_session
from app.modules.auth.dependencies import current_user
from app.modules.transactions import service
from app.modules.transactions.models import Transaction, Transfer
from app.modules.transactions.schemas import (
    BalanceOut, TransactionIn, TransactionOut, TransferIn, TransferOut,
)
from app.modules.users.models import User

router = APIRouter(prefix="/api")


def money_router(name: str, model, schema, out, check, extra=()) -> None:
    item_path = Path(ge=1, le=2_147_483_647)

    def find(session: Session, item_id: int, user_id: int):
        item = get_owned(session, model, item_id, user_id)
        # Compras no cartão serão tratadas no módulo de cartões.
        if model is Transaction and item.account_id is None:
            raise HTTPException(404, "Registro não encontrado")
        return item

    @router.get(f"/{name}", response_model=list[out], tags=[name])
    def list_items(
        start: date | None = None,
        end: date | None = None,
        limit: int = Query(50, ge=1, le=200),
        offset: int = Query(0, ge=0),
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        query = select(model).where(model.user_id == user.id, *extra)
        if start:
            query = query.where(model.date >= start)
        if end:
            query = query.where(model.date <= end)
        query = query.order_by(model.date.desc(), model.id.desc())
        return session.scalars(query.limit(limit).offset(offset)).all()

    @router.post(f"/{name}", response_model=out, status_code=201, tags=[name])
    def create_item(
        data: schema,
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        check(session, data, user.id)
        item = model(user_id=user.id, **data.model_dump())
        session.add(item)
        commit(session, "Não foi possível salvar")
        return item

    @router.put(f"/{name}/{{item_id}}", response_model=out, tags=[name])
    def update_item(
        data: schema,
        item_id: int = item_path,
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        item = find(session, item_id, user.id)
        check(session, data, user.id)
        for field, value in data.model_dump().items():
            setattr(item, field, value)
        commit(session, "Não foi possível salvar")
        return item

    @router.delete(f"/{name}/{{item_id}}", status_code=204, tags=[name])
    def delete_item(
        item_id: int = item_path,
        user: User = Depends(current_user),
        session: Session = Depends(get_session),
    ):
        session.delete(find(session, item_id, user.id))
        commit(session, "Não foi possível excluir")


money_router(
    "transactions", Transaction, TransactionIn, TransactionOut,
    service.check_transaction, extra=(Transaction.account_id.is_not(None),),
)
money_router("transfers", Transfer, TransferIn, TransferOut, service.check_transfer)


@router.get("/balances", response_model=list[BalanceOut], tags=["balances"])
def balances(
    until: date | None = None,
    user: User = Depends(current_user),
    session: Session = Depends(get_session),
):
    return service.balances(session, user.id, until)
