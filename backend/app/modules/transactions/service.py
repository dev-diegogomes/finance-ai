from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from fastapi import HTTPException
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.core.crud import get_owned
from app.modules.accounts.models import Account
from app.modules.cards.models import CardInvoice
from app.modules.categories.models import Category
from app.modules.transactions.models import Transaction, Transfer
from app.modules.transactions.schemas import TransactionIn, TransferIn

TIMEZONE = ZoneInfo("America/Manaus")


def check_transaction(session: Session, data: TransactionIn, user_id: int) -> None:
    get_owned(session, Account, data.account_id, user_id)
    if data.category_id:
        category = get_owned(session, Category, data.category_id, user_id)
        if category.kind != data.kind:
            raise HTTPException(422, "Categoria não corresponde ao tipo do lançamento")


def check_transfer(session: Session, data: TransferIn, user_id: int) -> None:
    for account_id in (data.from_account_id, data.to_account_id):
        get_owned(session, Account, account_id, user_id)


def total_by(session: Session, column, value, *filters) -> dict:
    query = select(column, func.sum(value)).where(*filters).group_by(column)
    return dict(session.execute(query).all())


def balances(session: Session, user_id: int, until: date | None) -> list[dict]:
    until = until or datetime.now(TIMEZONE).date()
    next_day = datetime.combine(until + timedelta(days=1), time.min, TIMEZONE)
    signed = case((Transaction.kind == "income", Transaction.amount), else_=-Transaction.amount)
    entries = total_by(
        session, Transaction.account_id, signed,
        Transaction.user_id == user_id, Transaction.date <= until,
    )
    transfers = (Transfer.user_id == user_id, Transfer.date <= until)
    received = total_by(session, Transfer.to_account_id, Transfer.amount, *transfers)
    sent = total_by(session, Transfer.from_account_id, Transfer.amount, *transfers)
    invoices = total_by(
        session, CardInvoice.payment_account_id, CardInvoice.paid_amount,
        CardInvoice.user_id == user_id, CardInvoice.paid_at < next_day,
    )
    accounts = session.scalars(
        select(Account).where(Account.user_id == user_id).order_by(Account.name)
    )
    return [
        {
            "account_id": a.id,
            "name": a.name,
            "balance": a.initial_balance + entries.get(a.id, 0)
            + received.get(a.id, 0) - sent.get(a.id, 0) - invoices.get(a.id, 0),
        }
        for a in accounts
    ]
