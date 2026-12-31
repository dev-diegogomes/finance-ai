import uuid
from datetime import datetime, time
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.crud import commit, get_owned
from app.modules.accounts.models import Account
from app.modules.cards import billing
from app.modules.cards.models import Card, CardInvoice
from app.modules.cards.schemas import PaymentIn, PurchaseIn
from app.modules.categories.models import Category
from app.modules.transactions.models import Transaction
from app.modules.transactions.service import TIMEZONE


def lock_card(session: Session, card_id: int, user_id: int) -> Card:
    # Trava o cartão para compras e pagamentos não se cruzarem.
    get_owned(session, Card, card_id, user_id)
    return session.scalar(select(Card).where(Card.id == card_id).with_for_update())


def get_invoice(session: Session, card: Card, month) -> CardInvoice:
    invoice = session.scalar(
        select(CardInvoice).where(
            CardInvoice.card_id == card.id, CardInvoice.reference_month == month
        )
    )
    if not invoice:
        invoice = CardInvoice(
            user_id=card.user_id, card_id=card.id, reference_month=month,
            due_date=billing.due_date(month, card.closing_day, card.due_day),
        )
        session.add(invoice)
        session.flush()
    if invoice.paid_at:
        raise HTTPException(409, "A fatura desse período já foi paga")
    return invoice


def purchase(session: Session, card_id: int, data: PurchaseIn, user_id: int):
    card = lock_card(session, card_id, user_id)
    if data.category_id:
        category = get_owned(session, Category, data.category_id, user_id)
        if category.kind != "expense":
            raise HTTPException(422, "Use uma categoria de despesa")
    first = billing.invoice_month(data.date, card.closing_day)
    total = data.installments
    group = uuid.uuid4() if total > 1 else None
    items = []
    for index, amount in enumerate(billing.split(data.amount, total)):
        invoice = get_invoice(session, card, billing.add_months(first, index))
        items.append(
            Transaction(
                user_id=user_id, invoice_id=invoice.id, kind="expense",
                description=data.description, amount=amount,
                date=billing.add_months(data.date, index),
                category_id=data.category_id, installment_group=group,
                installment_number=index + 1 if group else None,
                installment_total=total if group else None,
            )
        )
    session.add_all(items)
    commit(session, "Não foi possível registrar a compra")
    return items


def delete_purchase(session: Session, item_id: int, user_id: int) -> None:
    item = get_owned(session, Transaction, item_id, user_id)
    if not item.invoice_id:
        raise HTTPException(404, "Compra não encontrada")
    card_id = session.get(CardInvoice, item.invoice_id).card_id
    lock_card(session, card_id, user_id)
    items = [item]
    if item.installment_group:
        items = session.scalars(
            select(Transaction).where(
                Transaction.user_id == user_id,
                Transaction.installment_group == item.installment_group,
            )
        ).all()
    invoices = [session.get(CardInvoice, i.invoice_id) for i in items]
    if any(invoice.paid_at for invoice in invoices):
        raise HTTPException(409, "Há parcela em fatura já paga")
    for entry in items:
        session.delete(entry)
    session.flush()
    for invoice in invoices:  # remove faturas que ficaram vazias
        query = select(Transaction.id).where(Transaction.invoice_id == invoice.id)
        if not session.scalar(query.limit(1)):
            session.delete(invoice)
    commit(session, "Não foi possível excluir a compra")


def invoice_total(session: Session, invoice_id: int) -> Decimal:
    query = select(func.sum(Transaction.amount)).where(Transaction.invoice_id == invoice_id)
    return session.scalar(query) or Decimal("0")


def list_invoices(session: Session, card_id: int, user_id: int) -> list[dict]:
    get_owned(session, Card, card_id, user_id)
    invoices = session.scalars(
        select(CardInvoice)
        .where(CardInvoice.card_id == card_id)
        .order_by(CardInvoice.reference_month)
    )
    return [
        {
            "id": i.id, "reference_month": i.reference_month, "due_date": i.due_date,
            "total": invoice_total(session, i.id), "paid_at": i.paid_at,
        }
        for i in invoices
    ]


def limit(session: Session, card_id: int, user_id: int) -> dict:
    card = get_owned(session, Card, card_id, user_id)
    used = session.scalar(
        select(func.sum(Transaction.amount))
        .join(CardInvoice, CardInvoice.id == Transaction.invoice_id)
        .where(CardInvoice.card_id == card.id, CardInvoice.paid_at.is_(None))
    ) or Decimal("0")
    return {
        "credit_limit": card.credit_limit, "used": used,
        "available": card.credit_limit - used,
    }


def pay(session: Session, invoice_id: int, data: PaymentIn, user_id: int) -> None:
    invoice = get_owned(session, CardInvoice, invoice_id, user_id)
    card = lock_card(session, invoice.card_id, user_id)
    session.refresh(invoice)
    get_owned(session, Account, data.account_id, user_id)
    today = datetime.now(TIMEZONE).date()
    paid_on = data.date or today
    if invoice.paid_at:
        raise HTTPException(409, "Fatura já paga")
    if today < billing.closing_date(invoice.reference_month, card.closing_day):
        raise HTTPException(409, "A fatura ainda não fechou")
    if paid_on > today:
        raise HTTPException(422, "A data do pagamento não pode ser futura")
    total = invoice_total(session, invoice.id)
    if total <= 0:
        raise HTTPException(409, "Fatura sem valor a pagar")
    invoice.paid_at = datetime.combine(paid_on, time(12), TIMEZONE)
    invoice.paid_amount = total
    invoice.payment_account_id = data.account_id
    commit(session, "Não foi possível pagar")


def unpay(session: Session, invoice_id: int, user_id: int) -> None:
    invoice = get_owned(session, CardInvoice, invoice_id, user_id)
    lock_card(session, invoice.card_id, user_id)
    invoice.paid_at = invoice.paid_amount = invoice.payment_account_id = None
    commit(session, "Não foi possível estornar")
