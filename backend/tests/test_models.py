"""Regras do banco. Exige PostgreSQL com as migrações aplicadas; nada é gravado."""

from datetime import date

import pytest
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_engine
from app.models import Account, Transaction, Transfer, User


@pytest.fixture
def session():
    with get_engine().connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as s:
            yield s
        transaction.rollback()


def make_account(session: Session, email: str) -> Account:
    user = User(name="Teste", email=email, password_hash="x")
    session.add(user)
    session.flush()
    account = Account(user_id=user.id, name="Conta")
    session.add(account)
    session.flush()
    return account


def expense(user_id: int, account_id: int, amount: int) -> Transaction:
    return Transaction(
        user_id=user_id, account_id=account_id, kind="expense",
        description="Teste", amount=amount, date=date(2026, 1, 1),
    )


def test_accepts_valid_expense(session):
    account = make_account(session, "a@teste.local")
    session.add(expense(account.user_id, account.id, 10))
    session.flush()


@pytest.mark.parametrize("case", ["negative", "other_user", "same_account"])
def test_rejects_invalid_data(session, case):
    mine = make_account(session, "a@teste.local")
    other = make_account(session, "b@teste.local")
    records = {
        "negative": expense(mine.user_id, mine.id, -1),
        "other_user": expense(mine.user_id, other.id, 10),
        "same_account": Transfer(
            user_id=mine.user_id, from_account_id=mine.id,
            to_account_id=mine.id, amount=10, date=date(2026, 1, 1),
        ),
    }
    session.add(records[case])
    with pytest.raises(IntegrityError):
        session.flush()
