from typing import Annotated

from fastapi import APIRouter, Depends, Path
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.crud import crud_router, get_owned
from app.core.database import get_session
from app.modules.auth.dependencies import current_user
from app.modules.cards import service
from app.modules.cards.models import Card, CardInvoice
from app.modules.cards.schemas import (
    CardIn, CardOut, InvoiceOut, LimitOut, PaymentIn, PurchaseIn, PurchaseOut,
)
from app.modules.transactions.models import Transaction
from app.modules.users.models import User

cards_router = crud_router(
    name="cards", model=Card, create=CardIn, update=CardIn, out=CardOut,
    duplicate="Cartão já existe", in_use="Cartão possui faturas e não pode ser excluído",
)
router = APIRouter(prefix="/api", tags=["faturas"])
# Annotated faz o FastAPI criar um parâmetro próprio para cada rota.
PathId = Annotated[int, Path(ge=1, le=2_147_483_647)]


@router.post("/cards/{card_id}/purchases", response_model=list[PurchaseOut], status_code=201)
def purchase(card_id: PathId, data: PurchaseIn,
             user: User = Depends(current_user), session: Session = Depends(get_session)):
    return service.purchase(session, card_id, data, user.id)


@router.delete("/purchases/{item_id}", status_code=204)
def delete_purchase(item_id: PathId, user: User = Depends(current_user),
                    session: Session = Depends(get_session)):
    service.delete_purchase(session, item_id, user.id)


@router.get("/cards/{card_id}/invoices", response_model=list[InvoiceOut])
def invoices(card_id: PathId, user: User = Depends(current_user),
             session: Session = Depends(get_session)):
    return service.list_invoices(session, card_id, user.id)


@router.get("/cards/{card_id}/limit", response_model=LimitOut)
def limit(card_id: PathId, user: User = Depends(current_user),
          session: Session = Depends(get_session)):
    return service.limit(session, card_id, user.id)


@router.get("/invoices/{invoice_id}/items", response_model=list[PurchaseOut])
def items(invoice_id: PathId, user: User = Depends(current_user),
          session: Session = Depends(get_session)):
    get_owned(session, CardInvoice, invoice_id, user.id)
    query = select(Transaction).where(Transaction.invoice_id == invoice_id)
    return session.scalars(query.order_by(Transaction.date, Transaction.id)).all()


@router.post("/invoices/{invoice_id}/payment", status_code=204)
def pay(invoice_id: PathId, data: PaymentIn, user: User = Depends(current_user),
        session: Session = Depends(get_session)):
    service.pay(session, invoice_id, data, user.id)


@router.delete("/invoices/{invoice_id}/payment", status_code=204)
def unpay(invoice_id: PathId, user: User = Depends(current_user),
          session: Session = Depends(get_session)):
    service.unpay(session, invoice_id, user.id)
